# CetDiagnosticInstrument 维护者指南

## 代码风格规范

### 命名规则

| 类型 | 规则 | 示例 |
|------|------|------|
| 类名 | PascalCase | `MainWindow`, `MyCanThread`, `FilterDialog` |
| 方法名 | camelCase | `controlCanDevice()`, `setDeviceParam()` |
| 槽函数 | `slot` + PascalCase | `slotControlDevice()`, `slotShowLog()` |
| 信号 | 描述性名称 | `showInfoSignal()`, `errorInfoSignal()` |
| 成员变量 | `m_` 前缀 + camelCase | `m_devType`, `m_recvFrameCount` |
| 枚举 | UPPER_SNAKE_CASE | `DIPRO_UDS`, `ERROR_SEND` |
| 宏常量 | UPPER_SNAKE_CASE | `VER_MAJOR`, `VER_MINOR` |
| 头文件保护 | 传统 `#ifndef`/`#define` | `#ifndef MYCANTHREAD_H` |

### 缩进与格式

- 缩进：4 空格（不使用 Tab）
- 大括号：K&R 风格（左括号在行尾，右括号独占一行）
- 行宽：建议不超过 120 字符
- 空行：逻辑块之间使用空行分隔

### 注释风格

```cpp
// 单行注释用于简短说明

/*
 * 多行注释用于复杂逻辑说明
 * 或版权声明
 */

/// Doxygen 风格用于公开 API 文档（如需要）
```

### 头文件组织

```cpp
#ifndef CLASSNAME_H
#define CLASSNAME_H

// 1. Qt 头文件
#include <QWidget>
#include <QThread>

// 2. 外部库头文件
#include "ControlCAN.h"

// 3. 项目内部头文件
#include "filterdialog.h"

// 类声明...
#endif // CLASSNAME_H
```

## 版本控制工作流

### 分支策略

```
main (master)          ← 生产就绪版本
  │
  ├── develop          ← 日常开发集成
  │     │
  │     ├── feature/xxx  ← 新功能开发
  │     ├── bugfix/xxx   ← Bug 修复
  │     └── hotfix/xxx   ← 紧急修复
  │
  └── release/vX.X.X   ← 发布准备
```

### Commit 消息格式

遵循以下格式：

```
<类型>: <简短描述>

<详细描述（可选）>
```

**类型**：
- `Added` — 新功能
- `Fixed` — Bug 修复
- `Updated` — 功能增强/更新
- `Changed` — 行为变更
- `Removed` — 删除功能
- `Refactored` — 代码重构

**示例**：
```
Added: 支持 XCP 协议诊断功能

- 添加 XCP_ecmHandle 协议处理器
- 添加 XCP 协议配置页到 AutoDiagnose
- 添加 CCP_CMD_E 枚举
```

### 发布标签

```shell
# 发布正式版
git tag -a v4.7.0 -m "发布正式版 V4.7.0"
git push origin v4.7.0
```

## 测试方法

### 手动测试 CAN 功能

**测试环境准备**：
1. 准备两台 PC，各连接一个周立功 USBCAN 设备
2. 用 CAN 总线电缆连接两个设备（注意终端电阻）
3. 两台 PC 都运行 CetDiagnosticInstrument

**基本收发测试**：
1. 两台 PC 配置相同的波特率（如 500 Kbps）
2. 在设备 A 上发送数据，观察设备 B 是否收到
3. 验证收发帧计数是否一致

**协议测试**：
1. 设备 A 选择 UDS 协议，设置请求/响应 CAN ID
2. 设备 A 启用自动应答模式
3. 设备 B 发送 UDS 诊断请求（如 0x10 03）
4. 验证设备 A 是否返回正确的正响应（0x50 03）

**过滤功能测试**：
1. 发送多种 CAN ID 的数据帧
2. 配置过滤器只允许特定 ID 范围
3. 验证日志中只显示允许的 ID

### 虚拟 CAN 测试（无硬件）

