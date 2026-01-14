# 基于相位的视频运动处理 (Python 版)

本项目是 Wadhwa 等人在 SIGGRAPH 2013 上发表的 **基于相位的视频运动处理 (Phase-Based Video Motion Processing)** 算法的 Python 实现。

我们将原始的 MATLAB 实现转换为了现代的、纯 Python 编写的应用程序，并配备了图形用户界面 (GUI)。

## 🚀 功能特性

- **纯 NumPy/SciPy 实现**：所有核心数学逻辑（包括复数可调金字塔）均使用 NumPy 从零开始实现，确保 100% 控制算法流程，并精确复现原始论文的数学细节。
- **现代 GUI 界面**：基于 `CustomTkinter` 开发，提供直观的参数调节滑块和处理进度显示。
- **进度实时追踪**：在计算密集型的放大过程中提供实时的进度条和状态更新。
- **多线程优化**：图像处理在后台线程运行，确保 GUI 界面在处理大文件时依然流畅。
- **详尽的技术文档**：提供中英文双语的设计分析文档和算法说明。

## 🛠️ 安装指南

本项目使用 [uv](https://github.com/astral-sh/uv) 进行高效的 Python 包管理。

1. **克隆仓库**：
   ```bash
   git clone <repository_url>
   cd Phase-Based-Video-Motion-Processing
   ```

2. **同步依赖**：
   ```bash
   uv sync
   ```
   > [!TIP]
   > **中国大陆用户推荐命令：**
   > 如果您在下载 `OpenCV` 或 `SciPy` 等大包时遇到网络超时，推荐使用清华镜像源：
   > ```bash
   > uv sync --index https://pypi.tuna.tsinghua.edu.cn/simple
   > ```
   >
   > **关于云同步盘 (OneDrive/iCloud) 的提示：**
   > 如果您在同步时遇到 `os error 396` (incompatible hardlinks) 错误，请使用以下命令禁用硬链接：
   > ```bash
   > uv sync --link-mode=copy
   > ```
   >
   > **关于“文件被占用” (os error 32) 的提示：**
   > 如果遇到 `os error 32`，表示文件被其他进程（如 OneDrive）锁定。请尝试：
   > 1. 关闭所有编辑器（如 VS Code, PyCharm）。
   > 2. 暂时**暂停** OneDrive 或 iCloud 的同步。
   > 3. 手动删除 `.venv` 文件夹：`rmdir /s /q .venv`
   > 4. 再次运行同步命令。

## 💻 使用说明

### 图形界面模式 (GUI)
推荐通过 GUI 使用本工具：
```bash
uv run phase-video-gui
```
1. 点击 **"Open Video"** 选择您的输入视频。
2. 调节 **Alpha** (放大倍数) 和 **Frequency Range** (感兴趣的频率范围，单位 Hz)。
3. 点击 **"Start Processing"**。
4. 处理结果将自动保存到 `output/` 目录下。

### 命令行模式 (CLI)
适用于批量处理或测试：
```bash
uv run phase-video-mag <视频路径> [alpha] [低频] [高频]
```

## 📖 相关文档

详细的设计文档已存放在 `docs/` 文件夹中：

| 文档名称 | 描述 | 英文链接 |
| :--- | :--- | :--- |
| [用户需求文档 (URD_CN.md)](docs/URD_CN.md) | 定义功能与性能要求 | [URD.md](docs/URD.md) |
| [公理设计分析 (ADA_CN.md)](docs/ADA_CN.md) | 系统功能映射分析 | [ADA.md](docs/ADA.md) |
| [算法说明文档 (ASD_CN.md)](docs/ASD_CN.md) | 数学原理与实现细节 | [ASD.md](docs/ASD.md) |
| [模块设计文档 (MDD_CN.md)](docs/MDD_CN.md) | 软件架构与接口描述 | [MDD.md](docs/MDD.md) |
| [测试驱动设计 (TDD_CN.md)](docs/TDD_CN.md) | 验证方案与测试策略 | [TDD.md](docs/TDD.md) |

## 📚 参考文献

- **论文**: [Phase-Based Video Motion Processing](http://people.csail.mit.edu/nwadhwa/phase-video/), Wadhwa et al., ACM Transactions on Graphics (Proceedings SIGGRAPH 2013).
- **原始代码**: [Eulerian Video Magnification Project](http://people.csail.mit.edu/mrub/vidmag/).

## ⚖️ 许可说明
根据原始 MIT 实现指南，本项目代码仅供教育和研究目的使用。
