# CetDiagnosticInstrument API 参考

## 命名空间

本项目不使用显式命名空间，所有类定义在全局命名空间中。

## 全局枚举

### DI_PROTOCOL_E（canthread/mycanthread.h）

诊断协议类型枚举。

```cpp
enum DI_PROTOCOL_E {
    DIPRO_UNKNOWN = 0,  // 未选择协议
    DIPRO_UDS     = 1,  // ISO 14229 UDS 协议
    DIPRO_CCP     = 2,  // CAN Calibration Protocol
    DIPRO_XCP     = 3   // Universal Measurement and Calibration Protocol
};
```

### UDS_SERVICE_E（canthread/mycanthread.h）

ISO 14229 UDS 服务 ID 枚举。

| 枚举值 | 值 | 说明 |
|--------|-----|------|
| `UDS_SESSION_CTR` | 0x10 | 诊断会话控制 |
| `UDS_ECU_RESET` | 0x11 | ECU 复位 |
| `UDS_CLR_DIAGNOSTIC_INFO` | 0x14 | 清除诊断消息 |
| `UDS_READ_DTC_INFO` | 0x19 | 读取 DTC 信息 |
| `UDS_READ_DATA_BYID` | 0x22 | 按标识符读取数据 |
| `UDS_READ_MEMORY` | 0x23 | 读取内存 |
| `UDS_SECURITY_ACCESS` | 0x27 | 安全访问 |
| `UDS_COM_CTR` | 0x28 | 通信控制 |
| `UDS_READ_DATA_PERIODID` | 0x2A | 读取数据（周期标识符） |
| `UDS_DYN_DEFINE_ID` | 0x2C | 动态定义数据标识符 |
| `UDS_WRITE_DATA_BYID` | 0x2E | 按标识符写入数据 |
| `UDS_IO_CTR_BYID` | 0x2F | 输入输出控制 |
| `UDS_ROUTINE_CTR` | 0x31 | 例程控制 |
| `UDS_REQ_DOWNLOAD` | 0x34 | 请求下载 |
| `UDS_TRANSFER_DATA` | 0x36 | 传输数据 |
| `UDS_REQ_TRANSFER_EXIT` | 0x37 | 请求退出传输 |
| `UDS_WRITE_FINGER_PRINT` | 0x3B | 写指纹 |
| `UDS_WRITE_MEMORY` | 0x3D | 写入内存 |
| `UDS_TESTER_PRESENT` | 0x3E | 诊断设备在线 |
| `UDS_CTR_DTCSETTING` | 0x85 | 控制 DTC 设置 |
| `UDS_RW_INFO` | 0xBF | 读写信息 |

### CCP_CMD_E（canthread/mycanthread.h）

CCP 协议命令码枚举。

| 枚举值 | 值 | 说明 |
|--------|-----|------|
| `CCP_CONNECT` | 0x01 | 连接 |
| `CCP_SET_MTA` | 0x02 | 设置内存传输地址 |
| `CCP_DNLOAD` | 0x03 | 数据下载 |
| `CCP_UPLOAD` | 0x04 | 数据上传 |
| `CCP_TEST` | 0x05 | 测试可用性 |
| `CCP_START_STOP` | 0x06 | 开始/停止数据传输 |
| `CCP_DISCONNECT` | 0x07 | 断开连接 |
| `CCP_START_STOP_ALL` | 0x08 | 开始/停止同步数据传输 |
| `CCP_GET_ACTIVE_CAL_PAGE` | 0x09 | 获取当前活动标定页 |
| `CCP_SET_S_STATUS` | 0x0C | 设置会话状态 |
| `CCP_GET_S_STATUS` | 0x0D | 获取会话状态 |
| `CCP_BUILD_CHECKSUM` | 0x0E | 建立校验和 |
| `CCP_SHORT_UP` | 0x0F | 短上传 |
| `CCP_CLEAR_MEMORY` | 0x10 | 清除内存 |
| `CCP_SELECT_CAL_PAGE` | 0x11 | 选择标定数据页 |
| `CCP_GET_SEED` | 0x12 | 获取种子 |
| `CCP_UNLOCK` | 0x13 | 解除保护/解锁 |
| `CCP_GET_DAQ_SIZE` | 0x14 | 获取 DAQ 列表大小 |
| `CCP_SET_DAQ_PTR` | 0x15 | 设置 DAQ 列表指针 |
| `CCP_WRITE_DAQ` | 0x16 | 写 DAQ 列表入口 |
| `CCP_EXCHANGE_ID` | 0x17 | 交换站点标识 |
| `CCP_PROGRAM` | 0x18 | 编程 |
| `CCP_MOVE` | 0x19 | 移动内存块 |
| `CCP_GET_VERSION` | 0x1B | 获取 CCP 版本 |
| `CCP_DIAG_SERVICE` | 0x20 | 诊断服务 |
| `CCP_ACTION_SERVICE` | 0x21 | 动作服务 |
| `CCP_PROGRAM_6` | 0x22 | 编程（6 字节） |
| `CCP_DNLOAD_6` | 0x23 | 数据下载（6 字节） |
| `MAX_CCP_CMD` | — | 枚举哨兵，无对应命令码 |

### MyCanThread 匿名错误码枚举

```cpp
enum {
    ERROR_UNKOWN        = 0,  // 未知错误
    ERROR_SEND          = 1,  // 发送失败
    ERROR_RECV          = 2,  // 接收失败
    ERROR_OPEN_DEVICE   = 3,  // 打开设备失败
    ERROR_CANINIT_DEVICE= 4,  // CAN 初始化失败
    ERROR_STARTUP_DEVICE= 5,  // 启动设备失败
    ERROR_CLOSE_DEVICE  = 6   // 关闭设备失败
};
```