使用 ZLGCAN 虚拟设备驱动（如果可用）：
1. 安装 ZLGCAN 虚拟设备驱动
2. 在 CetDiagnosticInstrument 中选择虚拟设备类型
3. 启用自动应答模式，发送诊断请求验证协议处理逻辑

### 日志验证

- 检查日志输出的时间戳格式是否正确
- 验证十六进制数据显示的大小写切换
- 验证日志保存功能（文件内容完整性）

## 调试技巧

### 使用 qDebug() 输出

```cpp
#include <QDebug>

// 在关键位置添加调试输出
qDebug() << "controlCanDevice:" << onoff;
qDebug() << "VCI_Receive returned:" << count << "frames";
qDebug() << "UDS service ID:" << Qt::hex << serviceId;
```

### 日志输出位置

- 运行时日志：`CetDiagnosticInstrument.exe` 同级目录下的日志文件
- Qt 调试输出：Qt Creator 的"应用程序输出"面板
- 录制数据：通过 F2 快捷键打开的录制目录

### 调试 CAN 通信

1. **确认硬件连接**：检查设备管理器中的 USBCAN 设备状态
2. **验证驱动加载**：`VCI_OpenDevice` 返回值检查
3. **监控帧计数**：主窗口状态栏的收发帧计数
4. **使用 CAN 分析仪**：独立硬件工具监控 CAN 总线流量

### 虚拟串口/虚拟 CAN 工具推荐

- **ZLGCAN 虚拟设备**：周立功提供的虚拟 CAN 驱动（用于无硬件测试）
- **CANoe**：Vector 公司的专业 CAN 仿真工具
- **CANalyzer**：Vector 公司的 CAN 分析工具
- **PCAN-View**：PEAK-System 的 CAN 监控工具

## 发布流程

### 1. 更新版本号

编辑 `CetDiagnosticInstrument/version.h`：

```cpp
#define IS_RELEASE_VERSION  ( 1 )   // 1=正式版, 0=补丁版
#define VER_MAJOR           4
#define VER_MINOR           7
#define VER_MICRO           0
#define RELEASE_DATE        "(CXYQK5152.CDSI470.GA32)"  // 更新日期编码
#define PATCH_PACKET        "8281"                      // 补丁包号(月+日+序号)
```

版本日期编码规则见 `version.h` 注释：

- 首字母表示年份：A=2020 年，依次递增，G=2026 年、H=2027 年
- 其后一位数字为月份：`1`–`9` 表示 1–9 月，`A`/`B`/`C` 分别表示 10/11/12 月
- 最后两位为「日 − 月」的差值。例如 `GA32` = 2026 年 10 月，32−10=22 日

> 修改版本号后需同步更新 `CetDiagnosticInstrument-Setup/CetDiagnosticInstrument.iss` 中的 `MyAppVersion`。

### 2. 构建 Release 版本

```shell
cd CetDiagnosticInstrument\CetDiagnosticInstrument\build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --parallel
```

### 3. 准备发布目录

发布目录（`CetDiagnosticInstrument-Release/`）必须包含：主程序 exe、`CetProductWizard.dll`、`ControlCAN.dll`、Qt 运行库，以及 `plugins/`、`kerneldlls/` 两个子目录。

```shell
# 创建发布目录并放入主程序
mkdir CetDiagnosticInstrument-Release
copy build\CetDiagnosticInstrument.exe CetDiagnosticInstrument-Release\

# 使用 windeployqt 收集 Qt 依赖（platforms/styles/iconengines/imageformats 等）
cd CetDiagnosticInstrument-Release
windeployqt --release --no-translations CetDiagnosticInstrument.exe

# 复制额外依赖
copy ..\libs\*.dll .                        # CetProductWizard.dll
copy "<周立功驱动安装目录>\ControlCAN.dll" .  # CAN 驱动（libs/ 中对应的是 ControlCAN.lib，无 .dll）
xcopy /E /I ..\plugins .\plugins\           # 插件 DLL + CetPlugins.ini
xcopy /E /I ..\kerneldlls .\kerneldlls\     # 内核 DLL + kerneldll.ini
```

