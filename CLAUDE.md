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

版本号定义在 `CetDiagnosticInstrument/version.h`，为**唯一出处**（exe 版本信息经 `app.rc` 取自此处）。修改版本时同步更新该文件，并核对安装包 `CetDiagnosticInstrument-Setup/CetDiagnosticInstrument.iss` 的 `MyAppVersion`（Inno Setup 无法解析 C 头文件，须手改）。
版本编码 `(CXYQK5152.CDSI<版本>.G<日期>)` 的**含义以 `version.h` 内注释为准**（此处不复述，避免漂移）。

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
- Qt5: Widgets、Network 模块（构建链接；源码未使用 Svg，`Qt5Svg.dll` 仅由 `windeployqt` 随图标/图片格式插件一并发布）
- OpenSSL 1.1（`libcrypto-1_1.dll`、`libssl-1_1.dll`）

## 注意事项

- 项目为 32-bit 可执行文件，必须使用 MinGW 32-bit 工具链
- 无测试目录，目前没有自动化测试
- `.gitignore` 排除了 `build/` 目录和隐藏文件（`.gitignore` 和 `.gitattributes` 除外）
- Git LFS 管理 png/jpg/mp4 等大文件

## HTML 文档要求

### 1. 样式统一
- **页面主体**：白色（`#ffffff`）或浅灰色背景（`#fafafa`），深色文字（`#1e2a3e` 或 `#3b3f46`），禁止深色或黑色背景。
- **代码块**：使用深色背景（推荐 `#1e1e1e`、`#282c34` 或 `#2d2d2d`），搭配语法高亮（关键字、字符串、注释、函数名等使用对比鲜明的亮色）。
- **表格、引用、列表**：保持浅色系，使用柔和的边框和底色（如 `#f6f8fa` 背景，`#e2e8f0` 边框）。
- 页面最大宽度 `1000px`，居中显示，移动端自适应；代码块支持横向滚动（`overflow-x: auto`）。

### 2. 语法高亮
- 必须支持至少以下语言：C、C++、Python、Bash、JavaScript、Markdown、JSON、YAML。
- 推荐使用 **highlight.js** 或 **Prism.js**，并加载对应语言插件。若使用纯 CSS 方案，需覆盖常见 token 类型。
- **重要**：highlight.js 的深色主题 CSS（如 `atom-one-dark`）会覆盖所有 `code` 元素的背景色，导致行内代码也变成深色背景。必须对行内代码加 `!important` 强制覆盖：
  ```css
  #doc-content code:not(pre code) {
    background: #f0f4f8 !important;
    color: #c7254e !important;
  }
  ```
- **重要**：highlight.js 无法识别的语言（如 `.pro`、`.iss` 等）不会着色，代码块文字会继承深色主题的暗色，在深色背景上看不清。必须为 `pre code` 设置默认浅色文字：
  ```css
  #doc-content pre code {
    color: #abb2bf;  /* 默认浅灰，hljs 着色后会覆盖此值 */
  }
  ```

### 3. 一键复制全文
- 每个 HTML 文档顶部或右上角有一个 **[Copy]** 按钮。
- 点击按钮复制**整个文档的正文纯文本**（不含按钮、页脚、YAML Frontmatter 等界面元素，但保留段落结构、列表符号、代码块内的缩进与换行）。
- 复制成功后显示短暂提示（如"✅ 已复制全文"），提示浮层需位于页面底部中央，2 秒后自动消失。

### 4. 代码块独立复制
- 每个 `<pre><code>` 代码块右上角增加一个小型"📋 复制"按钮。
- 点击仅复制该代码块内的文本内容，不影响其他内容。
- 如果无法为每个代码块生成独立按钮，则至少保证全文复制时代码块格式完整（不会丢失缩进或变成连续文本）。

### 5. 修复与优化
- 自动修复常见 Markdown 格式错误：
  - 标题 `#标题` → `# 标题`
  - 列表 `-条目` → `- 条目`
  - 代码块标记未闭合时补全
- 忽略 YAML Frontmatter（`--- ... ---` 块），不显示在正文中；但将其中的 `title` 字段值用于 HTML `<title>` 标签。
- 相对路径资源（如图片）需转换为有效路径，或将图片复制到输出目录并更新引用。
- 每页底部添加一行：`📄 文档转换 · 笔名 CetXiyuan`。

### 6. 输出格式与编码
- 使用 `UTF-8` 编码，文档类型为 `<!DOCTYPE html>`。
- **单个 `.md` 文件**：直接输出完整的 HTML 代码。
- **多个 `.md` 文件**：输出一个独立的 **Python 脚本**（依赖 `markdown` 和 `pygments` 或 `highlight.js` 的本地库），该脚本读取所有 `.md` 文件，按上述要求生成对应的 `.html` 文件。
- html文档统一保存到 `docs/html/` 目录下。
- 若 Markdown 中包含本地图片，脚本须将图片复制到 `docs/html/assets/` 并更新引用路径（保留相对目录结构）。