### CetLicenseInterface::ActivateResult

```cpp
enum ActivateResult {
    ACTIVATE_CANCEL = 0,  // 用户取消激活
    ACTIVATE_OK     = 1,  // 激活成功
    ACTIVATE_ER      = 2  // 激活失败
};
```

## 全局函数

### isInRange（canthread/mycanthread.cpp）

```cpp
bool isInRange(uint32_t candid, const uint32_t *fromLowHex,
               const uint32_t *toHighHex, int len)
```

检查 CAN ID 是否落入任一过滤范围。

**参数**：
- `candid` — 待检查的 CAN ID
- `fromLowHex` — 过滤范围下限数组
- `toHighHex` — 过滤范围上限数组
- `len` — 数组长度

**返回值**：`true` 如果 `candid` 在任一 `[fromLowHex[i], toHighHex[i]]` 范围内。

### timeStampToTimeStr（canthread/mycanthread.cpp）

```cpp
QString timeStampToTimeStr(UINT TimeStamp)
```

将硬件时间戳转换为 `HH:MM:SS:mmmD` 格式字符串（毫秒 3 位 + 0.1 毫秒 1 位），例如 `00:00:01:2345`。

**参数**：
- `TimeStamp` — 硬件时间戳，**单位为 0.1 毫秒（100 微秒）**，不是微秒。由源码 `hour = TimeStamp / 36000000` 推得：36000000 个单元 = 1 小时，故 1 单元 = 3600s / 36000000 = 100µs

**返回值**：格式化的时间字符串。

> 该函数是 `mycanthread.cpp` 内的 `static` 文件级函数，仅被 `analysisCanInfo()` 在"相对时间"模式下调用。

## 核心类 API

### MainWindow

**头文件**：`mainwindow/mainwindow.h`

**继承**：QMainWindow

**用途**：应用程序主窗口，管理设备连接、日志显示、协议切换。

#### 公共方法

```cpp
explicit MainWindow(QWidget *parent = 0)
```
构造函数。初始化 UI、设备类型映射、状态栏、创建 `MyCanThread`、`FilterDialog`、`AutoDiagnose` 实例，初始化 `CetToolPluginContext` 加载插件，连接所有信号/槽。

```cpp
~MainWindow()
```
析构函数。释放状态栏标签、`MyCanThread`、`FilterDialog`、`AutoDiagnose` 和 `Ui`；`m_toolPluginCtx` 是 `MainWindow` 的子控件，由 Qt 父子对象机制自动回收。

#### 公共槽

| 槽函数 | 触发时机 | 行为 |
|--------|----------|------|
| `slotStyleActions(QAction *action)` | 用户选择样式菜单项 | 切换应用程序视觉风格 |
| `slotControlDevice()` | 用户点击"连接/断开"按钮 | 打开/关闭 CAN 设备，启停接收线程 |
| `slotSaveLog()` | 用户点击"保存日志"按钮 | 遍历 QTextDocument 块，保存到文件 |
| `slotClearLog()` | 用户点击"清空日志"按钮 | 清空文本浏览器和帧计数 |
| `slotClearCountButton()` | 用户点击"清零计数"按钮 | 重置收发帧计数器 |
| `slotRadioButton()` | 用户切换应答模式单选按钮 | 切换自动应答/点触发模式 |
| `slotControlAutoDiagnose()` | 用户点击"自动诊断"按钮 | 读取 CAN ID 配置，发送启动帧 |
| `slotShowLog(const QString &info)` | `MyCanThread::showInfoSignal` 发射 | 追加日志文本，更新帧计数 |
| `slotBaudrateIndex(int index)` | 用户切换波特率下拉框 | 更新定时器寄存器显示 |
| `slotTimeComboBox(int index)` | 用户切换时间显示模式 | 切换相对时间/时钟时间 |
| `slotCaseHexComboBox(int index)` | 用户切换十六进制大小写 | 切换大写/小写十六进制显示 |
| `slotErrorInfo(int error, const QString &extend)` | `MyCanThread::errorInfoSignal` 发射 | 弹出错误信息对话框 |
| `slotFilterDialog()` | 用户点击"过滤器"按钮 | 打开过滤器对话框，应用过滤参数 |
| `slotProtocolSelect(int index)` | 用户切换协议选择 | 切换 None/UDS/CCP/XCP，启用/禁用诊断按钮 |

#### 受保护的事件重写

```cpp
void keyPressEvent(QKeyEvent *event)  // F2 键打开录制目录
void closeEvent(QCloseEvent *event)  // 关闭前确认
```

### CetToolPluginContext

**头文件**：`mainwindow/cettoolplugincontext.h`

**继承**：QWidget

**用途**：插件管理上下文，统一管理所有功能插件的加载和生命周期，内嵌 SHA256 完整性校验。

#### 公共方法

```cpp
explicit CetToolPluginContext(const QString &selfHash, QWidget *parent = nullptr)
```
构造函数。对 `CetProductWizard.dll` 做 SHA256 哈希校验，期望值由 `selfHash` 参数提供（主程序传入编译内置的 `HASH_CetProductWizard_DLL`）。**校验失败时弹出"安全警告"并调用 `qFatal()` 终止程序**。`selfHash` 为空字符串（开发/调试版）会被判为校验失败 → **同样弹警告并 `qFatal` 终止（不跳过）**。

