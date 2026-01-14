import cv2
import numpy as np

def rgb2ntsc(rgb):
    """
    Converts RGB image to NTSC (YIQ) color space.
    MATLAB: rgb2ntsc
    """
    # Y  = 0.299*R + 0.587*G + 0.114*B
    # I  = 0.596*R - 0.274*G - 0.322*B
    # Q  = 0.211*R - 0.523*G + 0.312*B
    
    transform = np.array([
        [0.299, 0.587, 0.114],
        [0.596, -0.274, -0.322],
        [0.211, -0.523, 0.312]
    ])
    
    # rgb should be in [0, 1] range
    return np.dot(rgb, transform.T)

def ntsc2rgb(ntsc):
    """
    Converts NTSC (YIQ) image back to RGB.
    MATLAB: ntsc2rgb
    """
    transform = np.array([
        [1.0, 0.956, 0.621],
        [1.0, -0.272, -0.647],
        [1.0, -1.106, 1.703]
    ])
    
    rgb = np.dot(ntsc, transform.T)
    return np.clip(rgb, 0, 1)

def load_video(path):
    """
    Loads video and returns frames as a NumPy array (H, W, C, Frames)
    """
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        # OpenCV reads in BGR, convert to RGB [0, 1]
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        frames.append(frame)
    
    cap.release()
    # (Frames, H, W, C) -> (H, W, C, Frames) to match MATLAB convention used in core logic
    return np.transpose(np.stack(frames), (1, 2, 3, 0)), fps

def save_video(frames_rgb, path, fps):
    """
    Saves RGB frames (H, W, C, Frames) to video file.
    """
    h, w, c, n_f = frames_rgb.shape
    # (H, W, C, Frames) -> (Frames, H, W, C)
    frames_rgb = np.transpose(frames_rgb, (3, 0, 1, 2))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # Use MP4 for better compatibility
    out = cv2.VideoWriter(path, fourcc, fps, (w, h))
    
    for f in range(n_f):
        frame = (frames_rgb[f] * 255.0).astype(np.uint8)
        # RGB to BGR for OpenCV
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        out.write(frame)
        
    out.release()