## 🔍 全量审核协议（DoD · 2026-11-27 冻结）

> 触发词：用户说"**全量审核 / 全量检验 / 审核所有文档 / 一次做完**"时，严格按本协议执行。
> **审核对象**：`docs/` 手册 × 源码（`CetDiagnosticInstrument/`）× 构建/安装配置（`CMakeLists.txt`、`.pro`、`CetDiagnosticInstrument.iss`）。
> **本协议已冻结**：固定维度表未改动 **且** `python docs/doc_check.py` 为 ✅ → 无需重审（含协议自身）。

### 三个铁律（比提示词措辞重要）

1. **闭集维度**——审核维度**固定、封闭**（下表 7 项），**不新增视角**。不在这 7 项里发现的东西，叫「**新决策**」，不叫「新问题」，**单列**。
2. **先审后改**——第一轮**只产出问题清单**（文件:行号 + 严重度），**不改文件**；用户确认后再改。**不得边审边改**——改动本身会制造新的"改了 A 没改 B"。
3. **问题沉淀为回归测试**——每发现一个**机器可查**的问题 → **写进 `docs/doc_check.py`**。同类问题**机器永久堵死**，不再靠"下次人工审核"发现。这是"一次性做完"的真正含义。

### 固定维度（7 项，逐项判定，不许跳项）

| # | 维度 | 判定内容 | 执行 |
|---|------|----------|------|
| ① | **源码事实** | docs 里每个枚举值/常量/函数签名/类成员/报文格式 → 对照 `.h/.cpp` 逐条核（名称、值、参数、返回值、行为） | 手动 |
| ② | **文档内部一致** | 4 份手册之间同一事实是否冲突（版本、类名、报文格式、参数口径） | 手动 |
| ③ | **版本一致性** | `version.h`（唯一出处，exe 经 `app.rc` 取自此处）↔ `.iss MyAppVersion`；发布包命名 | doc_check **C** |
| ④ | **标识 SSOT** | **非版本**的重复完整值（`MD_FILES` 清单、类名清单等）→ "一处完整值、别处只写指针" | doc_check **B** |
| ⑤ | **文档管线** | `convert_md_to_html.py` ↔ `docs/*.md` ↔ `docs/html/*.html` 配对 + 内链方向 | doc_check **A/D** |
| ⑥ | **格式/编码/残留** | 代码块围栏、表格列数、相邻重复行、**UTF-8 编码**、已知旧值 | doc_check **E/F/G** |
| ⑦ | **构建配置一致** | 构建指南命令 ↔ `CMakeLists.txt`/`.pro`（Qt 组件、C++17、链接库、TARGET 名）；`.iss` 源目录可解析 | 手动 + doc_check **H** |

> **③ 的边界（防复发）**：`CMakeLists.txt` 的 `project(... VERSION)` 在 **Windows-only 构建下不生效**——仅喂 `MACOSX_BUNDLE_*`（被忽略），而 exe 版本经 `app.rc` 取自 `version.h` → **不再作为审核项**（见"已登记"表）。③ 只看 `version.h` ↔ `.iss`。

### 输出格式（固定）

```
一、问题清单（🔴/🟡）—— 每条 = 文件:行号 + 现状 + 应为 + 严重度
二、需你决策（单列，不算"问题"）
三、🟢 归档（不影响收尾）
四、本轮沉淀进 doc_check 的检查项（把机器可查的变成回归测试）
五、收尾：清单条数 + 未闭环项 + 重跑结果
```

### 收敛判据

- 改完 → **重跑同一 7 维**，直到**本轮零新增**；
- 若仍冒新项 → **必须写明"上一轮为什么漏"**，并把该项**补进 `docs/doc_check.py`**（机器化，杜绝复发）；
- **收敛定义：🔴 = 0**（脚本能查的永不为红）。⚠️ 仅指**已登记项**（见"已登记"表）——**再现不构成"新问题"**。

### 确定性检查（铁律③落地）

```bash
python docs/doc_check.py        # ✅ 通过（0 🔴）才算收尾；退出码 0=过 / 1=有🔴
```

- **覆盖 A~H**：**A** md↔html 配对（双向）· **B** `MD_FILES` == `docs/*.md` 实际集合 · **C** 版本一致（`version.h` ↔ `.iss`）· **D** 内链方向（md→`.md`、html→`.html`）· **E** 格式（围栏闭合、表格列数、相邻重复行）· **F** 旧值/版本标识残留（如 `CetSScom`；及 `CDSI###`／`CetDiagnosticInstrument###` 须与 `version.h` 一致）· **G** 编码（`*.md` 必须 UTF-8）· **H** `.iss` 源目录/主程序存在。
- **零依赖**：仅标准库（对比 `convert_md_to_html.py` 需 `markdown`）。
- **扫描范围**：内容检查针对 `docs/*.md`（根 `README.md` 仅参与 **G** 编码项）；HTML 为生成物，**仅**用于 **A** 配对与 **D** 内链方向，不核对其正文；`CLAUDE.md` 不参与 F（自身是规则文件）。