```cpp
void initFeatures(QMenu *logManagerMenu, QMenu *licenseMenu,
                  const QString &productName, const QString &versionTitle,
                  const QString &appName, const QString &appVersion,
                  std::function<void(bool activated)> onActivated = nullptr)
```
初始化所有功能插件。
- **参数**：
  - `logManagerMenu` — 日志管理器菜单（插件挂载点）
  - `licenseMenu` — 许可证菜单（插件挂载点）
  - `productName` — 产品名称（PRODUCT_NAME 宏）
  - `versionTitle` — 版本标题（TIP_VERSION 宏）
  - `appName` — 应用名称（APP_NAME 宏）
  - `appVersion` — 应用版本（APP_VERSION 宏）
  - `onActivated` — 许可证激活完成后的回调（可选）

```cpp
QObject *loadPlugin(const QString &dllName, QString *errInfo = nullptr)
```
带完整性校验的插件 DLL 加载。搜索路径优先 `D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins`，该目录**不存在**时才回退到相对当前工作目录的 `./plugins`（通常即 exe 所在目录）。两者二选一，不合并搜索。

仅对 `CetLicensePlugin.dll`、`CetUpdatePlugin.dll`、`CetProgressPlugin.dll` 做 SHA256 校验（`CetLogManagerPlugin.dll` 不校验）；校验失败时返回 `nullptr` 并把错误写入 `errInfo`。若哈希通过但实例化失败（如依赖库缺失），`errInfo` 会附带 `QPluginLoader::errorString()` 的详细错误。

#### 接口访问器

| 访问器 | 返回类型 | 说明 |
|--------|----------|------|
| `logManager()` | `CetLogManagerInterface*` | 日志管理接口，校验失败时为 `nullptr` |
| `license()` | `CetLicenseInterface*` | 许可证接口，校验失败时为 `nullptr` |
| `updater()` | `CetUpdateInterface*` | 更新检查接口，校验失败时为 `nullptr` |
| `progress()` | `CetProgressInterface*` | 进度条接口，校验失败时为 `nullptr` |

### MyCanThread

**头文件**：`canthread/mycanthread.h`

**继承**：QThread

**用途**：CAN 通信核心线程，封装 ZLG CAN 驱动 API，实现 UDS/CCP/XCP 协议模拟。

#### 公共方法

```cpp
MyCanThread()
MyCanThread(int type, int device, int chanel)
```
构造函数。默认构造或带设备参数构造。

```cpp
bool controlCanDevice(bool onoff)
```
打开或关闭 CAN 设备。
- **参数**：`onoff` — `true` 打开，`false` 关闭
- **返回值**：操作是否成功
- **调用**：`VCI_OpenDevice` / `VCI_CloseDevice`

```cpp
bool startupCanDevice()
```
初始化 CAN 参数并启动通道。
- **返回值**：操作是否成功
- **调用**：`VCI_InitCAN` + `VCI_StartCAN`

```cpp
void setDeviceParam(uint accCode, uint accMask, int timingid,
                    int sendType, int remoteFlag, int externFlag)
```
设置 CAN 设备参数。
- **参数**：
  - `accCode` — 验收码（32 位）
  - `accMask` — 屏蔽码（32 位）
  - `timingid` — 波特率索引（0-9）
  - `sendType` — 发送类型（0=正常，1=单次，2=自发自收）
  - `remoteFlag` — 远程帧标志
  - `externFlag` — 扩展帧标志

```cpp
void setDeviceCanid(uint reqcanid, uint rspcanid)
```
设置诊断协议的请求/响应 CAN ID。

```cpp
void setProtocol(int protocol)
```
设置诊断协议。参数值为 `DIPRO_UDS`、`DIPRO_CCP`、`DIPRO_XCP`。

```cpp
void setAutoResponse(int response)
```
启用/禁用 ECU 自动应答模拟（非零值启用）。

```cpp
void setFilterParam(int currentMode, const uint32_t *fromLowHex,
                    const uint32_t *toHighHex, int len)
```
设置 CAN ID 过滤参数。
- **参数**：
  - `currentMode` — 0=禁用，1=阻止列表，2=仅允许列表
  - `fromLowHex` — 过滤下限数组
  - `toHighHex` — 过滤上限数组
  - `len` — 数组长度

```cpp
void startupAutoDiagI(uint32_t startCANID, const BYTE *data, uint8_t datalen)
```
启动自动诊断：打开 OTA 数据包输出文件，发送初始诊断帧。

```cpp
void transferOtaData(const BYTE *data, BYTE datalen)
```
将 OTA 传输数据写入文件。

```cpp
void setDeviceInfo(int type, int device, int chanel)
```
设置设备类型、设备索引和通道号。

```cpp
void setShowTimeParam(bool showrelativetime)
```
设置时间显示模式。`true` 为相对时间，`false` 为绝对时钟时间。

```cpp
void setShowHexParam(bool showhexupper)
```
设置十六进制显示大小写。`true` 为大写，`false` 为小写。

```cpp
void getFrameCount(uint &recvCount, uint &sendCount)
void setFrameCount(uint recvCount, uint sendCount)
void getTimerStr(int index, QString &tim0, QString &tim1)
void setThrowRecvSignal(bool throwrecvsignal)
```

#### 公共槽

| 槽函数 | 参数 | 说明 |
|--------|------|------|
| `slotStreamControl(int)` | 0/1 | 启用/禁用流控帧自动应答 |
| `slotGenaratePacket(int)` | 0/1 | 启用/禁用 OTA 数据包文件生成 |
| `slotWithCutline(int)` | 0/1 | 启用/禁用日志分隔线 |
| `slotStreamInterval(const QString &value)` | 毫秒数值 | 设置帧间隔延时 |
| `slotCcpResource(int resUse, int resSave)` | 资源字节 | 设置 CCP 资源可用/保护字节 |

#### 信号