### 4. 创建补丁包

```shell
# 补丁包包含主程序 exe、CetProductWizard.dll 和插件目录
mkdir CetDiagnosticInstrument-Patch
copy build\CetDiagnosticInstrument.exe CetDiagnosticInstrument-Patch\
copy CetProductWizard.dll CetDiagnosticInstrument-Patch\
xcopy /E /I plugins CetDiagnosticInstrument-Patch\plugins
```

### 5. 构建安装包（可选）

使用 Inno Setup 编译器，项目文件位于 `CetDiagnosticInstrument-Setup/`。

### 6. 打标签并归档

```shell
git tag -a v4.7.0 -m "发布正式版 V4.7.0"
git push origin v4.7.0
```

## 常见修改场景示例

### 场景一：如何增加新的波特率

**文件**：`mainwindow.ui`（波特率下拉项）和 `canthread/mycanthread.cpp`（定时器寄存器值）

1. 在 `mainwindow.ui` 的 `baudrateComboBox` 中按顺序添加一项。下拉项的**顺序即索引 `index`**，必须与第 2 步的数组顺序一致：

```xml
<item>
 <property name="text">
  <string>2500Kbps</string>
 </property>
</item>
```

2. 在 `mycanthread.cpp` 的 `g_tim0[]`、`g_tim1[]` 数组末尾按相同顺序追加定时器值。当前两数组各 10 个元素（`g_tim0[10]`、`g_tim1[10]`），新增后需把长度一并改为 11：

```cpp
static const QString g_tim0[11] = {
    "00", "00", "00", "01", "03", "04", "09", "18", "31", "BF",
    "00"  // 新增：2500Kbps
};
static const QString g_tim1[11] = {
    "14", "16", "1C", "1C", "1C", "1C", "1C", "1C", "1C", "FF",
    "11"  // 新增：2500Kbps
};
```

3. `getTimerStr()` 当前的范围检查为 `if (index < 0 || index > 10)`，而两数组各有 10 个元素（有效下标 `0..9`）。新增波特率后，请把数组长度与该校验上界一起调整为新的最大下标。

### 场景二：如何修改接收缓存大小

**文件**：`canthread/mycanthread.cpp`

在 `run()` 方法中修改 `VCI_Receive` 的帧数参数：

```cpp
// 原代码：每次最多接收 500 帧
ULONG count = VCI_Receive(m_devType, m_device, m_chanel, frames, 500, 50);

// 修改为：每次最多接收 1000 帧
ULONG count = VCI_Receive(m_devType, m_device, m_chanel, frames, 1000, 50);
```

注意：同时需要调整 `frames` 数组的大小声明。

### 场景三：如何增加新的 UDS 服务支持

**文件**：`canthread/mycanthread.cpp` 和 `canthread/mycanthread.h`

1. 在 `mycanthread.h` 的 `UDS_SERVICE_E` 枚举中添加新服务 ID：

```cpp
enum UDS_SERVICE_E {
    // ... 现有枚举 ...
    UDS_NEW_SERVICE = 0xXX,  // 新服务
};
```

2. 在 `UDS_ecmHandle()` 中添加处理分支：

```cpp
void MyCanThread::UDS_ecmHandle(uint canid, const BYTE *data, BYTE datalen) {
    // ... 现有代码 ...
    switch (data[1]) {
        // ... 现有 case ...
        case UDS_NEW_SERVICE: {
            BYTE response[] = {0x02, (BYTE)(UDS_NEW_SERVICE + 0x40), 0x00};
            sendCanData(false, m_rspcanid, response, sizeof(response));
            break;
        }
        // ...
    }
}
```

### 场景四：如何修改日志缓冲区上限

**文件**：`mainwindow.cpp`

日志上限由宏 `DATA_LOG_DOCUMENT_MAX_ROWS` 统一控制（当前 `10000000`，即 1000 万）：

```cpp
#define DATA_LOG_DOCUMENT_MAX_ROWS 10000000
```

它有两个作用位置：

1. 限制日志控件的最大块数：

