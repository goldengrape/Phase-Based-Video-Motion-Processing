# Axiomatic Design Analysis (ADA)

## 1. Introduction
Axiomatic Design is a systems design methodology that uses matrix methods to systematically analyze the transformation of customer needs into functional requirements, design parameters, and process variables.

## 2. Level 0: Strategic Mapping
**Customer Need**: A GUI tool to amplify subtle motions in video using phase-based processing.

| Functional Requirement (FR) | Design Parameter (DP) |
| :--- | :--- |
| **FR0**: Amplify subtle motions in input video | **DP0**: Phase-Based Motion Magnification System |

## 3. Level 1: Functional Decomposition

| Functional Requirement (FR) | Design Parameter (DP) |
| :--- | :--- |
| **FR1**: Manage Video I/O | **DP1**: OpenCV Video Module |
| **FR2**: Decompose Frames Spatially | **DP2**: Complex Steerable Pyramid (PyrTools) |
| **FR3**: Extract and Filter Motion Signals | **DP3**: Temporal Bandpass Filter (FIR/IIR) |
| **FR4**: Amplify and Reconstruct | **DP4**: Phase Modulation and Inverse Pyramid |
| **FR5**: Provide User Control | **DP5**: CustomTkinter GUI |

## 4. Design Matrix (A)
The relationship between FRs and DPs can be expressed as $\{FR\} = [A] \{DP\}$.

```mermaid
graph TD
    FR1["FR1: Video I/O"] --> DP1["DP1: OpenCV"]
    FR2["FR2: Spatial Deco"] --> DP2["DP2: Steerable Pyramid"]
    FR3["FR3: Motion Filter"] --> DP3["DP3: Temporal Filter"]
    FR4["FR4: Reconstruction"] --> DP4["DP4: Phase Synth"]
    FR5["FR5: User Control"] --> DP5["DP5: GUI"]
```

| | DP1 | DP2 | DP3 | DP4 | DP5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **FR1** | X | | | | |
| **FR2** | | X | | | |
| **FR3** | | X | X | | |
| **FR4** | | X | | X | |
| **FR5** | X | | | | X |

**Analysis**:
- The design is **Decoupled**. 
- FR3 (Motion Filter) depends on DP2 (Spatial Deco) because filtration happens on pyramid levels.
- FR4 (Reconstruction) depends on DP2 (Spatial Deco) because inverse transform requires the filters used in decomposition.
- FR5 (User Control) interacts with DP1 (Video I/O) for file selection.

## 5. Axiomatic Compliance
- **Independence Axiom**: Maintained by separating the spatial decomposition (Pyramid) from the temporal filtering (Bandpass).
- **Information Axiom**: Complexity is minimized by using established libraries (NumPy, OpenCV) and a modular approach.
