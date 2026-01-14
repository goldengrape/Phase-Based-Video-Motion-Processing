# Module Design Document (MDD)

## 1. System Architecture
The application follows a modular architecture to separate the GUI concern from the core image processing logic.

```mermaid
graph TD
    GUI[GUIManager] --> VA[VideoHandler]
    GUI --> MA[MotionAmplifier]
    MA --> PP[PyramidProcessor]
    MA --> TF[TemporalFilter]
```

## 2. Module Descriptions

### 2.1 VideoHandler
Responsible for all Video I/O operations and color space transformations.
- **`load_video(path)`**: Reads video using OpenCV and returns a sequence of YIQ frames.
- **`save_video(frames, path, fps)`**: Writes a sequence of YIQ frames back to an RGB video file.
- **`rgb_to_yiq(frame)`**: Converts RGB frame to YIQ.
- **`yiq_to_rgb(frame)`**: Converts YIQ frame back to RGB.

### 2.2 PyramidProcessor
Handles the spatial decomposition of frames.
- **`get_filters(shape, levels, orientations)`**: Generates the frequency domain filters for the complex steerable pyramid.
- **`decompose(frame, filters)`**: Performs the forward transform (FFT + Filter multiplication + IFFT).
- **`reconstruct(pyramid, filters)`**: Performs the inverse transform (FFT + Filter multiplication + IFFT + Summation).

### 2.3 MotionAmplifier
The core engine for phase manipulation.
- **`amplify(video_data, alpha, low_freq, high_freq, fps)`**:
    - Calls `PyramidProcessor.decompose` for each frame.
    - Extracts phase.
    - Applies `TemporalFilter`.
    - Modulates phase by `alpha`.
    - Calls `PyramidProcessor.reconstruct`.

### 2.4 TemporalFilter
Implements the bandpass filtering logic.
- **`apply_bandpass(signal, low, high, fps)`**: Uses SciPy's `signal` module to apply FIR or IIR Butterworth filters to the temporal phase signals.

### 2.5 GUIManager
Provides the user interface.
- **Components**:
    - File selector.
    - Parameter sliders (Alpha, Frequency range).
    - Preview window.
    - Progress visualization.

## 3. Data Structures
- **`PyramidLevel`**: A complex NumPy array representing one level/orientation.
- **`Pyramid`**: A list of `PyramidLevel` objects.
- **`VideoData`**: A 4D NumPy array (Frames, Height, Width, Channels).