```cpp
QTextDocument *textDocument = ui->dataLogTextBrowser->document();
textDocument->setMaximumBlockCount(DATA_LOG_DOCUMENT_MAX_ROWS);
```

2. 当收发帧计数之和达到该阈值时清空日志与计数：

```cpp
void MainWindow::slotShowLog(const QString &info)
{
    // ... 更新状态栏收发帧计数 ...
    if ((recvFrameCount + sendFrameCount) >= DATA_LOG_DOCUMENT_MAX_ROWS) {
        slotClearLog();
    }
    ui->dataLogTextBrowser->insertPlainText(info);
    // ...
}
```

修改时只需改宏定义（如改为 `5000000`）即可两处同时生效，无需分别修改。

### 场景五：如何增加新的插件接口

1. 创建新的接口头文件（参考 `cetlicenseinterface.h`）：

```cpp
// cetnewinterface.h
#ifndef CETNEWINTERFACE_H
#define CETNEWINTERFACE_H

#include <QtPlugin>

class CetNewInterface {
public:
    virtual ~CetNewInterface() {}
    virtual void doSomething() = 0;
};

Q_DECLARE_INTERFACE(CetNewInterface, "org.qter.plugin.CetNewInterface")

#endif // CETNEWINTERFACE_H
```

2. 在 `CetToolPluginContext` 或调用方中加载插件：

```cpp
// 通过 CetToolPluginContext 加载插件
QString errInfo;
QObject *plugin = m_toolPluginCtx->loadPlugin("CetNewPlugin", &errInfo);
if (plugin) {
    CetNewInterface *iface = qobject_cast<CetNewInterface *>(plugin);
    if (iface) {
        iface->doSomething();
    }
}
```

### 场景六：如何修改 CAN 帧格式显示

**文件**：`canthread/mycanthread.cpp`

修改 `analysisCanInfo()` 方法中的格式化逻辑：

```cpp
QString MyCanThread::analysisCanInfo(bool issend, const VCI_CAN_OBJ *info) {
    // 修改时间戳格式
    // 修改 CAN ID 显示格式（十六进制位数）
    // 修改数据字节显示格式
    // 修改帧类型标记（标准帧/扩展帧/远程帧）
    // ...
}
```

---

## 插件开发完整指南

### 插件架构概述

```
CetDiagnosticInstrument.exe
  │
  ├─ CetProductWizard.dll（内嵌 CetToolPluginContext 插件管理 + 完整性校验）
  │
  └─ CetToolPluginContext::loadPlugin() → QPluginLoader 加载各插件 DLL
       │
       ├─ CetLicensePlugin.dll → qobject_cast&lt;CetLicenseInterface*&gt;()    授权激活
       ├─ CetUpdatePlugin.dll  → qobject_cast&lt;CetUpdateInterface*&gt;()     版本更新
       ├─ CetLogManagerPlugin.dll → qobject_cast&lt;CetLogManagerInterface*&gt;() 日志管理
       └─ CetProgressPlugin.dll → qobject_cast&lt;CetProgressInterface*&gt;()  进度条（预留）
```

主程序在启动时通过 `CetToolPluginContext`（从 `CetProductWizard.dll` 导出）统一管理 4 个功能插件 DLL 的加载。该上下文在构造时先校验**自身**（`CetProductWizard.dll`）的 SHA256，失败则弹出安全警告并 `qFatal()` 退出；随后 `loadPlugin()` 在加载 `CetLicensePlugin.dll` / `CetUpdatePlugin.dll` / `CetProgressPlugin.dll` 时再分别校验各自的 SHA256 哈希（`CetLogManagerPlugin.dll` 不做校验）。每个插件 DLL 各自编译，各自实现独立的接口。

### 开发环境要求

- Qt 5.15.2 MinGW 32-bit（**必须与主程序版本完全一致**）
- 编译器：MinGW 32-bit（与主程序相同工具链）
- 构建类型：动态库（`.dll`）
- 输出文件名：应与主程序加载的名称一致（如 `CetLicensePlugin.dll`）

