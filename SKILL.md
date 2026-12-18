---
name: shadowbot-rpa-python
description: >-
  Use this skill whenever developing, refactoring, reviewing, or debugging
  ShadowBot (影刀) RPA workflows in Python coding mode (编码版 / Python模块 /
  插入代码段 / 自定义指令编码版). Covers the full official `package` and `xbot`
  API surface (`xbot.web`, `xbot.win32`, `xbot.excel`, `xbot.word`, `xbot.pdf`,
  `xbot.app`, `xbot.logging`, `xbot.ado`, `xbot.ai`, `xbot.mobile`, `xbot.ftp`,
  `xbot.xzip`), flow parameter/global variable conventions, Python 3.7 vs 3.10
  engine compatibility, and verified SDK gotchas.
---

# 影刀 RPA Python（编码版）开发技能

本技能基于影刀 RPA 官方左侧「接口文档」全部 31 篇模块文档及编码版/引擎升级指南整理，并与本地影刀 6.0.25 `xbot` SDK 签名交叉核对，专用于以纯 Python 或“可视化流程 + Python 模块”方式开发、重构与排障影刀 RPA 应用。

---

## 一、标准模块骨架与运行契约

每个新建的影刀 Python 模块位于应用内 `xbot_robot/` 包下，遵循固定导入与入口约定：

```python
# 使用提醒:
# 1. xbot 包提供网页/桌面/Excel/Word/PDF/日志/AI/手机/FTP/压缩等自动化能力
# 2. package 包提供当前应用的元素选择器、图像选择器、全局变量与资源文件访问
# 3. 作为独立流程或「调用模块(main)」运行时执行 main(args)
# 4. 可视化流程也可通过「调用模块」直接调用本文件内的任意自定义函数

import xbot
from xbot import print, sleep
from xbot.errors import UIAError
from . import package
from .package import variables as glv


def main(args):
    # 1) 读取流程输入参数 / 写回流程输出参数（args 为字典）
    keyword = args.get("keyword", "影刀RPA")

    # 2) 读取或修改应用级全局变量
    env = glv.get("env", "prod") if hasattr(glv, "get") else glv["env"]

    # 3) 业务执行
    xbot.logging.info(f"[{env}] 开始执行，关键词={keyword}")
    result = run_task(keyword)

    # 4) 回写流程输出参数
    args["result"] = result


def run_task(keyword: str) -> str:
    """可被可视化「调用模块」指令直接调用的纯函数（支持默认参数与多返回值）"""
    sleep(0.5)
    return f"done:{keyword}"
```

### 核心运行约定

| 场景 | 规范写法 | 关键说明 |
|---|---|---|
| 日志输出 | `from xbot import print` 或 `xbot.logging.info/debug/warning/error` | `xbot.print` 默认 `end=''`，勿传 `file`/`flush`；5.26 前「插入代码段」必须显式 `from xbot import print` 才会写入运行日志 |
| 休眠等待 | `from xbot import sleep` -> `sleep(secs)` | 优先用 `xbot.sleep` 而非 `time.sleep`，确保影刀停止按钮可及时中断 |
| 流程参数 | `main(args)` 中读写 `args['参数名']` | 独立函数直接定义形参并 `return`（多输出返回元组） |
| 全局变量 | `from .package import variables as glv` -> `glv['名称']` | 跨流程共享；修改即生效 |
| 元素/图像 | `package.selector('元素名')` / `package.image_selector('图像名')` | 多数 `find()`/`click()` 也直接接受元素库名称字符串 `'元素名'`，但 web 与 win 元素不可混用 |
| 资源文件 | `package.resources.get_text/get_bytes/copy_to/add_to_clipboard` | 随应用打包分发 |
| 同应用模块 | `from . import helper_module` | 必须使用相对导入 `.` |
| 本地 `.py` 脚本 | 放入应用资源文件后 `from .resources.foo import bar` | 适合复用外部工具脚本 |
| 调用自定义指令 | `import xbot_extensions` -> `xbot_extensions.<指令集编码>.<模块/流程>(...)` | 必须用**指令集编码**而非中文显示名 |
| 异常捕获 | `from xbot.errors import UIAError` | 元素超时、网页加载超时、窗口等待超时均抛出 `UIAError` |

---

## 二、按需查阅接口参考手册（Progressive Disclosure）

编写具体业务代码前，先根据任务域加载对应 `references/` 手册（切勿凭记忆猜测方法名或关键字参数）：

