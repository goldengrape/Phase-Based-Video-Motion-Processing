import os
import sys
from .video_io import load_video, save_video, rgb2ntsc, ntsc2rgb
from .motion import phase_amplify
import numpy as np

def main():
    if len(sys.argv) < 2:
        print("Usage: phase-video-mag <video_path> [alpha] [fl] [fh]")
        return

    video_path = sys.argv[1]
    alpha = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    fl = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    fh = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0

    print(f"Processing: {video_path}")
    print(f"Parameters: alpha={alpha}, fl={fl}, fh={fh}")

    # 1. Load video
    vid, fps = load_video(video_path)
    h, w, c, n_f = vid.shape
    print(f"Video loaded: {h}x{w}, {n_f} frames at {fps} fps")

    # 2. Convert to YIQ and extract Luma
    print("Converting to YIQ color space...")
    vid_yiq = np.zeros_like(vid)
    for f in range(n_f):
        vid_yiq[:, :, :, f] = rgb2ntsc(vid[:, :, :, f])
    
    vid_luma = vid_yiq[:, :, 0, :] # Extract Y channel (H, W, Frames)

    # 3. Amplify
    magnified_luma = phase_amplify(vid_luma, alpha, fl, fh, fps)

    # 4. Reconstruct and Save
    print("Reconstructing final video...")
    magnified_vid_yiq = vid_yiq.copy()
    magnified_vid_yiq[:, :, 0, :] = magnified_luma # Replace Y channel
    
    magnified_vid_rgb = np.zeros_like(vid)
    for f in range(n_f):
        magnified_vid_rgb[:, :, :, f] = ntsc2rgb(magnified_vid_yiq[:, :, :, f])

    out_dir = "output"
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
    
    base_name = os.path.basename(video_path).split('.')[0]
    out_path = os.path.join(out_dir, f"{base_name}_mag_alpha{alpha}_f{fl}-{fh}.mp4")
    
    save_video(magnified_vid_rgb, out_path, fps)
    print(f"Result saved to: {out_path}")

if __name__ == "__main__":
    main()