| 信号 | 签名 | 触发时机 |
|------|------|----------|
| `showInfoSignal` | `void showInfoSignal(const QString &info)` | 发送方向每帧发射一次；接收方向把一批（一次 `VCI_Receive`，≤500 帧）合并为**一条**发射一次（仅当 `m_throwrecvsignal` 开启） |
| `errorInfoSignal` | `void errorInfoSignal(int error, const QString &extend)` | 设备操作失败时发射 |

#### 受保护的方法

```cpp
void run()
```
线程主循环。持续轮询 `VCI_GetReceiveNum` / `VCI_Receive`，应用过滤，格式化，发射 `showInfoSignal`，分发到协议处理器。

### AutoDiagnose

**头文件**：`diagnose/autodiagnose.h`

**继承**：QDialog

**用途**：诊断协议参数配置对话框，支持 UDS/CCP/XCP 三种协议的 CAN ID、启动数据、流控参数配置。

#### 公共方法

```cpp
explicit AutoDiagnose(QThread *thread, QWidget *parent = 0)
```
构造函数。接收 `MyCanThread` 指针，连接流控和 CCP 资源信号。

```cpp
bool getStartCanid(int protocol, uint32_t *startcanid,
                   uint8_t *data, uint8_t *datalen)
```
获取指定协议的启动 CAN ID 和数据。
- **参数**：
  - `protocol` — `DIPRO_UDS`、`DIPRO_CCP` 或 `DIPRO_XCP`
  - `startcanid` — [输出] 启动 CAN ID
  - `data` — [输出] 数据字节数组
  - `datalen` — [输出] 数据长度
- **返回值**：是否成功获取

```cpp
bool getCommCanid(int protocol, uint32_t *reqcanid, uint32_t *rspcanid)
```
获取指定协议的请求/响应 CAN ID。
- **参数**：
  - `protocol` — 协议类型
  - `reqcanid` — [输出] 请求 CAN ID
  - `rspcanid` — [输出] 响应 CAN ID
- **返回值**：是否成功获取

#### 信号

| 信号 | 签名 | 触发时机 |
|------|------|----------|
| `signalCcpResource` | `void signalCcpResource(int resUse, int resSave)` | 用户修改 CCP 资源配置时 |

#### 公共槽

```cpp
void slotCcpResourceHande()
```
计算 CCP 资源可用/保护字节掩码并发射 `signalCcpResource`。

### FilterDialog

**头文件**：`filter/filterdialog.h`

**继承**：QDialog

**用途**：CAN ID 过滤器，支持黑名单（阻止）和白名单（仅允许）两种模式，最多 100 条过滤规则。

#### 公共方法

```cpp
explicit FilterDialog(QWidget *parent = 0)
```
构造函数。

```cpp
int getFilterMode()
```
获取过滤模式。
- **返回值**：0=禁用，1=阻止列表，2=仅允许列表

```cpp
int getFilterParam(uint32_t *fromLowHex, uint32_t *toHighHex)
```
获取过滤范围数组。
- **参数**：
  - `fromLowHex` — [输出] 过滤下限数组
  - `toHighHex` — [输出] 过滤上限数组
- **返回值**：过滤规则数量

#### 公共槽

| 槽函数 | 触发时机 | 行为 |
|--------|----------|------|
| `slotModeComboBox(int index)` | 用户切换过滤模式 | 启用/禁用过滤输入区域 |
| `slotAdditionButton()` | 用户点击"添加"按钮 | 添加过滤范围行（最多 100 行） |
| `slotClearButton()` | 用户点击"清空"按钮 | 删除所有规则 |
| `slotExportButton()` | 用户点击"导出"按钮 | 保存为 `.filter` 文件（CSV 格式） |
| `slotImportButton()` | 用户点击"导入"按钮 | 从 `.filter` 文件加载规则 |
| `slotOkButton()` | 用户点击"确定"按钮 | 提交变更并接受对话框 |
| `slotCancelButton()` | 用户点击"取消"按钮 | 回退并拒绝对话框 |
| `slotDelTableWidget(int row, int column)` | 用户点击 [Del] 单元格 | 删除指定行 |

### 插件接口

#### CetLicenseInterface

**头文件**：`mainwindow/cetlicenseinterface.h`

```cpp
class CetLicenseInterface {
public:
    virtual ~CetLicenseInterface() {}
    virtual void initialize(const QString &productId) = 0;
    virtual int activate() = 0;
    virtual int activateWindow() = 0;
    virtual QString resultString() = 0;
    virtual QString solidKey() = 0;
};

Q_DECLARE_INTERFACE(CetLicenseInterface, "org.qter.plugin.CetLicenseInterface")
```

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `initialize(const QString &productId)` | `void` | 初始化许可证系统，传入产品名称 |
| `activate()` | `int` | 静默激活，返回 `ActivateResult` 枚举值 |
| `activateWindow()` | `int` | 弹窗激活，返回 `ActivateResult` 枚举值 |
| `resultString()` | `QString` | 获取激活结果描述字符串 |
| `solidKey()` | `QString` | 获取硬件绑定密钥（产品固钥） |

#### CetUpdateInterface

**头文件**：`mainwindow/cetupdateinterface.h`

```cpp
typedef void (*callback_t)(void);

class CetUpdateInterface {
public:
    virtual ~CetUpdateInterface() {}
    virtual void checkUpdate(const QString &appName,
                             const QString &appVersion,
                             callback_t callback = nullptr) = 0;
    virtual bool inUpdating(QString &newVersion) = 0;
};

Q_DECLARE_INTERFACE(CetUpdateInterface, "org.qter.plugin.CetUpdateInterface")
```

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `checkUpdate` | `appName`, `appVersion`, `callback` | `void` | 异步检查服务器是否有新版本，完成后调用 callback |
| `inUpdating` | `newVersion`（输出参数） | `bool` | 查询是否正在更新，若为 true 则 newVersion 为新版本号 |

