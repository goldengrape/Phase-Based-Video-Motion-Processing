# 模块设计文档 (MDD)

## 1. 系统架构
该应用程序采用模块化架构，将 GUI 关注点与核心图像处理逻辑分离。

```mermaid
graph TD
    GUI[GUIManager] --> VA[VideoHandler]
    GUI --> MA[MotionAmplifier]
    MA --> PP[PyramidProcessor]
    MA --> TF[TemporalFilter]
```

## 2. 模块说明

### 2.1 VideoHandler (视频处理器)
负责所有视频 I/O 操作和色彩空间转换。
- **`load_video(path)`**：使用 OpenCV 读取视频，并返回 YIQ 帧序列。
- **`save_video(frames, path, fps)`**：将 YIQ 帧序列写回 RGB 视频文件。
- **`rgb_to_yiq(frame)`**：将 RGB 帧转换为 YIQ。
- **`yiq_to_rgb(frame)`**：将 YIQ 帧转回 RGB。

### 2.2 PyramidProcessor (金字塔处理器)
处理帧的空间分解。
- **`get_filters(shape, levels, orientations)`**：生成复数可调金字塔的频域滤波器。
- **`decompose(frame, filters)`**：执行前向变换（FFT + 滤波器乘法 + IFFT）。
- **`reconstruct(pyramid, filters)`**：执行逆向变换（FFT + 滤波器乘法 + IFFT + 累加）。

### 2.3 MotionAmplifier (运动放大器)
相位操作的核心引擎。
- **`amplify(video_data, alpha, low_freq, high_freq, fps)`**：
    - 为每一帧调用 `PyramidProcessor.decompose`。
    - 提取相位。
    - 应用 `TemporalFilter`。
    - 根据 `alpha` 调制相位。
    - 调用 `PyramidProcessor.reconstruct`。

### 2.4 TemporalFilter (时间滤波器)
实现带通滤波逻辑。
- **`apply_bandpass(signal, low, high, fps)`**：使用 SciPy 的 `signal` 模块对时间轴上的相位信号应用 FIR 或 IIR 巴特沃斯滤波器。

### 2.5 GUIManager (界面管理器)
提供用户界面。
- **组件**：
    - 文件选择器。
    - 参数滑块（Alpha，频率范围）。
    - 预览窗口。
    - 进度可视化。

## 3. 数据结构
- **`PyramidLevel`**：表示一个层级/方向的复数 NumPy 数组。
- **`Pyramid`**：`PyramidLevel` 对象的列表。
- **`VideoData`**：4D NumPy 数组（帧数, 高度, 宽度, 通道）。
