# 影刀编码版工程规范、引擎升级与高频排障手册

基于影刀官方文档「专题文档 / 影刀编码版」、「自定义指令编码版」、「Python 引擎升级介绍」及「Python编码版常见问题」13 类典型场景整理。

---

## 1. 四种 Python 集成方式与选型

| 方式 | 入口 / 语法 | 适用场景 | 变量传递方式 |
|---|---|---|---|
| **纯 Python 模块作为主/子流程** | `def main(args):` | 复杂逻辑、循环计算、混合 API/UI 自动化 | 流程输入/输出通过 `args['参数名']` 字典读写；全局变量用 `from .package import variables as glv` -> `glv['名']` |
| **可视化流程「调用模块」调自定义函数** | `def calc(a, b=1): return x, y` | 将清洗、正则、加解密、HTTP 请求封装给低代码同事复用 | 可视化面板自动识别函数形参（含默认值）与返回值（多返回值对应元组） |
| **「插入代码段(Python)」指令** | 直接写语句块 | 2~10 行轻逻辑（列表推导、字典变换） | 代码段内赋值的变量后续流程需点亮 Python 模式手动填变量名；5.26 前打印日志须 `from xbot import print` |
| **复用本地外部 `.py` 脚本** | 放入应用「资源文件」后 `from .resources.foo import bar` | 复用团队通用纯 Python 工具库而不手工复制代码 | 按普通 Python 函数传参与返回 |

### 1.1 同应用跨模块导入与自定义指令调用

```python
# 1) 同应用内导入其他 Python 模块（必须相对导入）
from . import func_tools

# 2) 调用外部扩展/自定义指令集（必须用「指令集编码」而非中文名）
import xbot_extensions

def main(args):
    # 调用 Python 模块实现的自定义指令
    browser = xbot.web.get_active("cef")
    sel = package.selector("商品标题")
    texts = xbot_extensions.python_sdk_test.python_test.get_web_element_text_list(browser, sel)

    # 调用可视化流程实现的自定义指令（必须引用到具体流程名如 .main）
    page = xbot_extensions.shadowbot_tmall_login.main("cef", "user", "pwd")
```

---

## 2. Python 虚拟环境与第三方包管理

1. **每个应用独立 `venv`**：在「流程」面板右上角「更多 -> Python包管理」安装第三方库（支持指定版本，如 `lxml==4.9.2`）；新建应用需重新配置依赖。
2. **禁止随意勾选升级 `pip`（5.13 等版本）**：若因勾选升级 `pip` 导致安装卡断，取消勾选 -> 右键主流程「打开文件所在位置」 -> 退回应用列表 -> 删除上一级 `venv` 文件夹 -> 重进应用重装依赖。
3. **内置包不在引用列表展示**：部分随影刀内置的包安装后不会显示在外部依赖列表，属正常现象。

---

## 3. Python 引擎升级（3.7.4 → 3.10.11）与兼容性清单

- **版本界线**：Windows 影刀 **5.24+**（Mac / 信创 **1.13.0+**）新建应用默认 Python **3.10.11**；旧应用默认 **3.7.4**，可在流程区右上角 `···` 手动升级。
- **操作系统要求**：5.24+ 不再支持 Windows 10 以下系统（Win7/Win8/Win8.1/Server 2008/Server 2012 须停留在 5.23）。
- **紧急回退方法**：右键打开应用本地文件夹 -> 删除 `PackageMeta.json` -> 重启应用。

### 3.1 升级到 Python 3.10 必改语法与库版本

| 不兼容写法（3.7 旧代码） | Python 3.10 正确写法 |
|---|---|
| `threading.current_thread().setName("Main")` | `threading.current_thread().name = "Main"` |
| `threading.current_thread().getName()` | `threading.current_thread().name` |
| `threading.current_thread().isDaemon()` | `threading.current_thread().daemon` |
| `threading.current_thread().setDaemon(True)` | `threading.current_thread().daemon = True` |
| `json.load(f, encoding='utf-8')` | `json.load(f)`（打开文件时指定 `open(..., encoding='utf-8')`） |

