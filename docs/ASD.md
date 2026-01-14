# Algorithm Specification Document (ASD)

## 1. Introduction
This document specifies the mathematical and logical implementation of the Phase-Based Video Motion Processing algorithm as described by Wadhwa et al. (2013).

## 2. Core Concepts
Traditional Eulerian Video Magnification (2012) uses linear filtering, which can introduce artifacts and noise. The phase-based approach uses the phase of complex-valued steerable pyramids to represent and manipulate motion, which is more robust and allows for larger magnification factors.

## 3. Mathematical Framework

### 3.1 Complex Steerable Pyramid
The input video frame $I(x,y)$ is decomposed into a complex steerable pyramid. Each level $L$ of the pyramid at orientation $\theta$ is represented as:
$$S_{\omega, \theta}(x, y, t) = A_{\omega, \theta}(x, y, t) e^{i \phi_{\omega, \theta}(x, y, t)}$$
Where:
- $A$ is the amplitude (local contrast).
- $\phi$ is the phase (local motion).

### 3.2 Phase Extraction
The phase $\phi$ is obtained as:
$$\phi(x, y, t) = \text{atan2}(\text{Im}(S), \text{Re}(S))$$
To compute motion relative to a reference frame (usually the first frame), we compute the phase difference:
$$\Delta\phi(x, y, t) = \text{unwrap}(\phi(x, y, t) - \phi(x, y, 0))$$

### 3.3 Temporal Filtering
The phase signal $\Delta\phi$ is passed through a temporal bandpass filter $F$ (e.g., FIR or IIR):
$$\psi(x, y, t) = F(\Delta\phi(x, y, t))$$
This $\psi$ represents the isolated motion within the frequency band of interest.

### 3.4 Phase Magnification
The filtered phase is magnified by a factor $\alpha$:
$$\hat{\phi}(x, y, t) = \phi(x, y, t) + \alpha \cdot \psi(x, y, t)$$
Optionally, spatial smoothing (Gaussian blur) can be applied to the phase $\psi$ before magnification to reduce noise:
$$\psi_{\text{smooth}} = G_{\sigma} \ast \psi$$

### 3.5 Reconstruction
The magnified frame is synthesized by applying the inverse transform to the modified pyramid levels:
$$\hat{S}_{\omega, \theta} = A_{\omega, \theta} e^{i \hat{\phi}_{\omega, \theta}}$$
The final output frame is:
$$\hat{I} = \text{InversePyramid}(\hat{S})$$

## 4. Implementation Details
- **Filtering**: Use FFT-based spatial filtering for efficiency.
- **Color Space**: Work in NTSC color space (YIQ), amplifying only the Y (Luminance) channel.
- **Pyramid Types**: Support 'octave', 'half-octave', and 'smooth-half-octave' pyramids.