#### CetLogManagerInterface

**头文件**：`mainwindow/cetlogmanagerinterface.h`

```cpp
class CetLogManagerInterface {
public:
    virtual ~CetLogManagerInterface() {}
    virtual void show() = 0;
};

Q_DECLARE_INTERFACE(CetLogManagerInterface, "org.qter.plugin.CetLogManagerInterface")
```

#### CetProgressInterface

**头文件**：`mainwindow/cetprogressinterface.h`

```cpp
class CetProgressInterface {
public:
    virtual ~CetProgressInterface() {}
};

Q_DECLARE_INTERFACE(CetProgressInterface, "org.qter.plugin.CetProgressInterface")
```

空标记接口，仅用于类型识别。

### ProductWizard

**头文件**：`mainwindow/productwizard.h`

**继承**：QDialog

**用途**：产品功能向导，提供 Basic/Custom/FullFunction 三种功能模式选择。此类编译为 `CetProductWizard.dll`，内嵌 `CetToolPluginContext` 的完整性校验。

#### 公共方法

```cpp
explicit ProductWizard(const QString &name, QLayout *layout,
                       QWidget *parent = nullptr)
int exec()  // 重写 exec，加载上次保存的模式
```

```cpp
static void addItem(bool displayable, const QString &text,
                    QAction *act1, QAction *act2 = nullptr,
                    QAction *act3 = nullptr)
static void addItem(bool displayable, const QString &text,
                    QWidget *wgt1, QWidget *wgt2 = nullptr,
                    QWidget *wgt3 = nullptr)
static void addItems(bool displayable, const QString &text,
                     QList<QAction *> &actions)
static void addItems(bool displayable, const QString &text,
                     QList<QWidget *> &widgets)
```
注册功能项，支持按模式显示/隐藏。每个 `addItem` 最多支持 3 个控件或动作。

```cpp
static QGridLayout *wizardLayout()
```
获取向导布局。

#### 信号

```cpp
void itemsDisabled(QList<QObject *> items)
```
当功能被禁用时发射。

#### 私有结构体

```cpp
struct ItemMember {
    QCheckBox *checkBox;
    QList<QObject *> objects;
    int isActions     : 1;  // 是否包含 QAction 对象
    int isWidgets     : 1;  // 是否包含 QWidget 对象
    int isDisplayable : 1;  // 是否可显示
};
```

#### 私有成员

- `QSettings *const m_settings` — 持久化存储用户选择的功能模式
- `Reward *const m_reward` — 打赏组件
- `static QGridLayout *m_gridLayout` — 向导布局
- `static QList<ItemMember> m_items` — 已注册的功能项列表

#### 私有方法 / 槽

| 成员 | 说明 |
|------|------|
| `static void addItem_helper(bool, const QString &, ItemMember &)` | `addItem` 的内部实现 |
| `void on_okButton_clicked()` | 点击"确定" |
| `void on_basicsRadioButton_clicked()` | 选择基础版 |
| `void on_customRadioButton_clicked()` | 选择定制版 |
| `void on_fullFuncRadioButton_clicked()` | 选择全功能版 |
| `void on_fullFuncPasswordLineEdit_textChanged(const QString &arg1)` | 全功能版密码输入变化 |
| `void on_selectAllCheckBox_stateChanged(int arg1)` | 全选复选框状态变化 |

#### 私有枚举

```cpp
enum Type {
    TYPE_BASICS = 0,    // 基础模式
    TYPE_CUSTOM,        // 自定义模式
    TYPE_FULLFUNC       // 全功能模式
};
```

## VCI 驱动 API（ControlCAN.h）

以下为项目使用的主要 VCI 函数：

| 函数 | 说明 |
|------|------|
| `VCI_OpenDevice(DWORD, DWORD, DWORD)` | 打开 CAN 设备 |
| `VCI_CloseDevice(DWORD, DWORD)` | 关闭 CAN 设备 |
| `VCI_InitCAN(DWORD, DWORD, DWORD, PVCI_INIT_CONFIG)` | 初始化 CAN 通道 |
| `VCI_StartCAN(DWORD, DWORD, DWORD)` | 启动 CAN 通道 |
| `VCI_ResetCAN(DWORD, DWORD, DWORD)` | 复位 CAN 通道 |
| `VCI_Transmit(DWORD, DWORD, DWORD, PVCI_CAN_OBJ, ULONG Len)` | 发送 CAN 帧 |
| `VCI_Receive(DWORD, DWORD, DWORD, PVCI_CAN_OBJ, ULONG Len, INT WaitTime)` | 接收 CAN 帧 |
| `VCI_GetReceiveNum(DWORD, DWORD, DWORD)` | 获取接收缓冲区帧数 |

**关键数据结构**：

```cpp
typedef struct _VCI_CAN_OBJ {
    UINT ID;             // CAN 帧 ID
    UINT TimeStamp;      // 时间戳（单位 0.1ms，见 timeStampToTimeStr）
    BYTE TimeFlag;       // 时间标志
    BYTE SendType;       // 发送类型
    BYTE RemoteFlag;     // 远程帧标志
    BYTE ExternFlag;     // 扩展帧标志
    BYTE DataLen;        // 数据长度（0-8）
    BYTE Data[8];        // 数据字节
    BYTE Reserved[3];    // 保留
} VCI_CAN_OBJ;

typedef struct _VCI_INIT_CONFIG {
    DWORD AccCode;       // 验收码
    DWORD AccMask;       // 屏蔽码
    DWORD Reserved;      // 保留
    UCHAR Filter;        // 滤波方式
    UCHAR Timing0;       // 定时器 0
    UCHAR Timing1;       // 定时器 1
    UCHAR Mode;          // 工作模式
} VCI_INIT_CONFIG;
```

