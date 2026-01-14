# 算法说明文档 (ASD)

## 1. 简介
本文件详细说明了 Wadhwa 等人 (2013) 提出的“基于相位的视频运动处理”算法的数学和逻辑实现。

## 2. 核心概念
传统的欧拉视频放大 (2012) 使用线性滤波，这可能会引入伪影和噪声。基于相位的方法利用复数可调金字塔（Complex Steerable Pyramids）的相位来表示和操作运动，这种方法更加鲁棒，并允许更大的放大因子。

## 3. 数学框架

### 3.1 复数可调金字塔
输入视频帧 $I(x,y)$ 被分解为复数可调金字塔。金字塔在特定方向 $\theta$ 的每个层级 $L$ 表示为：
$$S_{\omega, \theta}(x, y, t) = A_{\omega, \theta}(x, y, t) e^{i \phi_{\omega, \theta}(x, y, t)}$$
其中：
- $A$ 是振幅（局部对比度）。
- $\phi$ 是相位（局部运动）。

### 3.2 相位提取
相位 $\phi$ 通过下式获得：
$$\phi(x, y, t) = \text{atan2}(\text{Im}(S), \text{Re}(S))$$
为了计算相对于参考帧（通常是第一帧）的运动，我们计算相位差：
$$\Delta\phi(x, y, t) = \text{unwrap}(\phi(x, y, t) - \phi(x, y, 0))$$

### 3.3 时间滤波
相位信号 $\Delta\phi$ 通过一个时间带通滤波器 $F$（如 FIR 或 IIR）：
$$\psi(x, y, t) = F(\Delta\phi(x, y, t))$$
这里的 $\psi$ 表示在感兴趣频率带内分离出的运动。

### 3.4 相位放大
过滤后的相位通过因子 $\alpha$ 进行放大：
$$\hat{\phi}(x, y, t) = \phi(x, y, t) + \alpha \cdot \psi(x, y, t)$$
可选地，在放大前可以对相位 $\psi$ 应用空间平滑（高斯模糊）以减少噪声：
$$\psi_{\text{smooth}} = G_{\sigma} \ast \psi$$

### 3.5 重建
通过对修改后的金字塔层级应用逆变换来合成放大后的帧：
$$\hat{S}_{\omega, \theta} = A_{\omega, \theta} e^{i \hat{\phi}_{\omega, \theta}}$$
最终的输出帧为：
$$\hat{I} = \text{InversePyramid}(\hat{S})$$

## 4. 实现细节
- **滤波**：使用基于 FFT 的空间滤波以提高效率。
- **色彩空间**：在 NTSC 色彩空间 (YIQ) 中工作，仅放大 Y（亮度）通道。
- **金字塔类型**：支持 'octave', 'half-octave', 和 'smooth-half-octave' 金字塔。
