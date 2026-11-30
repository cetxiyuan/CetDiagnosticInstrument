# CetDiagnosticInstrument 构建与运行指南

## 环境要求

| 组件 | 版本要求 | 备注 |
|------|----------|------|
| 操作系统 | Windows 7/8/10/11 | 仅支持 Windows |
| Qt | 5.15.2 | MinGW 32-bit 版本 |
| 编译器 | MinGW 8.1.0（32-bit，mingw810_32） | 随 Qt 5.15.2 安装 |
| CMake | 3.16+ | CMake 构建方式 |
| qmake | 随 Qt 安装 | qmake 构建方式 |
| C++ 标准 | C++17 | 必须在编译器标志中启用 |
| 周立功 CAN 驱动 | ControlCAN.dll | 设备驱动，运行时必需 |

## 获取源代码

```shell
# 克隆或进入源代码目录
cd CetDiagnosticInstrument
```

源代码目录结构见架构设计文档的模块划分章节。

## 依赖安装

### Qt 5.15.2 MinGW 32-bit

1. 从 Qt 官网下载 Qt 5.15.2 for Windows（MinGW 32-bit）
2. 安装时勾选以下组件：
   - Qt 5.15.2 → MinGW 8.1.0 32-bit
   - Developer and Designer Tools → MinGW 8.1.0 32-bit
   - Developer and Designer Tools → CMake 3.16+

> 本项目仅依赖 Widgets / Network 模块（见 `CMakeLists.txt`、`CetDiagnosticInstrument.pro`），无需 Qt Charts。

### 周立功 CAN 驱动

1. 从周立功官网下载 USBCAN 设备驱动
2. 安装驱动后，`ControlCAN.dll` 和 `ControlCAN.lib` 位于驱动安装目录
3. 确认 `ControlCAN.lib` 已放置在 `libs/` 目录下

### CetProductWizard（产品向导插件）

`libs/CetProductWizard.dll` 随源码提供。构建时链接 `CetProductWizard`（`CMakeLists.txt` 的 `-lCetProductWizard`；`.pro` 的 `LIBS += -L$$PWD/libs -lCetProductWizard`，并含 `INCLUDEPATH += $$PWD/../../CetToolDLLs` 头文件搜索路径）。运行时该 DLL 必须与 `CetDiagnosticInstrument.exe` **同目录**（启动时经 SHA256 自校验），不能放进 `plugins/`。

### CMake 构建依赖

```shell
# 确保 CMake 在 PATH 中
cmake --version  # 应显示 3.16+

# 确保 Qt5 在 PATH 中或设置 CMAKE_PREFIX_PATH
set CMAKE_PREFIX_PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32
```

## 构建步骤

### 方式一：CMake 命令行（推荐）

```shell
cd CetDiagnosticInstrument\CetDiagnosticInstrument

# 创建构建目录
mkdir build
cd build

# 配置（指定 Qt 路径）
cmake .. -G "MinGW Makefiles" ^
  -DCMAKE_PREFIX_PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32 ^
  -DCMAKE_BUILD_TYPE=Release

# 编译
cmake --build . --parallel

# 输出文件：build\CetDiagnosticInstrument.exe
```

### 方式二：CMake + Ninja

```shell
cd CetDiagnosticInstrument\CetDiagnosticInstrument\build

cmake .. -G "Ninja" ^
  -DCMAKE_PREFIX_PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32 ^
  -DCMAKE_BUILD_TYPE=Release

ninja
```

### 方式三：qmake

```shell
cd CetDiagnosticInstrument\CetDiagnosticInstrument

# 设置 Qt 环境
set PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32\bin;%PATH%

qmake CetDiagnosticInstrument.pro
mingw32-make
```

### 方式四：Qt Creator

1. 打开 Qt Creator
2. File → Open File or Project → 选择 `CetDiagnosticInstrument.pro` 或 `CMakeLists.txt`
3. 配置 Kit：选择 "Desktop Qt 5.15.2 MinGW 32-bit"
4. 构建配置选择 Release
5. 点击 Build → Build Project（或按 Ctrl+B）

## 运行方式

### 调试模式

```shell
cd CetDiagnosticInstrument\CetDiagnosticInstrument\build

# 直接运行（需要 Qt DLL 在 PATH 中）
set PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32\bin;%PATH%
CetDiagnosticInstrument.exe

# 或在 Qt Creator 中按 F5 调试运行
```