---

## 协议报文格式详细说明

本文档描述软件自动响应模式下，UDS、CCP、XCP 三种协议的报文格式和交互逻辑，以源码实现为准。

### 通用 CAN 帧格式

所有协议均基于标准 CAN 2.0 数据帧，每帧固定 8 字节数据域。

```
┌──────────┬──────────┬──────────────────────────────────────────┐
│  CAN ID  │ DataLen  │              Data[0..7]                  │
│ (11/29位) │  (0-8)   │                                          │
└──────────┴──────────┴──────────────────────────────────────────┘
```

- **请求帧 CAN ID**（`m_reqcanid`）：诊断仪（上位机）发出，ECU 接收
- **响应帧 CAN ID**（`m_rspcanid`）：软件模拟 ECU 回复，由 `AutoDiagnose` 对话框配置
- CAN ID > 0xFFFF 时自动使用扩展帧（29位）

### UDS 协议（ISO 14229 / ISO 15765-2）

#### 传输层帧类型（ISO 15765-2）

UDS 使用 ISO 15765-2 传输层，通过 Data[0] 高 4 位区分帧类型：

| Data[0] 高4位 | 帧类型 | 说明 |
|--------------|--------|------|
| 0x0x（0~7）  | 单帧 SF | 完整报文在一帧内，Data[0] = 数据长度 |
| 0x1x         | 首帧 FF | 多帧报文第一帧，Data[0..1] = 总长度 |
| 0x2x         | 连续帧 CF | 多帧报文后续帧，Data[0] = 序号（0x21起） |
| 0x3x         | 流控帧 FC | 接收方发出，控制发送节奏 |

#### 单帧请求与响应

```
请求帧（ECU → 软件）:
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ Len  │ SID  │ Sub  │ ...  │ ...  │ ...  │ ...  │ ...  │
│(0-7) │      │      │      │      │      │      │      │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┘

响应帧（软件 → ECU）:
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ Len  │SID+40│ Sub  │ ...  │ ...  │ FF   │ FF   │ FF   │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┘
```

响应 SID = 请求 SID + 0x40（肯定响应规则），未使用字节填充 0xFF。

#### 各服务报文详解

**0x10 — DiagnosticSessionControl（诊断会话控制）**

```
请求: [0x02] [0x10] [SubFunc] [FF FF FF FF FF]
响应: [0x06] [0x50] [SubFunc] [0x00] [0x32] [0x01] [0xEA] [FF]
```

- `SubFunc`：会话类型（0x01=默认会话，0x02=编程会话，0x03=扩展会话）
- 响应固定返回 P2=0x0032（50ms），P2*=0x01EA（490ms）

**0x11 — ECUReset（ECU 复位）**

```
请求: [0x02] [0x11] [ResetType] [FF FF FF FF FF]
响应: [0x02] [0x51] [ResetType] [FF FF FF FF FF]
```

收到 ECUReset 时同时关闭 OTA 数据文件（`m_file.close()`）。

**0x27 — SecurityAccess（安全访问）**

请求种子（SubFunc 为奇数）：
```
请求: [0x02] [0x27] [0x01] [FF FF FF FF FF]  ← 请求种子
响应: [0x06] [0x67] [0x01] [0x1A] [0x2B] [0x3C] [0x4D] [FF]
                            └─────────────────────────┘
                                  固定种子值
```

发送密钥（SubFunc 为偶数）：
```
请求: [0x02] [0x27] [0x02] [Key...] [FF FF FF]  ← 发送密钥
响应: [0x02] [0x67] [0x02] [FF FF FF FF FF FF]  ← 肯定响应
```

**0x31 — RoutineControl（例程控制）**

软件根据子功能和例程 ID 区分三种响应模式：

模式 A（`data[2]==0xFA` 且 `data[3]==0xFF`）：
```
请求: [0x04] [0x31] [0xFA] [0xFF] [0x00] [FF FF FF]
响应: [0x04] [0x71] [0xFA] [0x00] [0x00] [FF FF FF]
```

模式 B（`data[3]==0x02 && data[4]==0x02` 或 `data[3]==0xFF && data[4]==0x00`）：
```
请求: [0x05] [0x31] [SubType] [0x02] [0x02] [FF FF FF]
响应: [0x04] [0x71] [SubType] [0x02] [0x02] [FF FF FF]
```

模式 C（其他例程）：
```
请求: [Len] [0x31] [SubType] [ID_H] [ID_L] [Data...] [FF]
响应: [Len+1] [0x71] [SubType] [ID_H] [ID_L] [Data...] [0x00] [FF...]
```

> 响应尾部不足 8 字节的部分由 `UDS_ecmHandle` 末尾的填充循环补齐——**从索引 `senddata[0]+1` 起填 `0xFF`**（源码：`for (int i = senddata[0]; i < 8; ++i) senddata[1 + i] = 0xFF;`）。因各分支写入的字节数与 `senddata[0]` 的关系不同，模式 A 在 `0x00` 后多留 1 个 `0x00`、模式 B 末尾的 `0x00` 被覆盖为 `0xFF`。上表已按**实际字节**校正。

**0x34 — RequestDownload（请求下载）**

多帧格式（首帧触发）：
```
首帧请求: [0x10] [TotalLen] [0x34] [DataFormatId] [AddrAndLenFormat] [Addr...] [Size...]
流控响应: [0x30] [0x00] [STmin] [0x00 0x00 0x00 0x00 0x00]
最终响应: [0x04] [0x74] [0x20] [0x0F] [0xFF] [FF FF FF]
                         └─────────────────────────┘
                         maxBlockLen = 0x0FFF（4095字节）
```