| 3.10 不兼容旧依赖 | 升级目标版本 |
|---|---|
| `lxml==4.6.3` | `lxml>=4.6.4`（3.7 环境下若报 `lxml.html.clean` 缺失，安装 `lxml==4.9.2` 或 `lxml_html_clean`） |
| `pyyaml==5.4.1` | `pyyaml>=6.0.2` |
| `wrapt==1.12.1` | `wrapt>=1.16.0` |

- **3.7 环境下 `ImportError: cannot import name 'TypedDict' from 'typing'`**：`TypedDict` 为 Python 3.8+ 引入，须升级应用引擎到 3.10，或将触发该导入的第三方库降级至支持 3.7 的历史版本（如 `fake-useragent==1.5.1`）。

---

## 4. 编码版高频故障速查表（13 类官方问题汇总）

| 报错 / 现象 | 根因 | 标准解决方案 |
|---|---|---|
| 新建/编辑 Python 模块一直转圈 | ① 本机装了高版本 `jedi`；② 终端加密软件锁文件；③ 防火墙拦截 `localhost`/`127.0.0.1` 导致连不上 `pyls` | ① 降级/删除冲突 `jedi` 目录；② 同步云端后删本地应用目录重下；③ 放通 `127.0.0.1` 并执行 `ipconfig /flushdns` 与 `netsh winsock reset` |
| `SyntaxError: invalid character in identifier` 且「调用模块」看不到函数 | 复制粘贴代码带入零宽空格、全角空格等不可见字符 | 经纯文本清除不可见字符，或运行本技能 `validate_rpa_module.py` 自动定位行号与码点 |
| `error: Microsoft Visual C++ 14.0 is required` | 安装需本地编译 wheel 的包（如 `PyQt5-sip`）缺少 C++ 编译工具链 | 安装 Microsoft Visual C++ Build Tools，或优先选择带预编译 wheel 的版本 |
| `ImportError: DLL load failed: 找不到指定的模块`（`opencv`/`ddddocr`/`onnxruntime`/`tensorflow`） | ① 缺 VC++ 运行库；② Windows Server 缺「媒体基础服务（Media Foundation）」 | ① 同时安装最新版 VC++ Redistributable（x86 + x64）并重启；② Server 系统在「服务器管理器 -> 添加角色和功能 -> 功能」安装媒体基础服务并重启 |
| `pandas.to_excel` 写超 4 万行报 `Out Of Memory` 或 `PermissionError: [WinError 32]`（`Temp\openpyxl.*`） | 32 位影刀内置 32 位 Python 内存上限不足，openpyxl 写大表需 4GB+ 内存崩溃后锁住临时文件 | ① 安装 `xlsxwriter` 并改写 `df.to_excel(path, index=False, engine='xlsxwriter')`；② 改用 **64 位影刀**（切换后删旧本地应用目录从云端重新拉取以重建 64 位 `venv`） |
| `winreg` 读注册表与本地 IDE 结果不一致 | 32 位影刀默认访问 32 位注册表视图（WOW64） | 显式传 `winreg.KEY_READ \| winreg.KEY_WOW64_64KEY`（或 `KEY_WOW64_32KEY`），或改用 64 位影刀 |
| `No module named 'Crypto'`（已装 `pycryptodome`） | 依赖目录名小写 `crypto` 引起大小写冲突 | 打开应用本地文件夹 `venv/Lib/site-packages/` 将 `crypto` 文件夹改名为 `Crypto` |
| `dmPython` 报 DLL 加载失败或找不到达梦目录 | 未配 `DM_HOME` / `dpi` 路径，或 32/64 位不匹配 | 将达梦 `drivers\dpi` 加入系统 `PATH`，并保证影刀位数与 DPI 一致 |
| `pillow-heif` 报错 | 32 位影刀不支持 | 升级为 64 位影刀并重建应用 `venv` |
| `pymongo` 最新版安装时设计器卡死（5.14） | 新版包元信息过大导致 UI 卡死 | 降级安装稳定历史版本（如 `pymongo==3.12.0`） |
