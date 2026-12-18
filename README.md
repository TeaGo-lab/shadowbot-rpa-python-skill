# ShadowBot (影刀) RPA Python Skill

专为 AI 编程助手（Antigravity / Claude Code / Codex / Cursor / Windsurf 等）打造的 **影刀 RPA Python（编码版）开发技能**。

本技能完整通读并整理了 [影刀 RPA 官方帮助中心](https://www.yingdao.com/yddoc/rpa/zh-CN/711891547003535360) 左侧 **「接口文档」全部 31 篇模块文档（364 个接口方法）** 与 **18 篇编码版/模块调用/Python 3.10 引擎升级指南**，并与影刀 6.x `xbot` SDK 实际签名逐项交叉核对，显式标注了官方示例笔误与关键字参数约束。

---

## 核心特性

- **100% 覆盖官方 `package` 与 `xbot` 接口体系**：按领域拆分为 8 份渐进式加载（Progressive Disclosure）参考手册，按需查阅、节省上下文 Token。
- **官方笔误与 SDK 坑点前置纠偏**：
  - 全部 `keyword-only`（`*`）参数明确标注（如 `Window.find(..., *, timeout=20)`、`excel.open(..., *, kind=...)`、`pdf.merge_pdfs(..., *, passwords=None)`）
  - 真实 SDK 拼写提醒（如 `app.dialog.show_notifycation`、`MobileSession.getoriention/setoriention`、`force_ime_ENG`）
  - 官方文档示例勘误（如 `xbot.mobile.u2` 导入规范、`xbot.ai.BaiduAI` 路径与参数、`xzip.unzip(unzip_dir_path=...)`、`WorkSheet.paste_range_ex` 替代弃用接口、补全 `xbot.ftp.connect` 完整签名）
  - Python 3.7 → 3.10 引擎升级不兼容写法 & 32 位影刀 `openpyxl` OOM / WOW64 注册表等 13 类实机排障方案
- **3 份开箱即用 RPA 代码模板**：覆盖网页采集 + Excel/数据表格、Win32 桌面自动化 + 图像兜底 + 交互弹窗、FTP + ZIP + PDF + OCR + ADO + Word 端到端流程。
- **自带零依赖静态检查脚本**：`scripts/validate_rpa_module.py` 一键检查语法、零宽/不可见字符、Python 3.10 兼容性及影刀 SDK 高频误用。

---

## 目录结构

```text
shadowbot-rpa-python-skill/
├── SKILL.md                                     # 技能主入口（模块契约、手册路由、避坑铁律、开发工作流）
├── references/
│   ├── core-package-app.md                      # package, xbot.logging, xbot.app.dialog, xbot.app.databook
│   ├── web-automation.md                        # xbot.web, WebBrowser, WebElement
│   ├── win32-desktop.md                         # xbot.win32, Window(含SAP), Element, Image, Screenshot, Clipboard, screensaver
│   ├── office-excel-word.md                     # xbot.excel(WorkBook/WorkSheet), xbot.word(Document/Selection)
│   ├── files-data-network.md                    # xbot.pdf, xbot.xzip, xbot.ado, xbot.ftp(connect/FTPBase)
│   ├── ai-ocr.md                                # XbotImage, TencentAI, AliyunAI, BaiduAI
│   ├── mobile-automation.md                     # xbot.mobile(u2/appium), MobileSession, MobileElement
│   └── coding-mode-and-troubleshooting.md       # 编码版工程规范、引擎升级、13类高频排障
├── examples/
│   ├── web_scrape_and_excel.py                  # 网页分页抓取 + JS注入 + Excel/数据表格
│   ├── win32_desktop_and_dialog.py              # 桌面客户端 + 剪贴板防输入法 + 图像兜底 + 自定义表单
│   └── file_pipeline_pdf_ftp_db.py              # FTP + ZIP + PDF + OCR + ADO + Word导出PDF
└── scripts/
    └── validate_rpa_module.py                   # 影刀 Python 模块静态检查器（仅依赖标准库）
```

---

## 安装方式

### 方式一：使用 Agent Skills CLI（推荐）

```bash
npx skills add TeaGo-lab/shadowbot-rpa-python-skill
```

### 方式二：Git Clone 到对应 Agent 的技能目录

- **项目级（Antigravity / Codex / 通用 `.agents` 规范）**：
  ```bash
  git clone https://github.com/TeaGo-lab/shadowbot-rpa-python-skill.git .agents/skills/shadowbot-rpa-python
  ```
- **Antigravity 全局技能目录**：
  ```bash
  git clone https://github.com/TeaGo-lab/shadowbot-rpa-python-skill.git ~/.gemini/config/skills/shadowbot-rpa-python
  ```
- **Claude Code 全局技能目录**：
  ```bash
  git clone https://github.com/TeaGo-lab/shadowbot-rpa-python-skill.git ~/.claude/skills/shadowbot-rpa-python
  ```

---

## 静态校验脚本用法

编写或修改任意影刀 Python 模块后，可直接运行内置检查器验证：

```bash
python scripts/validate_rpa_module.py path/to/your_rpa_module.py
```

在 Windows 上也可直接调用影刀自带的 Python 3.10 解释器：

```powershell
& "<ShadowBot安装目录>\python310\python.exe" scripts/validate_rpa_module.py path/to/your_rpa_module.py
```

检查项包括：
- 零宽字符 / 非法不可见字符（排查影刀常见的 `SyntaxError: invalid character in identifier`）
- Python 语法检查（AST）与 Python 3.10 引擎不兼容写法（`threading.current_thread().setName/getName/isDaemon/setDaemon`、`json.load(..., encoding=...)`）
- 影刀 SDK 高频坑点（`show_notification` → `show_notifycation`、`xbot.mobile.u2.*` 导入方式、`get_orientation` → `getoriention`、`merge_pdfs(password=...)` → `passwords=`、`unzip_dir_pat` → `unzip_dir_path`、`force_img_ENG` → `force_ime_ENG`、`xbot.baidu.*` → `xbot.ai.BaiduAI`、已弃用 `paste_range`、keyword-only `timeout`、`time.sleep` vs `xbot.sleep`）

---

## 许可协议

[MIT License](./LICENSE)
