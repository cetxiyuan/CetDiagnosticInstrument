# CetDiagnosticInstrument 架构设计

## 整体架构概览

CetDiagnosticInstrument 是一款基于 Qt 5.15.2 的 Windows 桌面 CAN 总线诊断工具，用于汽车电子 ECU/DCU 模块的 OTA 固件升级和诊断，支持 UDS（ISO 14229）、CCP 和 XCP 三种诊断协议。

### 架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        MainWindow (QMainWindow)                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────────┐ │
│  │ 设备管理  │ │ 日志显示  │ │ 协议选择  │ │  插件管理           │ │
│  │(连接/断开)│ │(QTextBrwsr)│ │(UDS/CCP/ │ │  License/Update/   │ │
│  │          │ │          │ │  XCP)    │ │  Log/Progress      │ │
│  └──────────┘ └──────────┘ └──────────┘ └────────────────────┘ │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐                     │
│  │  FilterDialog    │  │  AutoDiagnose    │                     │
│  │  (CAN ID 过滤)   │  │  (诊断参数配置)   │                     │
│  └──────────────────┘  └──────────────────┘                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │ 信号/槽 (跨线程 QueuedConnection)
┌──────────────────────────▼──────────────────────────────────────┐
│                    MyCanThread (QThread)                          │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    run() 主循环                            │   │
│  │  VCI_GetReceiveNum → VCI_Receive → 过滤 → 格式化 → 协议分发 │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ UDS_ecmHandle│ │ CCP_ecmHandle│ │ XCP_ecmHandle│            │
│  │ (UDS ECU模拟)│ │ (CCP ECU模拟)│ │ (XCP ECU模拟)│            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              sendCanData → VCI_Transmit                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ C API 调用
┌──────────────────────────▼──────────────────────────────────────┐
│              ControlCAN.dll (周立功 USBCAN 驱动)                  │
│  界面可选 5 种 USB 型号: USBCAN1/2/2A/E-U/2E-U 等                │
└──────────────────────────┬──────────────────────────────────────┘
                           │ USB