### 发布模式

发布版本需要完整的运行环境，包括 Qt DLL、插件和依赖：

```
CetDiagnosticInstrument-Release/
├── CetDiagnosticInstrument.exe     # 主程序
├── ControlCAN.dll                  # CAN 驱动
├── CetProductWizard.dll            # 产品向导
├── libcrypto-1_1.dll               # OpenSSL
├── libssl-1_1.dll                  # OpenSSL
├── platforms/
│   └── qwindows.dll               # Qt 平台插件
├── styles/
│   └── qwindowsvistastyle.dll     # Qt 样式插件
├── plugins/
│   ├── CetPlugins.ini             # 插件发现配置
│   ├── CetLogManagerPlugin.dll
│   ├── CetLicensePlugin.dll
│   ├── CetUpdatePlugin.dll
│   ├── CetProgressPlugin.dll
│   ├── CetCANPlugin.dll            # CAN 工具插件
│   └── purchase.html
├── kerneldlls/
│   ├── kerneldll.ini              # 内核 DLL 映射配置
│   ├── usbcan.dll / PCI5121.dll / CANET_TCP.dll / CANETE.dll
│   ├── CANWIFI_TCP.dll / CANWIFI_UDP.dll / CAN232.dll
│   └── gisadll.dll / gpcidll.dll / isa5420.dll / PC104*.dll
├── iconengines/                    # qsvgicon.dll
├── imageformats/                   # qgif/qico/qjpeg/qsvg 等图片插件
├── Qt5Core.dll
├── Qt5Gui.dll
├── Qt5Network.dll
├── Qt5Widgets.dll
└── Qt5Svg.dll
```

> `libgcc_s_dw2-1.dll`、`libstdc++-6.dll`、`libwinpthread-1.dll` 等 MinGW 运行库由 `windeployqt` 一并收集，必须随包发布。
> `CetProductWizard.dll` 必须与 exe 同目录（`CetToolPluginContext` 启动时会校验其 SHA256），不能放进 `plugins/`。

使用 `windeployqt` 自动收集 Qt 依赖：

```shell
cd CetDiagnosticInstrument-Release

# 自动部署 Qt 依赖
windeployqt --release --no-translations CetDiagnosticInstrument.exe
```

## 常见问题

### 1. "找不到串口/CAN 设备"

**原因**：周立功 CAN 驱动未安装或设备未连接。

**解决**：
1. 确认 USBCAN 设备已通过 USB 连接
2. 在设备管理器中确认设备驱动已正确安装
3. 确认 `ControlCAN.dll` 与可执行文件在同一目录

### 2. "VCI_OpenDevice 返回 0"

**原因**：设备类型参数不匹配或设备被其他程序占用。

**解决**：
1. 确认选择了正确的设备型号（USBCAN-1/2/2A/E-U/2E-U）
2. 关闭其他使用 CAN 设备的程序
3. 尝试重新插拔 USB 设备

### 3. "应用程序无法启动 (0xc000007b)"

**原因**：32 位/64 位 DLL 混用。

**解决**：
1. 确保所有 Qt DLL 和 `ControlCAN.dll` 都是 32 位版本
2. 使用 Dependency Walker 检查可执行文件和 DLL 的位数

### 4. "CMake 找不到 Qt5"

**原因**：CMake 不知道 Qt5 安装位置。

**解决**：
```shell
# 设置 CMAKE_PREFIX_PATH 指向 Qt5 安装目录
cmake .. -DCMAKE_PREFIX_PATH=C:\Qt\Qt5.15.2\5.15.2\mingw81_32
```

### 5. 编译错误 "C++17 required"

**原因**：编译器不支持 C++17 或未启用。

**解决**：
- CMake：确保 `CMakeLists.txt` 中设置了 `set(CMAKE_CXX_STANDARD 17)`
- qmake：在 `.pro` 文件中添加 `CONFIG += c++17`

### 6. 插件加载失败

**原因**：插件 DLL 不在 `./plugins/` 目录下。

**解决**：
1. 确认插件 DLL 文件存在于 `CetDiagnosticInstrument.exe` 所在目录的 `plugins/` 子目录中
2. 确认插件 DLL 是用相同 Qt 版本编译的

---

## 硬件设备配置与接线

### 支持的设备型号

