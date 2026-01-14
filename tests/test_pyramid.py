import numpy as np
import pytest
from phase_video_mag.pyramid import (
    get_filters, prepare_filters, build_level, recon_level, get_polar_grid
)
from scipy.fft import fft2, ifft2, fftshift, ifftshift

def test_polar_grid_dimensions():
    h, w = 64, 64
    angle, rad = get_polar_grid((h, w))
    assert angle.shape == (h, w)
    assert rad.shape == (h, w)
    assert np.all(rad >= 0)

def test_pyramid_reconstruction_fidelity():
    """
    Verify that decompose and reconstruct (sum of levels) 
    reproduce the original image with high fidelity.
    """
    h, w = 128, 128
    # Create a synthetic image (e.g., a circle)
    img = np.zeros((h, w), dtype=np.float32)
    yy, xx = np.mgrid[:h, :w]
    img[(xx - 64)**2 + (yy - 64)**2 < 30**2] = 1.0
    
    # 1. FFT
    img_fft = fftshift(fft2(img))
    
    # 2. Get filters (octave)
    max_ht = int(np.floor(np.log2(min(h, w))) - 2)
    r_vals = 2.0 ** np.arange(0, -max_ht - 1, -1)
    orientations = 4
    filters = get_filters((h, w), r_vals, orientations)
    cropped_filters, filter_indices = prepare_filters(filters)
    
    # 3. Build and Reconstruct
    recon_fft = np.zeros((h, w), dtype=np.complex64)
    
    for i in range(len(filters)):
        level = build_level(img_fft, cropped_filters[i], filter_indices[i])
        
        # Residuals (high and low pass) in MATLAB code are handled slightly differently
        # than orientation levels. In our implementation:
        # level 0: high-pass
        # levels 1 to N-1: orientations
        # level N: low-pass
        
        if i == 0:
            # High-pass
            # MATLAB: magnifiedLumaFFT(filtIDX{level,1},filtIDX{level,2},frameIDX) = curLevelFrame + magnifiedLumaFFT(filtIDX{level,1},filtIDX{level,2},frameIDX);
            # Note: Our recon_level has a factor of 2.0.
            # Residuals in the paper are often added differently.
            # Let's see if simple sum works or if we need to match the specific recon logic.
            recon_fft[filter_indices[i]] += recon_level(level, cropped_filters[i])
        elif i == len(filters) - 1:
            # Low-pass
            # MATLAB adds vidFFT * croppedFilters{end}.^2
            # Re-running logic from recon_level for consistency
            recon_fft[filter_indices[i]] += recon_level(level, cropped_filters[i])
        else:
            # Orientations
            recon_fft[filter_indices[i]] += recon_level(level, cropped_filters[i])
            
    # Inverse FFT
    recon_img = np.real(ifft2(ifftshift(recon_fft)))
    
    # Calculate PSNR
    mse = np.mean((img - recon_img)**2)
    if mse == 0:
        psnr = 100
    else:
        psnr = 20 * np.log10(1.0 / np.sqrt(mse))
    
    print(f"PSNR: {psnr}")
    # In TDD we specified PSNR > 40dB
    assert psnr > 40