┌──────────────────────────▼──────────────────────────────────────┐
│                    CAN 总线硬件设备                                │
└──────────────────────────────────────────────────────────────────┘
```

## 模块划分与职责

### 1. mainwindow 模块（主窗口与插件管理）

| 文件 | 职责 |
|------|------|
| `mainwindow.h/cpp` | 主窗口，负责 UI 布局、设备连接管理、日志显示、协议切换 |
| `cettoolplugincontext.h` | 插件管理上下文，统一管理所有功能插件的加载、生命周期和完整性校验 |
| `productwizard.h` | 产品功能向导（DLL 导出），提供 Basic/Custom/FullFunction 三种模式 |
| `cetlicenseinterface.h` | 许可证激活插件接口 |
| `cetupdateinterface.h` | 自动更新检查插件接口 |
| `cetlogmanagerinterface.h` | 日志管理插件接口 |
| `cetprogressinterface.h` | 进度显示插件接口（空标记接口） |

### 2. canthread 模块（CAN 通信核心）

| 文件 | 职责 |
|------|------|
| `mycanthread.h/cpp` | CAN 收发线程，封装 ZLG CAN 驱动 API，实现 UDS/CCP/XCP 协议模拟 |

### 3. diagnose 模块（诊断配置）

| 文件 | 职责 |
|------|------|
| `autodiagnose.h/cpp` | 自动诊断对话框，配置各协议的 CAN ID、启动数据、流控、CCP 资源 |

### 4. filter 模块（CAN ID 过滤）

| 文件 | 职责 |
|------|------|
| `filterdialog.h/cpp` | CAN ID 过滤器对话框，支持添加/删除/导入/导出过滤规则 |

### 5. includes 模块（外部 API 头文件）

| 文件 | 职责 |
|------|------|
| `ControlCAN.h` | 周立功 USBCAN 设备驱动 C API 声明（设备类型、结构体、函数指针） |

### 6. libs 模块（链接库 / 插件 DLL）

> ⚠️ `libs/` 实际只含 2 个文件：`ControlCAN.lib`（导入库）与 `CetProductWizard.dll`（插件 DLL，非导入库）。

| 文件 | 职责 |
|------|------|
| `ControlCAN.lib` | 周立功 CAN 驱动导入库 |
| `CetProductWizard.dll` | 产品向导插件 DLL（须与 exe 同目录，启动时经 SHA256 自校验） |

## 核心类/组件

### MainWindow（QMainWindow）

主窗口，应用程序的入口界面和控制器。

**职责**：管理设备连接、日志显示、协议切换、UI 交互

**重要成员**：
- `CetToolPluginContext *const m_toolPluginCtx` — 插件管理上下文，统一管理许可证、更新、日志、进度四个插件

**重要槽函数**：
- `slotControlDevice()` — 打开/关闭 CAN 设备，启动/停止接收线程
- `slotShowLog(const QString &info)` — 更新状态栏收发帧计数并追加日志到 QTextBrowser；当收发帧计数之和达到 1000 万（`DATA_LOG_DOCUMENT_MAX_ROWS`）时自动清空日志与计数
- `slotSaveLog()` — 保存当前日志到文件
- `slotClearLog()` — 清空日志和帧计数
- `slotRadioButton()` — 切换自动应答/点触发模式
- `slotControlAutoDiagnose()` — 启动自动诊断流程
- `slotBaudrateIndex(int index)` — 波特率切换时更新定时器寄存器显示
- `slotFilterDialog()` — 打开过滤器对话框，应用过滤参数
- `slotProtocolSelect(int index)` — 选择协议（None/UDS/CCP/XCP），启用/禁用诊断按钮
- `slotErrorInfo(int error, const QString &extend)` — 弹出错误信息对话框

**事件重写**：
- `keyPressEvent(QKeyEvent*)` — F2 打开录制目录
- `closeEvent(QCloseEvent*)` — 关闭前确认对话框

### CetToolPluginContext（QWidget）

插件管理上下文，统一管理所有功能插件的加载和生命周期。

**职责**：插件 DLL 加载、完整性校验（SHA256 哈希）、插件接口生命周期管理

**重要方法**：
- `CetToolPluginContext(const QString &selfHash, QWidget *parent)` — 构造函数，接收 CetProductWizard.dll 的 SHA256 哈希进行自完整性校验
- `void initFeatures(QMenu *logManagerMenu, QMenu *licenseMenu, const QString &productName, const QString &versionTitle, const QString &appName, const QString &appVersion, std::function<void(bool)> onActivated)` — 初始化所有功能插件（许可证激活、更新检查、日志管理、进度条）
- `QObject *loadPlugin(const QString &dllName, QString *errInfo)` — 带完整性校验的插件 DLL 加载

**接口访问器**：
- `logManager()` → `CetLogManagerInterface*`
- `license()` → `CetLicenseInterface*`
- `updater()` → `CetUpdateInterface*`
- `progress()` → `CetProgressInterface*`

**校验机制**：构造函数内对 `CetProductWizard.dll` 做 SHA256 哈希校验（期望值 `HASH_CetProductWizard_DLL` 由主程序 exe 编译内置），防止 DLL 被替换或篡改。**校验失败会弹出"安全警告"并调用 `qFatal()` 直接终止程序**，不是降级运行。**空哈希（`selfHash` 为空）同样判为校验失败 → 弹警告并 `qFatal` 终止**（`cettoolplugincontext.cpp` 中 `expectedHash.isEmpty()` 直接 `return false`），并非跳过校验。

`loadPlugin()` 在加载 `CetLicensePlugin.dll` / `CetUpdatePlugin.dll` / `CetProgressPlugin.dll` 时也会各自校验 SHA256 哈希，校验失败时该接口返回 `nullptr` 并通过 `errInfo` 输出错误；`CetLogManagerPlugin.dll` 不做哈希校验。

### MyCanThread（QThread）

CAN 通信核心线程，封装 ZLG 设备驱动并实现协议模拟。

**职责**：CAN 设备操作、数据收发、协议解析与模拟、OTA 数据包管理

**重要方法**：
- `bool controlCanDevice(bool onoff)` — 通过 `VCI_OpenDevice`/`VCI_CloseDevice` 打开/关闭 CAN 设备
- `bool startupCanDevice()` — 初始化 CAN 参数（`VCI_InitCAN` + `VCI_StartCAN`）
- `void setDeviceParam(uint accCode, uint accMask, int timingid, int sendType, int remoteFlag, int externFlag)` — 设置 CAN 验收码/屏蔽码/定时器
- `void setDeviceCanid(uint reqcanid, uint rspcanid)` — 设置请求/响应 CAN ID
- `void setProtocol(int protocol)` — 设置协议（DIPRO_UDS/CCP/XCP）
- `void setAutoResponse(int response)` — 启用/禁用 ECU 自动应答模拟
- `void setFilterParam(int currentMode, const uint32_t *fromLowHex, const uint32_t *toHighHex, int len)` — 设置 CAN ID 过滤参数
- `void startupAutoDiagI(uint32_t startCANID, const BYTE *data, uint8_t datalen)` — 打开 OTA 数据包文件并发送初始诊断帧
- `void transferOtaData(const BYTE *data, BYTE datalen)` — 写入 OTA 传输数据到文件
- `void getFrameCount(uint &recvCount, uint &sendCount)` — 获取收发帧计数
- `void getTimerStr(int index, QString &tim0, QString &tim1)` — 获取波特率对应的定时器寄存器值

**重要槽函数**：
- `slotStreamControl(int)` — 启用/禁用流控帧应答
- `slotGenaratePacket(int)` — 启用/禁用 OTA 数据包文件生成
- `slotWithCutline(int)` — 启用/禁用日志分隔线
- `slotStreamInterval(const QString &value)` — 设置帧间隔（毫秒）
- `slotCcpResource(int resUse, int resSave)` — 设置 CCP 资源可用/保护字节

**信号**：
- `showInfoSignal(const QString &info)` — 携带格式化后的显示字符串。**发送**方向每帧发射一次；**接收**方向把一次 `VCI_Receive` 取回的一批帧（≤500）合并为**一条**信号发射一次（且仅当 `m_throwrecvsignal` 开启）
- `errorInfoSignal(int error, const QString &extend)` — 设备错误时发射，携带错误码和扩展信息

**关键私有方法**：
- `QString analysisCanInfo(bool issend, const VCI_CAN_OBJ *info)` — 将 CAN 帧格式化为显示字符串
- `void UDS_ecmHandle(uint canid, const BYTE *data, BYTE datalen)` — UDS 协议 ECU 模拟
- `void CCP_ecmHandle(uint canid, const BYTE *data, BYTE datalen)` — CCP 协议 ECU 模拟
- `void XCP_ecmHandle(uint canid, const BYTE *data, BYTE datalen)` — XCP 协议 ECU 模拟
- `void sendCanData(bool iswithcutline, uint canid, const BYTE *data, BYTE datalen)` — 通过 `VCI_Transmit` 发送 CAN 帧

**线程主循环 `run()`**：

```cpp
void run() {
    while (true) {
        usleep(20);  // 20 微秒轮询间隔
        VCI_GetReceiveNum();  // 查询可读帧数
        VCI_Receive();         // 读取最多 500 帧
        // 应用 ID 过滤（m_currentMode: 0=禁用, 1=阻止, 2=仅允许）
        // 逐帧格式化并发射 showInfoSignal
        // 分发到协议处理器（switch m_protocol）
    }
}
```

### AutoDiagnose（QDialog）

诊断协议参数配置对话框。

**职责**：配置各协议（UDS/CCP/XCP）的 CAN ID、启动数据、流控参数、CCP 资源

**重要方法**：
- `bool getStartCanid(int protocol, uint32_t *startcanid, uint8_t *data, uint8_t *datalen)` — 获取指定协议的启动 CAN ID 和数据
- `bool getCommCanid(int protocol, uint32_t *reqcanid, uint32_t *rspcanid)` — 获取指定协议的请求/响应 CAN ID

**信号**：
- `signalCcpResource(int resUse, int resSave)` — CCP 资源配置变更时发射

### FilterDialog（QDialog）

CAN ID 过滤器对话框。

**职责**：管理 CAN ID 过滤规则，支持黑名单/白名单模式

**重要方法**：
- `int getFilterMode()` — 返回过滤模式：0=禁用，1=阻止列表，2=仅允许列表
- `int getFilterParam(uint32_t *fromLowHex, uint32_t *toHighHex)` — 获取过滤范围数组和数量

**重要槽函数**：
- `slotAdditionButton()` — 添加过滤范围行（最多 100 行）
- `slotClearButton()` — 清空所有规则
- `slotExportButton()` — 导出过滤规则到 `.filter` 文件（CSV 格式）
- `slotImportButton()` — 从 `.filter` 文件导入规则
- `slotOkButton()` — 提交变更并接受对话框
- `slotCancelButton()` — 回退到上次提交状态并取消

### 插件接口

| 接口类 | 关键方法 | 用途 |
|--------|----------|------|
| `CetLicenseInterface` | `initialize()`, `activate()`, `activateWindow()`, `resultString()`, `solidKey()` | 许可证激活管理 |
| `CetUpdateInterface` | `checkUpdate()`, `inUpdating()` | 版本更新检查 |
| `CetLogManagerInterface` | `show()` | 日志管理窗口 |
| `CetProgressInterface` | （空标记接口） | 进度显示 |

## 关键数据流

### 场景一：设备连接与 CAN 数据接收

```
用户点击"连接"按钮
  │
  ▼
