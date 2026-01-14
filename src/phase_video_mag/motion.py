import numpy as np
from scipy.fft import fft, ifft, fft2, ifft2, fftshift, ifftshift
from scipy.signal import firwin, convolve2d
from .pyramid import get_filters, prepare_filters, build_level, recon_level

def amplitude_weighted_blur(image, weight, sigma):
    """
    Applies Gaussian blur to 'image' weighted by 'weight'.
    Translated from MATLAB AmplitudeWeightedBlur.m.
    """
    if sigma == 0:
        return image
    
    # fspecial('gaussian', ceil(4*sigma), sigma)
    size = int(np.ceil(4 * sigma))
    if size % 2 == 0:
        size += 1
    
    x = np.linspace(-(size // 2), size // 2, size)
    x, y = np.meshgrid(x, x)
    kernel = np.exp(-(x**2 + y**2) / (2 * sigma**2))
    kernel /= kernel.sum()
    
    eps = np.finfo(float).eps
    weight = weight + eps
    
    # MATLAB imfilter(..., 'circular')
    # For now using scipy.signal.convolve2d with boundary='wrap'
    out = convolve2d(image * weight, kernel, mode='same', boundary='wrap')
    weight_mat = convolve2d(weight, kernel, mode='same', boundary='wrap')
    
    return out / weight_mat

def fir_window_bp(delta, fl, fh):
    """
    Applies an FIR window bandpass filter along the time dimension (axis 2).
    Translated from MATLAB FIRWindowBP.m.
    """
    num_frames = delta.shape[2]
    # MATLAB: fir1(len, [fl*2, fh*2])
    # scipy.signal.firwin(num_taps, [low, high], pass_zero=False)
    # fl and fh are expected to be normalized frequencies (0 to 1, where 1 is Nyquist)
    taps = firwin(num_frames, [fl * 2, fh * 2], pass_zero=False)
    
    # Frequency domain filtering (as in MATLAB implementation)
    # Note: MATLAB does fft(ifftshift(B))
    transfer_function = fft(ifftshift(taps))
    
    # Apply via FFT along time axis
    freq_dom = fft(delta, axis=2)
    # Broadcast transfer function
    filtered_freq_dom = freq_dom * transfer_function[np.newaxis, np.newaxis, :]
    
    return np.real(ifft(filtered_freq_dom, axis=2)).astype(np.float32)

def phase_amplify(vid_luma, alpha, fl, fh, fs, sigma=0, pyramid_type='octave', progress_callback=None):
    """
    Core motion magnification algorithm.
    vid_luma: 3D array (H, W, Frames) of Luminance.
    alpha: Magnification factor.
    fl, fh: Frequency band (Hz).
    fs: Sample rate (fps).
    progress_callback: Optional function(float) called with progress 0.0 to 1.0.
    """
    h, w, n_f = vid_luma.shape
    
    # 1. Compute filters
    if progress_callback: progress_callback(0.05)
    # ht = maxSCFpyrHt(zeros(h,w))
    # For simplicity, calculating max height manually or using a reasonable default
    max_ht = int(np.floor(np.log2(min(h, w))) - 2)
    
    if pyramid_type == 'octave':
        r_vals = 2.0 ** np.arange(0, -max_ht - 1, -1)
        orientations = 4
    else:
        # Fallback to octave for now
        r_vals = 2.0 ** np.arange(0, -max_ht - 1, -1)
        orientations = 4
        
    filters = get_filters((h, w), r_vals, orientations)
    cropped_filters, filter_indices = prepare_filters(filters)
    
    # 2. FFT of the video frames
    print("Moving video to Fourier domain...")
    vid_fft = fftshift(fft2(vid_luma, axes=(0, 1)), axes=(0, 1))
    
    num_levels = len(filters)
    magnified_luma_fft = np.zeros((h, w, n_f), dtype=np.complex64)
    
    # Process orientation levels (excluding hi-pass and low-pass residuals)
    # MATLAB: for level = 2:numLevels-1
    for level_idx in range(1, num_levels - 1):
        if progress_callback: 
            progress_callback(0.1 + 0.8 * (level_idx / (num_levels - 2)))
        print(f"Processing level {level_idx} of {num_levels-1}...")
        
        # Build levels for all frames
        level_frames = []
        for f in range(n_f):
            level_frames.append(build_level(vid_fft[:, :, f], cropped_filters[level_idx], filter_indices[level_idx]))
        
        level_frames = np.stack(level_frames, axis=2) # (h_sub, w_sub, n_f)
        
        # Compute phases relative to reference frame (0)
        ref_level = level_frames[:, :, 0]
        ref_phase = np.angle(ref_level)
        
        # Extract phases and unwrap (spatial delta)
        # delta = mod(pi+pyrCurrent-pyrRef,2*pi)-pi
        delta = np.mod(np.pi + np.angle(level_frames) - ref_phase[:, :, np.newaxis], 2 * np.pi) - np.pi
        
        # 3. Temporal Filtering
        print("Bandpassing phases...")
        delta_filtered = fir_window_bp(delta, fl/fs, fh/fs)
        
        # 4. Magnify and Reconstruct
        print("Applying magnification...")
        for f in range(n_f):
            phase_of_frame = delta_filtered[:, :, f]
            
            if sigma != 0:
                phase_of_frame = amplitude_weighted_blur(phase_of_frame, np.abs(level_frames[:, :, f]), sigma)
            
            # alpha magnification
            phase_of_frame *= alpha
            
            # Synthesize new level
            # exp(1i*mag_phase) * original_complex
            mag_level = np.exp(1j * phase_of_frame) * level_frames[:, :, f]
            
            # Back to frequency domain contribution
            idx = filter_indices[level_idx]
            magnified_luma_fft[idx + (f,)] += recon_level(mag_level, cropped_filters[level_idx])
            
    # 5. Add residuals (low-pass and high-pass)
    # High-pass (level 0)
    idx_hi = filter_indices[0]
    for f in range(n_f):
        # The high pass is often kept as is if not amplifying high frequencies
        # MATLAB adds it but often it's zero in the magnified frequencies if not processed
        # Here we just pass it through
        magnified_luma_fft[idx_hi + (f,)] += recon_level(build_level(vid_fft[:, :, f], cropped_filters[0], idx_hi), cropped_filters[0])

    # Low-pass (last level)
    idx_lo = filter_indices[-1]
    for f in range(n_f):
        # MATLAB: lowpassFrame = vidFFT(filtIDX{level,1},filtIDX{level,2},frameIDX).*croppedFilters{end}.^2;
        # Note: reconLevel has a factor of 2, residuals might need adjustment to match original amplitude
        res_lp = vid_fft[idx_lo + (f,)] * (cropped_filters[-1]**2)
        magnified_luma_fft[idx_lo + (f,)] += res_lp

    # 6. Final reconstruction
    magnified_vid = np.real(ifft2(ifftshift(magnified_luma_fft, axes=(0, 1)), axes=(0, 1)))
    
    if progress_callback: progress_callback(1.0)
    return magnified_vid