**0x36 — TransferData（数据传输）**

单帧模式（`data[0] < 0x08`，数据 ≤ 5 字节）：
```
请求: [Len] [0x36] [BlockSeqNum] [Data...] [FF...]
响应: [Len] [0x76] [BlockSeqNum] [Data...] [FF...]
```
- 响应由 `default` 分支生成：`memcpy(senddata, data, datalen)` 后执行 `senddata[1] += 0x40`（0x36→0x76），其余字节原样回显，`data[0]` 之后的字节填 0xFF
- 若 `m_genaratepacket` 开启且文件已打开，且 `data[0] > 2`，将 `Data[3 .. data[0]]`（共 `data[0]-2` 字节）写入 OTA 文件

多帧模式（首帧）：
```
首帧: [0x10] [TotalLen] [0x36] [BlockSeqNum] [Data0..3]
流控: [0x30] [0x00] [STmin] [0x00 0x00 0x00 0x00 0x00]
连续帧: [0x21] [Data4..10] [0x22] [Data11..17] ...
最终响应: [0x02] [0x76] [BlockSeqNum] [FF FF FF FF FF]
```

**0x37 — RequestTransferExit（退出数据传输）**

```
请求: [0x01] [0x37] [FF FF FF FF FF FF]
响应: [0x01] [0x77] [FF FF FF FF FF FF]
```

**0x3B — WriteFingerPrint（写指纹）**

```
请求: [0x02] [0x3B] [FPType] [FF FF FF FF FF]
响应: [0x02] [0x7B] [FPType] [FF FF FF FF FF]
```

多帧写指纹：
```
首帧: [0x10] [TotalLen] [0x3B] [FPType] [Data...]
响应: [0x02] [0x7B] [FPType] [FF FF FF FF FF]
```

**0x3E — TesterPresent（诊断仪在线）**

```
请求: [0x02] [0x3E] [0x00] [FF FF FF FF FF]
响应: [0x02] [0x7E] [0x00] [FF FF FF FF FF]
```

#### 多帧传输完整流程示例

```
ECU → 软件:  [10 0F 34 00 44 00 00 80 00 00 10 00]  首帧 RequestDownload
软件 → ECU:  [30 00 05 00 00 00 00 00]               流控帧 (STmin=5ms)
ECU → 软件:  [21 00 00 00 00 00 00 00]               连续帧
软件 → ECU:  [04 74 20 0F FF FF FF FF]               RequestDownload 响应

ECU → 软件:  [10 xx 36 01 D1 D2 D3 D4]              首帧 TransferData Block#1
软件 → ECU:  [30 00 05 00 00 00 00 00]               流控帧
ECU → 软件:  [21 D5 D6 D7 D8 D9 DA DB]              连续帧
             [22 DC DD DE DF E0 E1 E2]
             ...
软件 → ECU:  [02 76 01 FF FF FF FF FF]               TransferData 响应
```

#### 流控帧格式

```
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ 0x30 │  BS  │STmin │ 0x00 │ 0x00 │ 0x00 │ 0x00 │ 0x00 │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┘
  FC标志  块大小  帧间隔
```

- `BS`（Block Size）：固定 0x00，表示不限制块大小
- `STmin`：帧间最小间隔，由 `AutoDiagnose` 对话框配置（单位 ms）

### CCP 协议（CAN Calibration Protocol）

#### 帧结构

CCP 使用固定格式，请求帧和响应帧均为 8 字节：

**命令帧（CMD，ECU → 软件）**：
```
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ CMD  │ CTR  │ ...  │ ...  │ ...  │ ...  │ ...  │ ...  │
│(命令码)│(计数器)│         参数字节                        │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┘
```

**响应帧（CRM，软件 → ECU）**：
```
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ 0xFF │ ERR  │ CTR  │ ...  │ ...  │ ...  │ ...  │ ...  │
│(CRM) │(错误码)│(回显)│         返回数据                   │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┘
```

- `0xFF`：CRM 标识，固定值
- `ERR`：错误码，0x00 = 无错误
- `CTR`：回显请求帧的计数器字节（`data[1]`）

> **响应帧始终为 8 字节，且不做 0xFF 填充**。`CTR` 之后的字节先由各命令写入自己的响应字段，**剩余字节原样回显请求帧的 `data[2..]`**（源码为 `memcpy(senddata + cnt, &data[2], 8 - cnt)`）。因此"响应尾部"取决于请求帧内容，只有请求对应字节本身是 `0xFF` 时响应才是 `0xFF`。

#### 各命令报文详解

**0x01 — CONNECT（连接）**
```
请求: [0x01] [CTR] [Station_Addr_H] [Station_Addr_L] [FF FF FF FF]
响应: [0xFF] [0x00] [CTR] [data2..data6]      ← 无专属字段，全部回显请求第 3~7 字节
```

**0x17 — EXCHANGE_ID（交换站点标识）**
```
请求: [0x17] [CTR] [FF FF FF FF FF FF]
响应: [0xFF] [0x00] [CTR] [0x07] [0x00] [ResUse] [ResSave] [data2]
                                                ↑ 末位回显请求 data[2]
```

资源位定义：

| 位 | 资源 | 说明 |
|----|------|------|
| Bit0 | CAL | 标定页 |
| Bit1 | DAQ | 数据采集 |
| Bit6 | PGM | 编程（OTA） |

