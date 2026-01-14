import numpy as np
from scipy.fft import fft2, ifft2, fftshift, ifftshift

def get_polar_grid(dimension):
    """
    Constructs rectangular grids of angle and radius.
    Origin is at the center of the grid.
    """
    h, w = dimension
    center_h = np.ceil((h + 0.5) / 2)
    center_w = np.ceil((w + 0.5) / 2)

    # Note: MATLAB [1:dimension] corresponds to np.arange(1, dimension + 1)
    y_range = (np.arange(1, h + 1) - center_h) / (h / 2)
    x_range = (np.arange(1, w + 1) - center_w) / (w / 2)
    
    xramp, yramp = np.meshgrid(x_range, y_range)
    
    angle = np.atan2(yramp, xramp)
    rad = np.sqrt(xramp**2 + yramp**2)
    
    # Eliminate zero at center to avoid log issues
    # Correcting MATLAB indices to 0-based
    idx_h = int(center_h - 1)
    idx_w = int(center_w - 1)
    rad[idx_h, idx_w] = rad[idx_h, idx_w - 1]
    
    return angle, rad

def get_radial_mask_pair(r, rad, twidth):
    """
    Radially symmetric windowing functions with smooth falloff.
    himask^2 + lomask^2 = 1.
    """
    log_rad = np.log2(rad) - np.log2(r)
    
    himask = log_rad.copy()
    himask = np.clip(himask, -twidth, 0)
    himask = himask * np.pi / (2 * twidth)
    himask = np.abs(np.cos(himask))
    lomask = np.sqrt(1 - himask**2)
    
    return himask, lomask

def get_angle_mask(b, orientations, angle):
    """
    Angular masking function for steerable orientations.
    """
    order = orientations - 1
    # Scaling constant
    from scipy.special import factorial
    const = (2**(2*order)) * (factorial(order)**2) / (orientations * factorial(2*order))
    
    # Mask angle
    angle_mod = np.mod(np.pi + angle - np.pi*(b-1)/orientations, 2*np.pi) - np.pi
    anglemask = 2 * np.sqrt(const) * (np.cos(angle_mod)**order) * (np.abs(angle_mod) < np.pi/2)
    
    return anglemask

def get_filters(dimension, r_vals, orientations, twidth=1):
    """
    Constructs frequency domain filters for complex steerable pyramid.
    """
    angle, rad = get_polar_grid(dimension)
    log_rad = rad # radial values directly
    
    filters = []
    # Initial high-pass
    himask, lomask_prev = get_radial_mask_pair(r_vals[0], rad, twidth)
    filters.append(himask)
    
    for k in range(1, len(r_vals)):
        himask, lomask = get_radial_mask_pair(r_vals[k], rad, twidth)
        rad_mask = himask * lomask_prev
        
        for j in range(1, orientations + 1):
            angle_mask = get_angle_mask(j, orientations, angle)
            # MATLAB: filters{count} = radMask.*anglemask/2;
            filters.append(rad_mask * angle_mask / 2.0)
            
        lomask_prev = lomask
        
    # Final low-pass
    filters.append(lomask_prev)
    return filters

def get_idx_from_filter(filt):
    """
    Find indices where filter is non-zero.
    """
    # Find rows and columns that are not entirely zero
    row_sum = np.sum(np.abs(filt), axis=1)
    col_sum = np.sum(np.abs(filt), axis=0)
    
    rows = np.where(row_sum > 0)[0]
    cols = np.where(col_sum > 0)[0]
    
    if len(rows) == 0 or len(cols) == 0:
        return np.array([]), np.array([])
        
    # Return slice indices
    return rows, cols

def prepare_filters(filters):
    """
    Returns cropped filters and their indices for efficiency.
    """
    cropped_filters = []
    filter_indices = []
    
    for f in filters:
        rows, cols = get_idx_from_filter(f)
        if len(rows) > 0:
            cropped = f[rows[0]:rows[-1]+1, cols[0]:cols[-1]+1]
            cropped_filters.append(cropped)
            filter_indices.append((slice(rows[0], rows[-1]+1), slice(cols[0], cols[-1]+1)))
        else:
            cropped_filters.append(np.array([]))
            filter_indices.append((slice(0, 0), slice(0, 0)))
            
    return cropped_filters, filter_indices

def build_level(im_dft, cropped_filt, idx):
    """
    Extract one level of the pyramid.
    im_dft: FFT of the image (already fftshifted)
    """
    # MATLAB: buildLevel = @(im_dft, k) ifft2(ifftshift(croppedFilters{k}.* ...
    #    im_dft(filtIDX{k,1}, filtIDX{k,2})));
    return ifft2(ifftshift(cropped_filt * im_dft[idx]))

def recon_level(level_im, cropped_filt):
    """
    Reconstruct frequency contribution for one level.
    """
    # MATLAB: reconLevel = @(im_dft, k) 2*(croppedFilters{k}.*fftshift(fft2(im_dft)));
    # Note from phaseAmplify.m:reconLevel = @(im_dft, k) 2*(croppedFilters{k}.*fftshift(fft2(im_dft)));
    return 2.0 * (cropped_filt * fftshift(fft2(level_im)))