### ✅ 审定基线 —— "最终版"的可证判据

> **"最终版"定义**：`python docs/doc_check.py` 输出 **`✅ 通过`** **且** 下表对应行未被修改 → **无需重审**。
> 此后只会冒出"新问题"的两种情形：① **文档/源码被改**（→ 重跑脚本自动核）；② **新决策**（单列交用户拍板）。
> ⚠️ **禁止对同一批"未改动"的文字反复换方法深挖**——"这次又找到新的" = 上次没按本协议收敛，须把该项**补进 `doc_check.py` 机器化**，而不是再来一轮人眼审核。

| 维度 | 判定方式 | 机检项 | 状态 | 冻结日 |
|------|----------|--------|------|--------|
| ③ 版本一致性 | `version.h` ↔ `.iss` | C | ✅ 已冻结 | 2026-11-27 |
| ④ 标识 SSOT | `MD_FILES` == `docs/*.md` | B | ✅ 已冻结 | 2026-11-27 |
| ⑤ 文档管线 | 配对 + 内链方向 | A/D | ✅ 已冻结 | 2026-11-27 |
| ⑥ 格式/编码/残留 | 围栏/表格/重复/UTF-8/旧值·版本标识 | E/F/G | ✅ 已冻结 | 2026-11-27 |
| ⑦ 构建配置（机检部分） | `.iss` 源目录可解析 | H | ✅ 已冻结 | 2026-11-27 |
| ① 源码事实 | 枚举/函数/类成员/报文 vs 源码 | — | ✅ 已冻结（首审 2026-11-30） | 2026-11-30 |
| ② 文档内部一致 | 4 份手册同事实比对 | — | ✅ 已冻结（首审 2026-11-30） | 2026-11-30 |
| ⑦ 构建配置（手动部分） | 指南命令 ↔ `CMakeLists`/`.pro` | — | ✅ 已冻结（首审 2026-11-30） | 2026-11-30 |

**已登记（经复核为"非缺陷/整理项"，不再作为审核发现）**：

| 位置 | 结论 | 理由（复核依据） |
|------|------|------------------|
| `CMakeLists.txt` `project(... VERSION 0.1)` | **非缺陷** | Windows-only 下 `VERSION` 仅喂 `MACOSX_BUNDLE_*`（被忽略）；exe 版本经 `app.rc`←`version.h`。无需对齐 |
| `CetDiagnosticInstrument.iss` `MyAppVersion` 硬编码 | **非缺陷** | Inno Setup 无法解析 C 头文件，硬编码为常规做法；随 `version.h` 手改即可 |
| `CMakeLists.txt` 注释 `CetSScom` | **整理项** | 陈旧注释、无功能影响；属源码改动，按用户意愿暂不动 |
| `version.h` `RELEASE_DATE` 编码 `GA32` | **已闭环** | 本文件"版本管理"节改为**指向 `version.h` 注释**，不再复述编码（消除漂移） |
| `README.md` 非 UTF-8（GBK） | **已闭环** | 已转 UTF-8；由 `doc_check.py` **G** 项永久堵死 |
| 手册版本标识陈旧（`4.6.0`/`CDSI460`/`G832`/`v4.6.0`） | **已闭环** | 已全部校正为 `4.7.0`/`CDSI470`/`GA32`/`v4.7.0`；由 `doc_check.py` **F** 项（含 `CDSI###`/`CetDiagnosticInstrument###`/`vX.Y.Z`）永久堵死 |
| `维护者指南.md` 风约定「4 空格不用 Tab」「K&R」 | **非缺陷（约定类）** | 手册规定的是**标准**；源码个别处用 Tab/Allman，属源码未遵守约定，非文档错误 |
| 构建指南 release 目录树 / `windeployqt --no-translations` | **非缺陷（示例）** | 目录树为代表性示例、命令为示例写法，非穷举/非唯一方式 |
| `version.h` 注释 `G631` 示例自相矛盾 | **待决策（源码）** | 源码注释笔误；按"不动源码"暂留，待用户定 |
| `UDS_ecmHandle` FF 填充 off-by-one（mycanthread.cpp:476-478） | **待决策（源码）** | 已按**实际字节**修正 API参考 文档；源码是否修为一致填充待用户定 |

**自检清单**（每次会话结束前）：

```
□ 本次是否修改/新建/删除了 docs/*.md 或 docs/html/*.html？
□ 如果是，是否已运行 python docs/convert_md_to_html.py 同步？
□ 是否运行 python docs/doc_check.py —— 必须 0 🔴
□ 是否改动 version.h？如果是，.iss 的 MyAppVersion 是否同步？
```
