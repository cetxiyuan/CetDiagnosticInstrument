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