| 开发领域 | 核心命名空间 | 参考手册 |
|---|---|---|
| 应用基础、选择器、资源、日志、弹窗、数据表格 | `package`, `xbot.logging`, `xbot.app.dialog`, `xbot.app.databook` | [core-package-app.md](./references/core-package-app.md) |
| 网页自动化、Cookie、JS 注入、抓包、上传下载、表格抓取 | `xbot.web`, `WebBrowser`, `WebElement` | [web-automation.md](./references/web-automation.md) |
| 桌面软件自动化、SAP GUI、键鼠模拟、图像点击、截图、剪贴板、屏保 | `xbot.win32`, `Win32Window`, `Win32Element`, `Image`, `Screenshot`, `Clipboard`, `screensaver` | [win32-desktop.md](./references/win32-desktop.md) |
| Excel & Word 自动化（Office / WPS / openpyxl、透视表、书签、PDF 导出） | `xbot.excel`, `WorkBook`, `WorkSheet`, `xbot.word`, `Document`, `Selection` | [office-excel-word.md](./references/office-excel-word.md) |
| PDF、ZIP 压缩解压、ADO 数据库、FTP/SFTP | `xbot.pdf`, `xbot.xzip`, `xbot.ado`, `xbot.ftp` | [files-data-network.md](./references/files-data-network.md) |
| 腾讯 / 阿里 / 百度 OCR 与 `XbotImage` | `xbot.ai.TencentAI`, `AliyunAI`, `BaiduAI`, `XbotImage` | [ai-ocr.md](./references/ai-ocr.md) |
| 手机自动化（U2 / Appium 连接、元素、手势、剪贴板、XML） | `xbot.mobile`, `u2`, `appium`, `MobileSession`, `MobileElement` | [mobile-automation.md](./references/mobile-automation.md) |
| 编码版工程规范、第三方包、Python 3.7→3.10 升级与 13 类高频报错 | `venv` / `Python包管理` / `PackageMeta.json` | [coding-mode-and-troubleshooting.md](./references/coding-mode-and-troubleshooting.md) |

### 可直接复用的完整代码模板

- 网页批量抓取 + JS 执行 + Excel / 数据表格落盘：[examples/web_scrape_and_excel.py](./examples/web_scrape_and_excel.py)
- 桌面软件自动化 + 剪贴板防输入法 + 图像兜底 + 自定义交互弹窗：[examples/win32_desktop_and_dialog.py](./examples/win32_desktop_and_dialog.py)
- FTP 下载 + ZIP 解压 + PDF/OCR 提取 + 数据库写入 + Word 报告生成：[examples/file_pipeline_pdf_ftp_db.py](./examples/file_pipeline_pdf_ftp_db.py)

---

## 三、高频坑点与官方文档勘误（必看）

以下均经官方接口文档与影刀 6.0.25 实机 `xbot` SDK 源码逐项核对，写代码时务必规避：

1. **大量参数在真实 SDK 中是 Keyword-Only（`*` 之后必须写关键字名）**
   - `win32.Window.find(selector, *, timeout=20)` / `find_all(selector, *, timeout=20)`、`web.Browser.find(selector, *, timeout=20)` / `find_by_css(..., *, timeout=20)` / `find_by_xpath(..., *, timeout=20)`：传 `timeout` 时**务必写 `timeout=10`**，不要位置传参。
   - `xbot.excel.create(*, kind='office', visible=True)`、`xbot.excel.open(file_name, *, kind='office', visible=True)`、`xbot.word.create/open`、`xbot.pdf.*(..., *, password=...)`、`xbot.xzip.zip/unzip`、`xbot.ftp.connect`、`FTPBase.download_*/upload_*`、`win32.image.*` 均含 `*`，**强烈建议对所有可选参数统一使用关键字传参**。
2. **SDK 真实拼写怪癖（不可凭直觉“纠错”）**
   - 通知框方法名是 **`xbot.app.dialog.show_notifycation(...)`**（带 `y`，不是 `show_notification`）。
   - 手机屏幕方向方法是 **`session.getoriention()`** 与 **`session.setoriention(0|1)`**（不是 `orientation`，且无下划线；同样 `switchapp`、`longpress` 无下划线）。
3. **官方网页文档示例中的已知笔误（以 SDK 真实签名为准）**
   - `xbot.pdf.merge_pdfs(paths, save_to, *, passwords=None)`：参数名是复数 **`passwords`**（文档示例误写为 `password=`）。
   - `xbot.xzip.unzip(zip_file_path, unzip_dir_path, *, password=None)`：参数名是 **`unzip_dir_path`**（文档示例误写为 `unzip_dir_pat=`）。
   - `xbot.web.Element.input(..., force_ime_ENG=False)`：参数名是 **`force_ime_ENG`**（文档误写为 `force_img_ENG`）。
   - `xbot.ai.BaiduAI`：正确路径为 `xbot.ai.BaiduAI(...)` 或 `xbot.ai.baidu.BaiduAI(...)`（文档示例误写为 `xbot.baidu.BaiduAI`）；且百度 OCR 实机参数为 `id_card(img, id_card_side='front', ...)`、`license_plate(img, multi_detect=False)`，不同于阿里云的 `side='face'`、`multi_crop=False`。
   - `xbot.excel.WorkSheet.insert_column(...)`（文档签名误写 `select_range`、示例误写 `insert`）；`paste_range()` 已弃用，应改用 **`paste_range_ex(...)`**（文档示例漏了 `_ex`）。
   - `xbot.ftp` 示例中出现 `r'D:\'`（Python 原始字符串不能以单个反斜杠结尾，会报 `SyntaxError`），目录路径应写 `'D:\\'` 或 `'D:/'`。
