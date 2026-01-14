# Phase-Based Video Motion Processing (Python)

A Python implementation of the **Phase-Based Video Motion Processing** algorithm, originally published by Wadhwa et al. at SIGGRAPH 2013.

This project converts the original MATLAB implementation into a modern, pure-Python application with a Graphical User Interface (GUI).

## 🚀 Features

- **Pure NumPy/SciPy Implementation**: All core mathematical logic, including the Complex Steerable Pyramid, is implemented from scratch using NumPy to ensure 100% control and exact reproduction of the original algorithm.
- **Modern GUI**: A user-friendly interface built with `CustomTkinter` for easy parameter tuning and video processing.
- **Progress Tracking**: Real-time progress bar and status updates during the computation-heavy magnification process.
- **Multi-threaded**: UI remains responsive while the heavy image processing runs in the background.
- **Comprehensive Documentation**: Detailed design and algorithm documents in both English and Chinese.

## 🛠️ Installation

This project uses [uv](https://github.com/astral-sh/uv) for fast and reliable Python package management.

1. **Clone the repository**:
   ```bash
   git clone <repository_url>
   cd Phase-Based-Video-Motion-Processing
   ```

2. **Sync dependencies**:
   ```bash
   uv sync
   ```
   > [!TIP]
   > **中国大陆用户推荐命令 (Mainland China users):**
   > 如果您在下载依赖（如 OpenCV, SciPy）时遇到网络超时或下载缓慢，推荐使用国内镜像源：
   > ```bash
   > uv sync --index https://pypi.tuna.tsinghua.edu.cn/simple
   > ```
   >
   > **Note on Cloud Sync (OneDrive/iCloud):**
   > If you see error `os error 396` (incompatible hardlinks), please use:
   > ```bash
   > uv sync --link-mode=copy
   > ```
   >
   > **Note on "File in Use" (os error 32):**
   > If you see error `os error 32`, it means another process (like OneDrive) has locked the file. To fix:
   > 1. Close any open IDE (VS Code, PyCharm).
   > 2. Pause OneDrive/iCloud sync.
   > 3. Delete the `.venv` folder: 
   >    - CMD: `rmdir /s /q .venv`
   >    - PowerShell: `Remove-Item -Recurse -Force .venv`
   > 4. Run the sync command again.

## 💻 Usage

### Graphical Interface (GUI)
The easiest way to use the tool is via the GUI:
```bash
uv run phase-video-gui
```
1. Click **"Open Video"** to select your input file.
2. Adjust **Alpha** (Magnification factor) and **Frequency Range** (Hz).
3. Click **"Start Processing"**.
4. The result will be saved in the `output/` directory.

### Command Line (CLI)
For batch processing or testing, you can use the CLI:
```bash
uv run phase-video-mag <video_path> [alpha] [low_freq] [high_freq]
```

## 📖 Documentation

Detailed documents are available in the `docs/` folder:

| Document | Description | Chinese Version |
| :--- | :--- | :--- |
| [URD.md](docs/URD.md) | User Requirements Document | [URD_CN.md](docs/URD_CN.md) |
| [ADA.md](docs/ADA.md) | Axiomatic Design Analysis | [ADA_CN.md](docs/ADA_CN.md) |
| [ASD.md](docs/ASD.md) | Algorithm Specification | [ASD_CN.md](docs/ASD_CN.md) |
| [MDD.md](docs/MDD.md) | Module Design Document | [MDD_CN.md](docs/MDD_CN.md) |
| [TDD.md](docs/TDD.md) | Test-Driven Design | [TDD_CN.md](docs/TDD_CN.md) |

## 📚 References

- **Paper**: [Phase-Based Video Motion Processing](http://people.csail.mit.edu/nwadhwa/phase-video/), Wadhwa et al., ACM Transactions on Graphics (Proceedings SIGGRAPH 2013).
- **Original Code**: [Eulerian Video Magnification Project](http://people.csail.mit.edu/mrub/vidmag/).

## ⚖️ License
This code is supplied for educational purposes only, as per the original MIT implementation guidelines.
