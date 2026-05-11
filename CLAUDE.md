# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

CAN 诊断工具软件，用于汽车电子 ECU/DCU 模块的 OTA 升级和诊断，支持 UDS/CCP/XCP 协议。基于 Qt 5.15.2 (MinGW 32-bit) + C++17，仅支持 Windows 平台。

## 构建命令

项目支持 CMake 和 qmake 两种构建方式：

**CMake（推荐）：**
```bash
cd CetDiagnosticInstrument/build
cmake ..
cmake --build .
```

**qmake：**
```bash
cd CetDiagnosticInstrument
qmake CetDiagnosticInstrument.pro
make
```

构建要求：Qt 5.15.2 MinGW 32-bit，C++17，CMake 3.16+。

## 版本管理

版本号定义在 `CetDiagnosticInstrument/version.h`，修改版本时同步更新该文件。版本编码格式：`(CXYQK5152.CDSI<版本>.G<日期>)`，其中日期编码 G=26年，数字为月日。

发布流程：
- `CetDiagnosticInstrument-Release/` — 完整运行环境（含 Qt DLL、依赖库）
- `CetDiagnosticInstrument-Patch/` — 仅主程序 exe（补丁更新）
- `CetDiagnosticInstrument-Setup/` — Inno Setup 安装包构建

## 代码架构

```
CetDiagnosticInstrument/
├── main.cpp                  # 入口，高 DPI 支持
├── version.h                 # 版本号定义
├── mainwindow/               # 主窗口 + 插件接口定义
├── canthread/                # CAN 收发线程（UDS/CCP/XCP 协议处理）
├── diagnose/                 # 自动诊断对话框
├── filter/                   # CAN ID 过滤器对话框
├── includes/ControlCAN.h     # 周立功 CAN 设备驱动 API
└── libs/                     # CetProductWizard.dll、ControlCAN.lib
```

**核心类关系：**
- `MainWindow` — 主窗口，持有 `MyCanThread` 实例
- `MyCanThread` (QThread) — CAN 总线收发，内含 UDS/CCP/XCP 协议处理逻辑
- `FilterDialog` — CAN ID 过滤配置
- `AutoDiagnose` — 诊断协议参数配置
- 插件接口（通过 `CetProductWizard.dll` 加载）：`CetLicenseInterface`、`CetUpdateInterface`、`CetProgressInterface`、`CetLogManagerInterface`

## 外部依赖

- `ControlCAN.dll/lib` — 周立功 USBCAN 系列设备驱动（支持 30+ 型号）
- `CetProductWizard.dll` — 产品向导插件（许可证、更新、进度、日志）
- Qt5: Widgets、Network、Svg 模块
- OpenSSL 1.1（`libcrypto-1_1.dll`、`libssl-1_1.dll`）

## 注意事项

- 项目为 32-bit 可执行文件，必须使用 MinGW 32-bit 工具链
- 无测试目录，目前没有自动化测试
- `.gitignore` 排除了 `build/` 目录和隐藏文件（`.gitignore` 和 `.gitattributes` 除外）
- Git LFS 管理 png/jpg/mp4 等大文件