软件在 `MainWindow` 构造函数中通过 `m_mapDevtype` 注册设备类型，**界面下拉框只提供以下 5 个 USB 条目**（对应 `ControlCAN.h` 中的 USB 设备类型常量）：

| 界面条目 | 类型ID 宏 | 值 | CAN通道数 | 说明 |
|----------|-----------|----|-----------|------|
| VCI_USBCAN1(I+) | `VCI_USBCAN1` | 3 | 1 | 单通道，基础款 |
| VCI_USBCAN2(II+) | `VCI_USBCAN2` | 4 | 2 | 双通道，最常用 |
| VCI_USBCAN2A | `VCI_USBCAN2A` | 4 | 2 | 与 USBCAN2 同类型ID |
| VCI_USBCAN_E_U | `VCI_USBCAN_E_U` | 20 | 1 | 增强型单通道 |
| VCI_USBCAN_2E_U | `VCI_USBCAN_2E_U` | 21 | 2 | 增强型双通道 |

> **日常使用推荐**：USBCAN-II（类型ID=4），双通道，驱动稳定，免外部供电。

> **注意**：`ControlCAN.h` 还声明了 PCI/PCIe、CAN-Ethernet、WiFi CAN 等设备类型常量（如 `VCI_PCI5121=1`、`VCI_CANETTCP=17`、`VCI_WIFICAN_TCP=25` 等），但**本软件界面未注册这些型号**，无法在软件中选择。若要支持，需按「扩展点 → 新增 CAN 设备类型」修改 `mainwindow.cpp` 中 `m_mapDevtype` 的初始化内容。

### 硬件接线

#### CAN 总线接口定义

周立功 USBCAN 系列设备使用 DB9 公头接口：

```
DB9 公头（设备侧）正视图：
  ┌─────────────────────┐
  │  1   2   3   4   5  │
  │    6   7   8   9    │
  └─────────────────────┘

引脚定义：
  Pin 2 — CAN_L（CAN 低）
  Pin 7 — CAN_H（CAN 高）
  Pin 3 — GND（信号地，可选）
```

#### 与 ECU 接线

```
USBCAN 设备          ECU / 目标设备
─────────────        ──────────────
  Pin 7 (CAN_H) ──── CAN_H
  Pin 2 (CAN_L) ──── CAN_L
  Pin 3 (GND)   ──── GND（建议连接，减少共模干扰）
```

#### 终端电阻

CAN 总线两端各需接 **120Ω 终端电阻**：

```
USBCAN ──[120Ω]── CAN 总线 ──[120Ω]── ECU
```

- USBCAN-II 设备内置终端电阻开关，拨到 ON 位置即可启用
- 若总线上已有终端电阻，不要重复添加（会导致阻抗过低，通信异常）
- 短距离（< 1m）测试时可不接终端电阻

#### 双通道设备通道选择

USBCAN-II 有两个 DB9 接口（CH0 和 CH1），软件中通道编号从 0 开始：
- 通道 0 → 设备上标注 CAN1 的接口
- 通道 1 → 设备上标注 CAN2 的接口

### 软件配置步骤

在主窗口工具栏依次配置：

| 配置项 | 说明 | 常用值 |
|--------|------|--------|
| 设备类型 | 下拉选择硬件型号 | USBCAN-II |
| 设备索引 | 同型号多设备时区分，从 0 开始 | 0 |
| CAN 通道 | 选择使用哪个通道 | 0（CH1） |
| 波特率 | 必须与总线一致 | 500Kbps |

### 波特率配置

软件支持以下波特率，对应的寄存器值（Timing0/Timing1）：

| 波特率 | Timing0 | Timing1 | 适用场景 |
|--------|---------|---------|----------|
| 1000 Kbps | 0x00 | 0x14 | 高速短距离 |
| 800 Kbps | 0x00 | 0x16 | 高速 |
| **500 Kbps** | **0x00** | **0x1C** | **汽车诊断最常用** |
| 250 Kbps | 0x01 | 0x1C | 标准汽车 CAN |
| 125 Kbps | 0x03 | 0x1C | 低速 CAN |
| 100 Kbps | 0x04 | 0x1C | 低速 |
| 50 Kbps | 0x09 | 0x1C | 极低速 |
| 20 Kbps | 0x18 | 0x1C | 极低速 |
| 10 Kbps | 0x31 | 0x1C | 极低速 |
| 5 Kbps | 0xBF | 0xFF | 最低速 |