MainWindow::slotControlDevice()
  │
  ├─► canThread->setDeviceInfo(设备类型, 设备索引, 通道索引)
  ├─► canThread->controlCanDevice(true)
  │     ├─► VCI_OpenDevice(devType, deviceInd, chanInd)
  │     └─► 成功返回 true
  ├─► canThread->setDeviceParam(验收码, 屏蔽码, 波特率索引, 发送类型, 远程帧, 扩展帧)
  ├─► canThread->startupCanDevice()
  │     ├─► VCI_InitCAN(devType, devInd, chanInd, &initConfig)
  │     └─► VCI_StartCAN(devType, devInd, chanInd)
  ├─► canThread->setThrowRecvSignal(true)
  └─► canThread->start(QThread::HighestPriority)
        │
        ▼
  MyCanThread::run()  [后台线程循环]
        │
        ├─► usleep(20)
        ├─► VCI_GetReceiveNum(devType, devInd, chanInd) → 可读帧数量
        ├─► VCI_Receive(devType, devInd, chanInd, frames, 500, 50)  // 等待 50ms
        ├─► 应用 ID 过滤规则
        ├─► 逐帧 analysisCanInfo(false, &frame)
        ├─► emit showInfoSignal(formattedString)
        │     │
        │     ▼  [跨线程 QueuedConnection]
        │  MainWindow::slotShowLog(info)
        │     ├─► 更新接收帧计数标签
        │     └─► 追加到 QTextBrowser（上限 1000 万行自动清空）
        │
        └─► 协议分发
              ├─► if (protocol == UDS)  UDS_ecmHandle(canid, data, len)
              ├─► if (protocol == CCP)  CCP_ecmHandle(canid, data, len)
              └─► if (protocol == XCP)  XCP_ecmHandle(canid, data, len)