4. **手机 U2 / Appium 必须显式导入子模块**
   - 必须写 `from xbot.mobile import u2; session = u2.connect('emulator-5554')`；直接调用 `xbot.mobile.u2.connect(...)` 会报错。
5. **`execute_javascript` 与浏览器兼容性边界**
   - `browser.execute_javascript(code, argument=None)` 的 `code` **必须是 JS 函数形式** `function(context, args) { return ...; }`；`argument` 必须为字符串（复杂对象先 `json.dumps`，JS 内再 `JSON.parse`）。
   - `start_monitor_network()` / `get_responses()` / `stop_monitor_network()` 官方标注仅支持影刀浏览器（`'cef'`），Chrome / IE 不支持；`get_javascript_dialog_text()` 不支持 Chrome。
   - Chrome 含 PartitionKey 的 Cookie 需使用 `xbot.web.get_cookies_v2(..., partition_key=...)`。
6. **输入法、剪贴板与索引基准**
   - 中文环境下桌面/网页输入若受输入法干扰，优先使用 `element.clipboard_input(...)` 或开启 `force_ime_ENG=True`。
   - **索引基准差异**：`databook` 行号、`excel` 行号与 `get_sheet_by_index`/`active_sheet_by_index`、`word` 表格索引与 `locate_cursor_to_text` 均**从 1 开始**；而 `child_at(index)`、`select_by_index(index)`、`select_multiple_by_index(indexes)` **从 0 开始**。
7. **环境与 32/64 位限制**
   - 影刀 5.24+ 新应用默认 Python 3.10.11（旧应用默认 3.7.4）；写代码时避免已废弃的 `threading.current_thread().getName()/setName()/isDaemon()/setDaemon()` 与 `json.load(f, encoding=...)`。
   - 32 位影刀环境下 `pandas.DataFrame.to_excel` 默认 `openpyxl` 超 4 万行易 OOM 并触发 `[WinError 32]`，大表导出改用 `engine='xlsxwriter'` 或切换 64 位影刀。

---

## 四、开发与校验工作流

编写或修改任何影刀 Python 模块时，按以下 4 步闭环执行：

1. **明确自动化通道与定位策略**
   - 网页优先 `xbot.web`：已有元素库用 `browser.find('元素名')`，纯代码无元素库优先 `find_by_css` / `find_by_xpath` 或 `execute_javascript`。
   - 桌面软件用 `xbot.win32`：先 `get`/`get_by_selector`/`get_active` 拿窗口，再 `find`/`find_all` 拿控件；无 UIA 树控件（Canvas/远程桌面/自绘）再降级用 `win32.image` 或 `xbot.ai` OCR。
   - 数据处理（纯文件 Excel/PDF/ZIP/HTTP/SQL）优先权衡 `xbot.*` 与第三方库（如 `pandas`/`xlsxwriter`/`requests`），需要复用可视化页面登录态或 Office COM 宏/透视表/PDF 导出时用 `xbot.excel`/`xbot.word`/`xbot.web`。
2. **编写健壮的 RPA 代码**
   - 所有 UI 查找/等待均配置显式 `timeout=` 与 `try ... except UIAError:` 处理；
   - 操作 Excel / Word / DB / FTP / MobileSession / Screensaver 务必使用 `try ... finally:` 确保 `close()` / `unlogin()` / `screensaver.close()` 释放句柄，避免僵尸进程锁文件；
   - 长循环内用 `xbot.sleep(...)` 留出中断窗口，并用 `xbot.logging` 输出结构化阶段日志。
3. **运行静态检查与语法验证（必做）**
   使用本技能自带的检查脚本校验语法、不可见字符、Python 3.10 兼容性及影刀 API 高频陷阱：
   ```powershell
   # 使用系统 Python 3 或影刀内置 Python 3.10（按实际安装路径调整）
   python scripts/validate_rpa_module.py <目标.py路径>
   # 例：& "<ShadowBot安装目录>\python310\python.exe" "<skill目录>\scripts\validate_rpa_module.py" <目标.py路径>
   ```
   详细规则见 [scripts/validate_rpa_module.py](./scripts/validate_rpa_module.py)。
4. **交付前核对清单**
   - `validate_rpa_module.py` 返回退出码 `0`（零错误）；
   - 所有元素名/图像名/全局变量名/资源文件名已向用户列出清单，方便在影刀元素库与变量面板核对；
   - 若使用了第三方库（如 `xlsxwriter`、`requests`、`pandas`），明确列出需在影刀「Python包管理」中安装的包名与版本要求。
