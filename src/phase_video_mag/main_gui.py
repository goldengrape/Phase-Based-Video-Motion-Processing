import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import numpy as np
from .video_io import load_video, save_video, rgb2ntsc, ntsc2rgb
from .motion import phase_amplify

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Phase-Based Video Motion Processing")
        self.geometry("1100x700")

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="Motion Mag", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.open_button = ctk.CTkButton(self.sidebar, text="Open Video", command=self.open_video)
        self.open_button.grid(row=1, column=0, padx=20, pady=10)

        # Parameters
        self.param_label = ctk.CTkLabel(self.sidebar, text="Parameters", font=ctk.CTkFont(size=14, weight="bold"))
        self.param_label.grid(row=2, column=0, padx=20, pady=(20, 5))

        self.alpha_label = ctk.CTkLabel(self.sidebar, text="Alpha (Magnification): 20.0")
        self.alpha_label.grid(row=3, column=0, padx=20, pady=(10, 0))
        self.alpha_slider = ctk.CTkSlider(self.sidebar, from_=1, to=200, number_of_steps=199, command=self.update_alpha_label)
        self.alpha_slider.set(20.0)
        self.alpha_slider.grid(row=4, column=0, padx=20, pady=(0, 10))

        self.fl_label = ctk.CTkLabel(self.sidebar, text="Low Freq (Hz): 0.5")
        self.fl_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        self.fl_entry = ctk.CTkEntry(self.sidebar, placeholder_text="0.5")
        self.fl_entry.insert(0, "0.5")
        self.fl_entry.grid(row=6, column=0, padx=20, pady=(0, 10))

        self.fh_label = ctk.CTkLabel(self.sidebar, text="High Freq (Hz): 5.0")
        self.fh_label.grid(row=7, column=0, padx=20, pady=(10, 0))
        self.fh_entry = ctk.CTkEntry(self.sidebar, placeholder_text="5.0")
        self.fh_entry.insert(0, "5.0")
        self.fh_entry.grid(row=8, column=0, padx=20, pady=(0, 10))

        self.start_button = ctk.CTkButton(self.sidebar, text="Start Processing", command=self.start_processing, state="disabled")
        self.start_button.grid(row=9, column=0, padx=20, pady=20)

        # Main Area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Video Info
        self.info_label = ctk.CTkLabel(self.main_frame, text="No video loaded", font=ctk.CTkFont(size=16))
        self.info_label.grid(row=0, column=0, pady=10)

        # Preview Frame
        self.preview_frame = ctk.CTkFrame(self.main_frame)
        self.preview_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.preview_frame.grid_columnconfigure((0, 1), weight=1)
        self.preview_frame.grid_rowconfigure(0, weight=1)

        self.orig_canvas = tk.Canvas(self.preview_frame, bg="black", highlightthickness=0)
        self.orig_canvas.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        self.res_canvas = tk.Canvas(self.preview_frame, bg="black", highlightthickness=0)
        self.res_canvas.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        # Progress
        self.progress_bar = ctk.CTkProgressBar(self.main_frame)
        self.progress_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(self.main_frame, text="Ready")
        self.status_label.grid(row=3, column=0, pady=(0, 10))

        # Data
        self.video_path = None
        self.vid_data = None
        self.fps = None

    def update_alpha_label(self, value):
        self.alpha_label.configure(text=f"Alpha (Magnification): {value:.1f}")

    def open_video(self):
        file_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.mov")])
        if file_path:
            self.video_path = file_path
            self.status_label.configure(text="Loading video...")
            self.update_idletasks()
            
            try:
                self.vid_data, self.fps = load_video(file_path)
                h, w, c, n_f = self.vid_data.shape
                self.info_label.configure(text=f"File: {os.path.basename(file_path)}\nResolution: {w}x{h} | Frames: {n_f} | FPS: {self.fps:.2f}")
                self.status_label.configure(text="Video loaded successfully")
                self.start_button.configure(state="normal")
                
                # Show first frame preview
                self.show_preview(self.vid_data[:, :, :, 0], self.orig_canvas)
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load video: {str(e)}")
                self.status_label.configure(text="Error loading video")

    def show_preview(self, frame_rgb, canvas):
        # Resize to fit canvas
        cw, ch = canvas.winfo_width(), canvas.winfo_height()
        if cw < 50 or ch < 50: # Handle initial size
            cw, ch = 400, 300
            
        h, w, c = frame_rgb.shape
        scale = min(cw/w, ch/h)
        nw, nh = int(w * scale), int(h * scale)
        
        img = (frame_rgb * 255.0).astype(np.uint8)
        img = Image.fromarray(img)
        img = img.resize((nw, nh), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image=img)
        canvas.delete("all")
        # Center image
        canvas.create_image(cw//2, ch//2, image=photo, anchor="center")
        canvas.image = photo # Keep reference

    def start_processing(self):
        try:
            alpha = self.alpha_slider.get()
            fl = float(self.fl_entry.get())
            fh = float(self.fh_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid frequency values")
            return

        self.start_button.configure(state="disabled")
        self.open_button.configure(state="disabled")
        self.progress_bar.set(0)
        
        # Run in thread
        thread = threading.Thread(target=self.process_video, args=(alpha, fl, fh))
        thread.daemon = True
        thread.start()

    def update_progress(self, val):
        self.progress_bar.set(val)
        self.status_label.configure(text=f"Processing... {int(val*100)}%")

    def process_video(self, alpha, fl, fh):
        try:
            h, w, c, n_f = self.vid_data.shape
            
            # Convert to YIQ
            self.after(0, lambda: self.status_label.configure(text="Converting to YIQ..."))
            vid_yiq = np.zeros_like(self.vid_data)
            for f in range(n_f):
                vid_yiq[:, :, :, f] = rgb2ntsc(self.vid_data[:, :, :, f])
            
            vid_luma = vid_yiq[:, :, 0, :]
            
            # Amplify
            magnified_luma = phase_amplify(
                vid_luma, alpha, fl, fh, self.fps, 
                progress_callback=lambda v: self.after(0, self.update_progress, v)
            )
            
            # Reconstruct
            self.after(0, lambda: self.status_label.configure(text="Reconstructing RGB..."))
            magnified_vid_yiq = vid_yiq.copy()
            magnified_vid_yiq[:, :, 0, :] = magnified_luma
            
            magnified_vid_rgb = np.zeros_like(self.vid_data)
            for f in range(n_f):
                magnified_vid_rgb[:, :, :, f] = ntsc2rgb(magnified_vid_yiq[:, :, :, f])
            
            # Save
            self.after(0, lambda: self.status_label.configure(text="Saving video..."))
            out_dir = "output"
            if not os.path.exists(out_dir):
                os.makedirs(out_dir)
            
            base_name = os.path.basename(self.video_path).split('.')[0]
            out_path = os.path.join(out_dir, f"{base_name}_mag_alpha{alpha}_f{fl}-{fh}.mp4")
            save_video(magnified_vid_rgb, out_path, self.fps)
            
            # Show preview of last frame
            self.after(0, lambda: self.show_preview(magnified_vid_rgb[:, :, :, -1], self.res_canvas))
            self.after(0, lambda: messagebox.showinfo("Success", f"Processing complete!\nSaved to: {out_path}"))
            self.after(0, lambda: self.status_label.configure(text=f"Done. Saved to {out_path}"))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Processing failed: {str(e)}"))
            self.after(0, lambda: self.status_label.configure(text="Processing failed"))
        finally:
            self.after(0, lambda: self.start_button.configure(state="normal"))
            self.after(0, lambda: self.open_button.configure(state="normal"))

def main():
    app = App()
    app.mainloop()

if __name__ == "__main__":
    main()