```

### 场景二：UDS 诊断请求与 ECU 模拟应答

```
用户发送 UDS 诊断请求（如 0x10 诊断会话控制）
  │
  ▼
sendCanData(false, reqCanId, [0x02, 0x10, 0x03], 3)
  │
  ├─► 构造 VCI_CAN_OBJ {ID=reqCanId, Data=[0x02, 0x10, 0x03], DataLen=3, ...}
  ├─► VCI_Transmit(devType, devInd, chanInd, &frame, 1)
  ├─► emit showInfoSignal("发送: ...")  → MainWindow::slotShowLog()
  │
  ▼
（如果自动应答模式开启，ECU 模拟器收到后）
  │
  ▼
UDS_ecmHandle(reqCanId, [0x02, 0x10, 0x03], 3)
  │
  ├─► 解析服务 ID = 0x10 (UDS_SESSION_CTR)
  ├─► 构造正响应: [0x06, 0x50, 0x03, 0x00, 0x32, 0x01, 0xEA, 0xFF]
  │     (0x50 = 0x10 + 0x40 正响应, 后续为会话参数: P2=50ms, P2*=490ms)
  ├─► sendCanData(false, rspCanId, responseData, responseLen)
  │     ├─► VCI_Transmit(...)
  │     └─► emit showInfoSignal("接收: ...")  → MainWindow::slotShowLog()
  │
  └─► 对于多帧传输:
        ├─► 首帧 (data[0] & 0x10): 发送流控帧 0x30
        ├─► 连续帧 (data[0] & 0x20): 验证序列号，累积数据
        └─► 全部接收完成后发送最终响应
