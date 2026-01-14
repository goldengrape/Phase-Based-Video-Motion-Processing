# User Requirements Document (URD)

## 1. Project Overview
The goal of this project is to develop a Python-based application that implements the "Phase-Based Video Motion Processing" algorithm (SIGGRAPH 2013). The application will provide a Graphical User Interface (GUI) for users to upload videos, specify motion magnification parameters, and process the videos to reveal subtle motions that are otherwise invisible to the naked eye.

## 2. Target Audience
- Researchers and students in computer vision and image processing.
- Engineers interested in structural health monitoring or vibration analysis.
- Artists or creators looking for creative video effects.

## 3. Functional Requirements
### 3.1 Video I/O
- **FR1.1**: User shall be able to upload common video formats (MP4, AVI, MOV).
- **FR1.2**: User shall be able to save the processed video to a local file.
- **FR1.3**: The system shall handle various frame rates and resolutions.

### 3.2 Motion Processing
- **FR2.1**: The system shall implement Phase-Based Motion Magnification using Complex Steerable Pyramids.
- **FR2.2**: User shall be able to specify the magnification factor (Alpha).
- **FR2.3**: User shall be able to specify a temporal bandpass filter (Frequency range).
- **FR2.4**: The system shall support both "Phase Amplify" and optional modern features like "Motion Attenuation".

### 3.3 GUI Features
- **FR3.1**: Display Original vs. Processed video preview (at least keyframes).
- **FR3.2**: Progress bar for the processing stage.
- **FR3.3**: Parameter controls (sliders/input boxes) for Alpha, Low-cut frequency, High-cut frequency, and Pyramid levels.

## 4. Non-Functional Requirements
### 4.1 Performance
- **NFR1.1**: The algorithm should be optimized for CPU performance using NumPy/SciPy.
- **NFR1.2**: Processing time should be reasonable (e.g., < 5x video duration for standard resolutions).

### 4.2 Usability
- **NFR2.1**: The GUI shall be intuitive and responsive.
- **NFR2.2**: Provide clear error messages for invalid video files or parameters.

### 4.3 Portability
- **NFR3.1**: The application shall run on Windows, macOS, and Linux (Python-based).

## 5. Scope and Constraints
- The project focuses on the 2013 Phase-Based algorithm (not the 2012 Linear one, though color amplification is a 2012 feature).
- Real-time processing for high-resolution video (4K) might not be achievable without GPU acceleration in this version.