**0x02 — SET_MTA（设置内存传输地址）**
```
请求: [0x02] [CTR] [0x00] [ExtAddr] [Addr3] [Addr2] [Addr1] [Addr0]
响应: [0xFF] [0x00] [CTR] [0x00] [ExtAddr] [Addr3] [Addr2] [Addr1]   ← 回显请求第 3~7 字节
```
- `ExtAddr`：扩展地址（地址空间选择）
- `Addr3..0`：32位目标地址（大端序）
- 软件内部记录 `extaddr = data[3]`、`mta0 = data[4..7]`（大端），响应中回显请求对应字节

**0x03 — DNLOAD（数据下载）**
```
请求: [0x03] [CTR] [Size] [Data0] [Data1] ... [DataN]
响应: [0xFF] [0x00] [CTR] [ExtAddr] [MTA3] [MTA2] [MTA1] [MTA0]
```
- `Size`：本次下载字节数（最多 5 字节）
- 响应返回更新后的 MTA 地址（MTA += Size）
- 若 `m_genaratepacket` 开启，数据写入 OTA 文件

**0x23 — DNLOAD_6（数据下载 6 字节）**
```
请求: [0x23] [CTR] [Data0] [Data1] [Data2] [Data3] [Data4] [Data5]
响应: [0xFF] [0x00] [CTR] [ExtAddr] [MTA3] [MTA2] [MTA1] [MTA0]
```
固定下载 6 字节，MTA += 6。

**0x0E — BUILD_CHECKSUM（建立校验和）**
```
请求: [0x0E] [CTR] [BlockSize3] [BlockSize2] [BlockSize1] [BlockSize0] [FF FF]
响应: [0xFF] [0x00] [CTR] [0x02] [0x2D] [0xC5] [data2] [data3]   ← 末两字节回显请求 data[2]、data[3]
```
固定校验和值 0x2DC5（2 字节）。

**0x07 — DISCONNECT（断开连接）**
```
请求: [0x07] [CTR] [0x00] [Station_Addr_H] [Station_Addr_L] [FF FF FF]
响应: [0xFF] [0x00] [CTR] [data2..data6]      ← 回显请求第 3~7 字节
```
收到 DISCONNECT 时关闭 OTA 数据文件。

#### CCP OTA 升级完整流程示例

```
ECU → 软件:  [17 01 FF FF FF FF FF FF]  EXCHANGE_ID
软件 → ECU:  [FF 00 01 07 00 40 40 FF]  响应（PGM资源可用）

ECU → 软件:  [02 02 00 00 00 00 80 00]  SET_MTA（地址 0x00008000）
软件 → ECU:  [FF 00 02 00 00 00 00 80]  响应（回显请求第 3~7 字节）

ECU → 软件:  [23 03 D1 D2 D3 D4 D5 D6]  DNLOAD_6（写6字节）
软件 → ECU:  [FF 00 03 00 00 00 80 06]  响应（MTA=0x00008006）

ECU → 软件:  [23 04 D7 D8 D9 DA DB DC]  DNLOAD_6
软件 → ECU:  [FF 00 04 00 00 00 80 0C]  响应（MTA=0x0000800C）

...（重复直到数据传输完毕）...

ECU → 软件:  [0E 0A 00 00 10 00 FF FF]  BUILD_CHECKSUM（4096字节）
软件 → ECU:  [FF 00 0A 02 2D C5 00 00]  响应（校验和 0x2DC5；末两字节回显请求 data[2..3]=00 00）

ECU → 软件:  [07 0B 00 FF FF FF FF FF]  DISCONNECT
软件 → ECU:  [FF 00 0B 00 FF FF FF FF]  响应（回显请求第 3~7 字节；同时关闭OTA文件）
```

### XCP 协议

XCP 协议的帧结构和命令码与 CCP 完全相同（复用 `CCP_CMD_E` 枚举），但有以下差异：

| 差异点 | CCP | XCP |
|--------|-----|-----|
| DNLOAD 时写 OTA 文件 | 是 | 否（XCP 模式不写文件） |
| DNLOAD_6 时写 OTA 文件 | 是 | 否 |
| DISCONNECT 时关闭 OTA 文件 | 是 | 否（XCP 未实现 DISCONNECT 分支） |
| 其他命令响应 | 相同 | 相同 |

### 错误处理

**连续帧序号错误**：UDS 多帧传输中，若连续帧序号不连续（`preframeid + 1 ≠ data[0]`）：
1. 发出 `errorInfoSignal(ERROR_RECV, "帧序号出错-<canid>: <data>")`
2. 调用 `VCI_ClearBuffer()` 清空接收缓冲区
3. 调用 `exit(-1)` 终止程序

**流控帧过滤**：软件接收到流控帧时直接忽略，不做响应。判断条件：`(data[0] & 0x30) == 0x30`。

**CAN ID 不匹配**：所有协议处理函数首先检查 `canid == m_reqcanid`，不匹配则直接返回。

### OTA 数据文件

当 `m_genaratepacket` 开启时，软件将传输的数据实时写入文件：

- **文件路径**：`./Record/<协议>-TRANS-PACKET-123456.bin`
- **写入模式**：追加写（`QIODevice::Append`），不覆盖已有数据
- **触发条件**：文件在 `startupAutoDiagI()` 时打开，在 ECUReset（UDS）或 DISCONNECT（CCP）时关闭

| 协议 | 写入时机 | 写入内容 |
|------|----------|----------|
| UDS 0x36 单帧 | 收到 TransferData | `Data[3..Len]` |
| UDS 0x36 多帧 | 首帧 + 连续帧 | 首帧 `Data[4..7]`，连续帧 `Data[1..7]` |
| CCP DNLOAD | 收到命令 | `Data[3..3+Size-1]` |
| CCP DNLOAD_6 | 收到命令 | `Data[2..7]`（6字节） |