```

### 场景三：OTA 数据升级流程

```
诊断工具                            ECU
   │                                │
   │──── 诊断会话控制 (0x10 03) ────►│
   │◄─── 正响应 (0x50 03) ──────────│
   │                                │
   │──── 安全访问-请求种子 (0x27 01)─►│
   │◄─── 种子值 (0x67 01) ──────────│
   │                                │
   │──── 安全访问-发送密钥 (0x27 02)─►│
   │◄─── 解锁确认 (0x67 02) ────────│
   │                                │
   │──── 请求下载 (0x34) ───────────►│
   │◄─── 正响应 (0x74) ─────────────│
   │                                │
   │──── 传输数据 (0x36) ───────────►│  ← 分多帧传输
   │◄─── 流控帧 (0x30) ◄────────────│  (自动应答)
   │──── 连续帧 (0x21) ────────────►│
   │──── 连续帧 (0x22) ────────────►│
   │       ...                      │
   │◄─── 正响应 (0x76) ─────────────│
   │                                │
   │──── 请求退出传输 (0x37) ───────►│
   │◄─── 正响应 (0x77) ─────────────│
   │                                │
   │──── ECU 复位 (0x11 01) ───────►│
   │◄─── 正响应 (0x51 01) ──────────│
```

## 依赖关系

### 外部库依赖

| 依赖 | 版本 | 用途 | 链接方式 |
|------|------|------|----------|
| Qt | 5.15.2 | GUI 框架（Widgets, Network） | 动态链接 |
| ControlCAN | — | 周立功 USBCAN 设备驱动 | 动态链接（lib + dll） |
| CetProductWizard | — | 产品功能向导 | 动态链接（lib + dll） |
| OpenSSL | 1.1.x | 许可证/更新加密通信 | 运行时 DLL |

### Qt 模块依赖

```
Qt5::Widgets   ← 主窗口、对话框、UI 控件
Qt5::Network   ← 更新检查 HTTP 请求
Qt5::Core      ← 信号/槽、线程、文件 I/O（隐式依赖）
```

### 内部模块依赖关系

```
mainwindow
  ├──► canthread (MyCanThread 实例)
  ├──► diagnose  (AutoDiagnose 对话框)
  ├──► filter    (FilterDialog 对话框)
  └──► includes  (ControlCAN.h 设备类型定义)

canthread
  └──► includes  (ControlCAN.h VCI API 声明)

diagnose
  └──► canthread (直接连接 MyCanThread 的槽)

filter
  └──► (独立模块，仅通过 MainWindow 传递过滤参数)
```

### 运行时插件依赖

```
CetDiagnosticInstrument.exe
  ├── CetProductWizard.dll（内含 CetToolPluginContext 插件管理实现）
  └── <插件目录>/
        ├── CetPlugins.ini         （服务器地址等配置）
        ├── CetLogManagerPlugin.dll
        ├── CetLicensePlugin.dll
        ├── CetUpdatePlugin.dll
        ├── CetProgressPlugin.dll
        └── CetCANPlugin.dll       （随包发布，本程序不加载）
