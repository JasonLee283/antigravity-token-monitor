<div align="center">

# 🚀 Antigravity Token Monitor

**Real-Time Context Window & Token Usage Floating Pill for Google Antigravity 2.0**

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Antigravity](https://img.shields.io/badge/Antigravity-2.0%20Ready-purple.svg)](https://antigravity.google)
[![Dependencies](https://img.shields.io/badge/dependencies-0%20(Pure%20Python)-brightgreen.svg)]()

[English](#english) | [中文说明](#中文说明)

</div>

---

<a name="english"></a>
## 🌟 English Overview

**Antigravity Token Monitor** is an ultra-lightweight, non-intrusive desktop floating widget and official Sidecar for **Google Antigravity 2.0**. It tracks and visualizes real-time conversation context window usage, cached tokens, new prompt inputs, and reasoning outputs directly from local SQLite databases.

### ✨ Key Features

- 🎯 **Ground-Truth Precision**: Directly parses local `~/.gemini/antigravity/conversations/<id>.db` generation metadata protobuf blobs in read-only mode (`mode=ro`). Zero API key leakage, zero network sniffing errors.
- ⚡ **Zero External Dependencies**: Built entirely using Python's standard library (`tkinter`, `sqlite3`, `json`). No `pip install` required!
- 🎨 **Modern Dark Glassmorphism UI**:
  - **Pill Mode**: Compact floating capsule (e.g. `● 183.4k / 1.0M (17.5%)`) with real-time health indicator (🟢 < 50%, 🟡 50-80%, 🔴 > 80%).
  - **Card Mode**: Expandable dashboard showing active model, conversation ID, cached tokens, new inputs, thought/output tokens, and a graphical context progress bar.
  - **Customizable**: Draggable anywhere, always-on-top toggle, opacity slider (100%/85%/70%/50%), and refresh rate controls via right-click context menu.
- 🤖 **Official Antigravity 2.0 Sidecar Support**: Seamlessly registers as an Antigravity companion process—automatically launches with Antigravity and restarts on failure.

---

### 🖥️ Preview & UI Layout

```text
┌──────────────────────────────────────────────┐
│  ● 191.2k / 1.0M (18.2%)                   ▾ │  <- Compact Pill
└──────────────────────────────────────────────┘
                    ▲ (Click to expand)
┌──────────────────────────────────────────────┐
│  ● 191.2k / 1.0M (18.2%)                   ▴ │
├──────────────────────────────────────────────┤
│ Model: GEMINI-3.7-FLASH (68 Turns)           │
│ ID: 75b2a82b-6cb8-43...                      │
│ ━━━━━━━━━━━━━━━━━░░░░░░░░░░░░░░░░░░░░░░░░░░   │  <- Context Progress Bar
│                                              │
│ Cached Context:        183,790 (183.8k)      │
│ New Prompt Input:        7,360 (7.4k)        │
│ Thought / Output:        1,380 (1.4k)        │
│ Total Context Window:  191,150 / 1,048,576   │
└──────────────────────────────────────────────┘
```

---

### 🚀 Getting Started

#### Option 1: Standalone Floating Widget (Recommended)
- **Windows**: Double-click `run.bat` or `run_gui.pyw` (silent startup without command prompt window).
- **macOS / Linux**:
  ```bash
  python3 main.py
  ```

#### Option 2: Register as Official Antigravity Sidecar
To automatically launch the monitor whenever Antigravity 2.0 starts:
```bash
python install.py
```
To uninstall the Sidecar:
```bash
python install.py uninstall
```

#### Option 3: Terminal CLI
- **Single Check**:
  ```bash
  python main.py --cli
  ```
- **Real-Time Terminal Stream**:
  ```bash
  python main.py --watch
  ```

---

### 🖱️ Controls & Shortcuts

| Action | Control |
| :--- | :--- |
| **Move Widget** | Left-click and drag the pill |
| **Expand / Collapse** | Click the `▾`/`▴` icon or double-click the pill |
| **Context Menu** | Right-click anywhere on the widget |
| **Always on Top** | Right-click -> Toggle `Always on Top` |
| **Opacity** | Right-click -> Select `Opacity` (100%, 85%, 70%, 50%) |
| **Refresh Interval** | Right-click -> Select `Refresh` (1s, 2s, 5s) |
| **Close** | Right-click -> Select `Exit` |

---

<a name="中文说明"></a>
## 🌟 中文说明

**Antigravity Token Monitor** 是一款专为 **Google Antigravity 2.0 独立桌面端** 打造的极简、轻量级、非侵入式「上下文与 Token 用量监控悬浮胶囊」。

### ✨ 核心亮点

1. **真实底层数据**：通过只读模式监听 `~/.gemini/antigravity/conversations/` 下最新的 SQLite 记录，直接解码 Protobuf 生成元数据，获取 Gemini 真实返回的 **缓存 Token（Cached）**、**新增输入 Token（New Input）** 与 **思考/生成 Token（Output）**。
2. **零外部依赖（纯标准库）**：仅使用 Python 内置库（`tkinter`, `sqlite3`），不需要 `pip install` 任何第三方包，轻量且绝不与系统环境冲突。
3. **现代暗黑悬浮胶囊 UI**：
   - **胶囊模式**：常驻桌面小药丸（如 `● 191.2k / 1.0M (18.2%)`），健康状态指示灯（🟢 < 50% / 🟡 50-80% / 🔴 > 80%）。
   - **展开看板**：点击查看模型名、会话简码、缓存命中量、新增输入量、思考消耗量与上下文进度条。
   - **个性化设置**：右键菜单支持始终置顶、透明度调节、刷新频率调整、位置锁定。
4. **官方 Sidecar 深度集成**：支持通过 `install.py` 一键注册为 Antigravity 官方 Sidecar 伴生进程，随 Antigravity 自启与守护。

---

### 📁 项目结构

```text
antigravity_token_monitor/
├── token_engine.py      # SQLite 只读监听与 Protobuf 二进制流解码核心
├── floating_widget.py   # 基于 Tkinter 的暗黑玻璃风半透明悬浮窗 UI
├── main.py              # 主入口程序 (支持 --gui, --cli, --watch)
├── run_gui.pyw          # Windows 静默启动器 (无黑框控制台)
├── run.bat              # Windows 批处理快捷启动
├── sidecar.json         # Antigravity 官方 Sidecar 声明清单
├── install.py           # Sidecar 一键安装/卸载脚本
├── pyproject.toml       # Python 项目打包清单
├── LICENSE              # MIT 开源许可证
└── README.md            # 项目中英双语说明文档
```

---

### 🤝 贡献与反馈 (Contributing)

欢迎提交 Issue 和 Pull Request！
- 如发现新模型上下文上限变动，欢迎在 `token_engine.py` 中的 `MODEL_CONTEXT_LIMITS` 补充。
- 如有其他操作系统的视觉美化建议，欢迎交流。

---

### 📄 开源协议 (License)

本项目采用 [MIT License](LICENSE) 开源。