> Qt 插件对 Qt 版本和编译器版本敏感，版本不匹配会导致 `QPluginLoader::load()` 失败。

### 插件实现模板

以下以 `CetLicensePlugin.dll` 为例，展示如何实现单个插件接口。其他接口的实现方式相同。

#### 项目结构

```
CetLicensePlugin/
├── CetLicensePlugin.pro         # qmake 项目文件
├── cetlicenseplugin.h           # 插件主类头文件
├── cetlicenseplugin.cpp         # 插件主类实现
└── cetlicenseinterface.h        # 复制自主程序
```

#### .pro 文件

```qmake
QT += core gui widgets network

TEMPLATE = lib
CONFIG += plugin

TARGET = CetLicensePlugin

HEADERS += \
    cetlicenseplugin.h \
    cetlicenseinterface.h

SOURCES += cetlicenseplugin.cpp
```

#### 插件主类

```cpp
// cetlicenseplugin.h
#ifndef CETLICENSEPLUGIN_H
#define CETLICENSEPLUGIN_H

#include <QObject>
#include "cetlicenseinterface.h"

class CetLicensePlugin : public QObject,
                         public CetLicenseInterface
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "org.qter.plugin.CetLicenseInterface")
    Q_INTERFACES(CetLicenseInterface)

public:
    explicit CetLicensePlugin(QObject *parent = nullptr);

    // CetLicenseInterface
    void initialize(const QString &productId) override;
    int activate() override;
    int activateWindow() override;
    QString resultString() override;
    QString solidKey() override;

private:
    QString m_productId;
    QString m_solidKey;
    int m_activateResult = ACTIVATE_CANCEL;
};

#endif // CETLICENSEPLUGIN_H
```

其他三个插件接口（`CetUpdateInterface`、`CetLogManagerInterface`、`CetProgressInterface`）各自编译为独立 DLL，实现方式同上。主程序通过 `QPluginLoader` 分别加载每个 DLL 并按接口类型 `qobject_cast` 转换。

### 插件部署

编译完成后，将生成的插件 DLL 和 `CetPlugins.ini` 放置在以下位置之一：

1. **系统插件目录**（优先）：`D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins/`
2. **本地 plugins 子目录**：将 `.dll` 文件和 `CetPlugins.ini` 放在 `./plugins/` 子目录下

> 两者是**二选一**：`loadPlugin()` 先判断系统插件目录是否存在，存在则只搜索该目录，不存在时才回退到 `./plugins`，不会合并搜索。

> `CetProductWizard.dll` 必须放在主程序同目录（而非 plugins 子目录），因为 `CetToolPluginContext` 在构造时需要校验此 DLL 的完整性。

### 插件调试

#### 确认插件加载成功

在插件构造函数中加入日志输出：

```cpp
CetLicensePlugin::CetLicensePlugin(QObject *parent) : QObject(parent)
{
    qDebug() << "CetLicensePlugin loaded successfully";
}
```

#### 常见加载失败原因

| 原因 | 现象 | 解决 |
|------|------|------|
| Qt 版本不匹配 | `QPluginLoader::errorString()` 报版本错误 | 使用相同 Qt 5.15.2 MinGW 32-bit 编译 |
| 接口 IID 不匹配 | `qobject_cast` 返回 nullptr | 检查 `Q_INTERFACES` 声明和接口头文件 |
| 依赖 DLL 缺失 | 加载时崩溃或报错 | 确保插件依赖的 DLL 都在同一目录 |
| 32/64 位不匹配 | 加载失败 | 主程序是 32-bit，插件也必须编译为 32-bit |

#### 接口 IID 核对

| 接口 | IID |
|------|-----|
| CetLicenseInterface | `org.qter.plugin.CetLicenseInterface` |
| CetUpdateInterface | `org.qter.plugin.CetUpdateInterface` |
| CetLogManagerInterface | `org.qter.plugin.CetLogManagerInterface` |
| CetProgressInterface | `org.qter.plugin.CetProgressInterface` |