```

插件加载流程：`MainWindow` → `CetToolPluginContext`（从 `CetProductWizard.dll` 导出）→ 加载各功能插件 DLL（许可/更新/进度按 SHA256 校验）。

**插件目录查找规则**（`CetToolPluginContext::loadPlugin()`）：优先使用固定路径 `D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins`；仅当该目录**不存在**时才回退到相对当前工作目录的 `./plugins`（通常即 exe 所在目录）。两者是二选一，不是合并搜索。

## 设计决策与取舍

### 决策 1：使用独立线程轮询 CAN 接收，而非事件驱动

**选择**：使用 `QThread::run()` 中的 `usleep(20)` 忙轮询 `VCI_GetReceiveNum` / `VCI_Receive`。

**理由**：周立功 ControlCAN 驱动是同步 C API，不支持异步回调或 Windows 事件对象。在 Qt 事件循环中轮询会导致 UI 冻结。使用独立线程（`QThread::HighestPriority`）配合 20 微秒轮询间隔，在高负载 CAN 总线（如 500 Kbps 满载）下不会丢帧。

**代价**：CPU 持续占用（即使无数据也会轮询），但 20us 间隔在实践中对现代 CPU 影响极小。

### 决策 2：ECU 模拟器（协议处理器）内置于 CAN 线程，而非独立模块

**选择**：UDS/CCP/XCP 协议处理逻辑（`UDS_ecmHandle`、`CCP_ecmHandle`、`XCP_ecmHandle`）直接实现在 `MyCanThread` 中，而非抽象为独立的协议栈。

**理由**：
- 协议处理器需要直接访问 CAN 发送能力（`sendCanData`），分离会增加跨模块调用开销
- 当前协议模拟只覆盖常用服务 ID，并非完整的 UDS/CCP/XCP 协议栈，抽象为独立模块会增加不必要的复杂度
- 使用私有方法即可满足当前需求，不需要虚函数多态

**代价**：`mycanthread.cpp` 文件较大，如果未来需要支持新的协议或扩展协议功能，该类会持续膨胀。建议在代码量超过 2000 行时考虑重构为策略模式。

### 决策 3：CetToolPluginContext 统一插件管理

**选择**：通过 `CetToolPluginContext`（从 `CetProductWizard.dll` 导出）统一管理所有功能插件，而非 MainWindow 直接加载每个 DLL。

**理由**：
- `CetToolPluginContext` 在构造时对 `CetProductWizard.dll` 做 SHA256 完整性校验，防止 DLL 被替换或篡改
- 四个插件接口的生命周期集中管理，减少 MainWindow 的职责
- 多个项目（如 CetSimulator、CetCanBus）可复用同一套插件管理逻辑
- 单个功能插件加载失败（缺失、位数不符、依赖库缺失）时对应接口安全返回 `nullptr`，不会因某个插件异常导致整个程序崩溃

**代价**：增加了 `CetProductWizard.dll` 的依赖。若该 DLL 自身完整性校验失败，程序会直接 `qFatal()` 退出；若仅是个别插件加载失败，则仅对应功能不可用。

### 决策 4：32 位 MinGW 工具链

**选择**：使用 Qt 5.15.2 MinGW 32-bit 编译，而非 64 位或 MSVC。

**理由**：周立功 ControlCAN.dll 提供的 32 位 DLL 在 MinGW 下兼容性最好。32 位可执行文件在大多数 Windows 环境下运行无需额外运行时。

**代价**：32 位进程内存限制 2GB（实际可用约 1.8GB），日志缓冲区上限设为 1000 万行以控制内存使用。

## 扩展点

### 1. 新增 CAN 设备类型

修改位置：`mainwindow.cpp` 构造函数中的 `m_mapDevtype` 初始化，以及 `ControlCAN.h` 中的设备类型常量。

### 2. 新增诊断协议

需要修改的位置：
- `canthread/mycanthread.h` 中的 `DI_PROTOCOL_E` 枚举
- `canthread/mycanthread.cpp` 的 `run()` 中添加分发分支
- 新增 `xxx_ecmHandle()` 私有方法
- `mainwindow.ui` 的 `protocolSelectComboBox` 增加协议项，`mainwindow.cpp` 中连接信号与分发分支
- `diagnose/autodiagnose.ui` 中添加协议配置页

### 3. 新增插件接口

创建新的接口头文件（参考 `cetlicenseinterface.h`），使用 `Q_DECLARE_INTERFACE` 宏，在 `CetToolPluginContext::initFeatures()` 中加载。

### 4. 新增波特率

在 `mainwindow.ui` 的 `baudrateComboBox` 中增加波特率项，并修改 `mycanthread.cpp` 中的 `getTimerStr()` 方法和 `startupCanDevice()` 中的定时器配置。

### 5. 日志输出格式定制

修改 `mycanthread.cpp` 中的 `analysisCanInfo()` 方法，该方法控制每条 CAN 帧的显示格式。

---

## 版本与发布体系

### 版本号定义（version.h）

```cpp
#define IS_RELEASE_VERSION  ( 1 )                        /* 1=正式版, 0=补丁版 */
#define VER_MAJOR           4
#define VER_MINOR           7
#define VER_MICRO           0
#define RELEASE_DATE        "(CXYQK5152.CDSI470.GA32)"    /* 2026-10-22 */
#define PATCH_PACKET        "8281"
#define PRODUCT_NAME        "CetDiagnosticInstrument470"   /* APP_NAME + 主次版本 + 0 */
```

版本编码格式：`(CXYQK5152.CDSI470.GA32)`
- `CXYQK5152`：CetXiyuan Qt Kernel 5.15.2
- `CDSI470`：产品代号（CDSI = CetDiagnosticInstrument）+ 主次版本 + 0
- `GA32`：日期编码 —— 首字母表示年份（A=2020年，依次递增，G=2026年、H=2027年…），其后一位为月份（1–9 表示 1–9 月，A/B/C 分别表示 10/11/12 月），最后两位为「日 − 月」的差值。`GA32` 即 2026 年 10 月、32−10=22 日

> `IS_RELEASE_VERSION > 0`（正式版）时 `TIP_VERSION = RELEASE_DATE`、`APP_VERSION = "4.7.0"`（无补丁后缀）；为 0（补丁版）时 `TIP_VERSION` 追加 ` Patch-<PATCH_PACKET>`、`APP_VERSION` 追加 `.<PATCH_PACKET>`。

### 发布目录结构

| 目录 | 用途 | 内容 |
|------|------|------|
| `CetDiagnosticInstrument-Release/` | 完整发布包 | 主程序 + Qt DLL + 依赖库 + 插件目录 |
| `CetDiagnosticInstrument-Patch/` | 补丁包 | 主程序 exe + `CetProductWizard.dll` + `plugins/` |
| `CetDiagnosticInstrument-Setup/` | 安装包构建 | Inno Setup 脚本 + 输出 exe |

## 模块职责边界总结

| 模块 | 职责 | 不负责 |
|------|------|--------|
| `MainWindow` | UI 控制、用户交互、插件协调 | CAN 通信、协议解析 |
| `MyCanThread` | CAN 收发、协议自动响应、OTA 数据提取 | UI 更新（通过信号通知） |
| `AutoDiagnose` | 诊断参数配置 UI | 实际发送诊断帧 |
| `FilterDialog` | 过滤规则配置 UI | 实际过滤逻辑（由 CAN 线程执行） |
| 插件接口 | 定义扩展点契约 | 具体实现（由 DLL 提供） |
| `ControlCAN` | 硬件抽象层 | 协议逻辑 |

## 架构特点总结

- **单线程 UI + 独立 CAN 线程**：主窗口运行在 Qt 主线程，CAN 收发在独立 `QThread` 中，通过信号槽跨线程通信，避免 UI 阻塞。
- **插件化扩展**：授权、更新、日志、进度条等非核心功能通过 Qt 插件机制解耦，4 个独立插件 DLL 通过 `CetToolPluginContext` 统一管理，带 SHA256 完整性校验。
- **双构建系统**：同时维护 CMakeLists.txt 和 .pro 文件，兼容 Qt Creator 和 CMake 工作流。
- **Qt 自动处理**：`AUTOUIC ON`、`AUTOMOC ON`、`AUTORCC ON`（自动处理 .ui、MOC、.qrc）。