> 汽车 ECU 诊断通常使用 **500 Kbps**，部分车型使用 250 Kbps，请以 ECU 规格书为准。

### CAN ID 配置

在「自动诊断」对话框中按协议页分别配置。各字段含义与软件内置默认值（见 `autodiagnose.ui`）如下：

| 配置项 | 说明 | UDS 默认 | CCP 默认 | XCP 默认 |
|--------|------|----------|----------|----------|
| 启动 CAN ID | 点击"自动诊断"时首发帧的目标 ID | `18DAEEFA` | `0000010A` | `18DAEEFA` |
| 启动数据 | 首发帧的数据字节（空格分隔，十六进制） | `02 FE 01 00 00 00 00 00` | `02 FE 01 00 00 00 00 00` | `02 FE 01 00 00 00 00 00` |
| 请求 CAN ID | 诊断仪发出、软件（ECU 模拟）接收的请求帧 ID | `18DA7FFA` | `0100` | `0100` |
| 响应 CAN ID | 软件模拟 ECU 回复的帧 ID | `18DAFA7F` | `0101` | `0101` |

> - 请求 CAN ID 是**软件监听**的 ID（`UDS_ecmHandle` 等首先判断 `canid == m_reqcanid`，不匹配直接返回），不是软件发出的 ID。
> - CAN ID 大于 `0xFFFF` 时软件自动使用 29 位扩展帧（见 `sendCanData()`），因此默认值 `18DAxxxx` 均为扩展帧。
> - 若使用经典的标准寻址（11 位）UDS，可自行改为 0x7E0（请求）/ 0x7E8（响应）/ 0x7DF（功能寻址）。

流控相关默认值：`流控帧响应` 复选框默认勾选，帧间隔文本框默认 `10`（ms）。

### 验收码和屏蔽码

控制硬件层 CAN ID 过滤（在 `VCI_INIT_CONFIG` 中配置）：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| AccCode | 验收码 | 0x00000000 |
| AccMask | 屏蔽码 | 0xFFFFFFFF（接收全部） |
| Filter | 过滤方式 | 1（单滤波） |

屏蔽码 0xFFFFFFFF 表示接收所有 CAN ID，通常保持默认即可，使用软件层过滤器（FilterDialog）进行精细过滤。

### 发送类型说明

| 值 | 模式 | 说明 |
|----|------|------|
| 0 | 正常发送 | 标准发送，等待 ACK |
| 1 | 单次发送 | 只发送一次，不重试 |
| 2 | 自发自收 | 发送后自己接收（回环测试） |
| 3 | 单次自发自收 | 单次回环测试 |

> 正常使用选 **0（正常发送）**，回环测试时选 2。

### CAN 初始化流程

```
1. VCI_OpenDevice(DevType, DevIndex, 0)
   └─ 打开设备，建立 USB 连接
      （源码中第三个参数传入的是通道号 m_chanel，该参数在驱动中为 Reserved）

2. VCI_InitCAN(DevType, DevIndex, Channel, &config)
   └─ 配置波特率、验收码、过滤方式

3. VCI_StartCAN(DevType, DevIndex, Channel)
   └─ 启动 CAN 控制器，开始收发

4. canThread->start(QThread::HighestPriority)
   └─ 启动接收线程，每 20μs 轮询一次
```

断开时：
```
VCI_CloseDevice(DevType, DevIndex)
└─ 关闭设备，停止所有通道
```

### 硬件故障排查

#### 设备打开成功但收不到数据

**原因**：波特率与总线不匹配、终端电阻缺失或过多、CAN_H/CAN_L 接反

**解决**：
1. 用示波器确认总线波特率
2. 检查终端电阻（总线两端各 120Ω，并联后约 60Ω）
3. 交换 CAN_H 和 CAN_L 接线

#### 总线报 ERR_CAN_BUSOFF

**原因**：总线错误计数超过阈值，控制器进入 Bus-Off 状态

**解决**：
1. 断开设备重新连接（软件会重新初始化）
2. 检查总线物理连接和终端电阻
3. 确认总线上没有其他设备发送错误帧

#### 发送帧失败（ERROR_SEND）

**原因**：总线处于 Bus-Off 状态、发送缓冲区满、总线上没有其他节点应答（ACK 错误）

**解决**：
1. 确认总线上至少有一个其他 CAN 节点在线
2. 重新初始化设备
3. 降低发送频率
