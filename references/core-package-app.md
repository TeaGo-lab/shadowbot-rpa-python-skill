# 核心基础、应用数据、日志、弹窗与数据表格参考手册

覆盖官方接口文档：`package`、`xbot.logging`、`xbot.app.dialog`、`xbot.app.databook`，以及 `xbot` 顶层导出与 `xbot.errors`。

---

## 1. `xbot` 顶层接口与异常

```python
import xbot
from xbot import print, sleep
from xbot.errors import UIAError
```

- `xbot.print(*values, sep=' ', end='', file=None, flush=False)`
  - 将日志打印到影刀「运行日志」面板。
  - 注意：默认 `end=''`（不同于 Python 内置 `end='\n'`）；**请勿传入 `file` 或 `flush`**（如需标准输出请使用 `builtins.print`）。
- `xbot.sleep(secs: float)`
  - 影刀可中断休眠（秒），运行中点击停止按钮可立即响应；优先替代 `time.sleep`。
- `xbot.errors.UIAError`
  - 网页加载超时、元素查找超时、窗口激活/关闭超时等 UI 自动化异常均抛出 `UIAError`。
  - 常用判断方法：`err.is_loading_error()`、`err.is_not_found_error()`。

---

## 2. `package` 模块（当前应用数据与选择器）

导入方式：`from . import package` 及 `from .package import variables as glv`

### 2.1 选择器与全局变量

| 接口 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| 元素选择器 | `package.selector(name)` | `Selector` | 获取元素库中已捕获的网页或桌面元素选择器；多数 `find()` 也直接兼容传字符串 `name` |
| 图像选择器 | `package.image_selector(name)` | `ImageSelector` | 获取图像库中指定名称的图像元素 |
| 全局变量 | `package.variables`（常别名 `glv`） | 字典类对象 | 读写应用全局变量，如 `val = glv['变量名']` |

> **注意**：web 元素与 win 元素不可混用，否则运行时报「元素类型不匹配」。

### 2.2 `package.resources`（资源文件读写）

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_text` | `package.resources.get_text(filename, encoding='utf-8')` | `str` | 按指定编码读取资源文件文本内容 |
| `get_bytes` | `package.resources.get_bytes(filename)` | `bytes` | 读取资源文件二进制内容 |
| `copy_to` | `package.resources.copy_to(filename, dest_filename)` | `None` | 将资源文件拷贝到本地绝对路径，如 `r'D:\aaa.txt'` |
| `add_to_clipboard` | `package.resources.add_to_clipboard(filenames)` | `None` | 将资源文件添加到剪贴板；**`filenames` 必须为列表**，如 `['123.txt', '234.xml']` |

```python
from . import package

def load_resource_example():
    cfg_text = package.resources.get_text("config.json", encoding="utf-8")
    raw_bytes = package.resources.get_bytes("template.xlsx")
    package.resources.copy_to("template.xlsx", r"D:\work\out.xlsx")
    package.resources.add_to_clipboard(["a.txt", "b.xml"])
```

---

## 3. `xbot.logging`（结构化运行日志）

> `xbot.logging` 与 `xbot.app.logging` 等价。

| 方法 | 签名 | 说明 |
|---|---|---|
| `debug` | `xbot.logging.debug(text)` | 记录 Debug 调试日志 |
| `info` | `xbot.logging.info(text)` | 记录普通信息日志 |
| `warning` | `xbot.logging.warning(text)` | 记录警告日志 |
| `error` | `xbot.logging.error(text)` | 记录错误日志 |

```python
import xbot

xbot.logging.debug("开始初始化")
xbot.logging.info("成功读取 120 条订单")
xbot.logging.warning("第 5 条缺少手机号，已跳过")
xbot.logging.error("接口返回 500，准备重试")
```

---

## 4. `xbot.app.dialog`（人机交互对话框）

导入方式：`from xbot import app`（调用 `app.dialog.*`）或 `xbot.app.dialog.*`。

### 4.1 官方核心对话框方法

| 方法 | 真实 SDK 签名 | 返回值 | 关键参数说明 |
|---|---|---|---|
| `show_alert` | `show_alert(message, title='提示')` | `None` | 打开消息提示框 |
| `show_confirm` | `show_confirm(message, title='请确认')` | `bool` | 确认返回 `True`，取消返回 `False` |
| `show_message_box` | `show_message_box(title, message, button='ok', *, timeout=-1, default_button=None)` | `str` | `button` 可选 `'ok'` / `'okcancel'` / `'yesno'` / `'yesnocancel'`；`timeout=-1` 一直等待，`0` 不等待，`>0` 超时自动点 `default_button`；返回按钮结果如 `'ok'`/`'cancel'` |
| `show_custom_dialog` | `show_custom_dialog(settings, *, storage_key=None)` | `dict` | 打开多控件自定义表单对话框，详见 4.2 |
| `show_workbook_dialog` | `show_workbook_dialog(title, message)` | `str` | 打开内置数据表格弹窗供人工录入，返回 `'ok'`/`'cancel'` |
| `show_notifycation` | `show_notifycation(message, *, placement='rightbottom', level='info', timeout=3)` | `None` | **注意拼写为 `notifycation`（带 `y`）**；`placement`: `'top'`/`'bottom'`/`'rightbottom'`；`level`: `'info'`/`'warning'`/`'error'`；`timeout` 默认 3 秒 |

> **SDK 扩展弹窗（6.x 实机额外提供）**：`close_notifycation()`、`show_input_dialog(title, label, typestr, *, value=None, storage_key=None)`、`show_datetime_dialog(...)`、`show_select_dialog(...)`、`show_select_file_dialog(title, *, folder=None, filter=..., is_multi=False, is_checked_exists=False)`、`show_select_folder_dialog(title, *, folder=None)`。

### 4.2 `show_custom_dialog(settings)` 配置结构

```python
from xbot import app

res = app.dialog.show_custom_dialog({
    "dialog_title": "任务参数配置",
    "default_btn": "确定",        # 超时默认点击按钮
    "use_wait_timeout": True,    # 是否启用超时自动点击
    "timeout": 10,               # 秒：-1 一直等待，0 不等待，>0 自动点击
    "settings": {
        "editors": [
            {"type": "TextBox", "label": "关键词", "nullText": "请输入", "value": "影刀"},
            {"type": "Password", "label": "密码", "nullText": None, "value": ""},
            {"type": "TextArea", "label": "备注", "nullText": "多行文本", "value": None},
            {"type": "CheckBox", "label": "仅导出异常", "value": True},
            {"type": "Date", "label": "开始日期", "value": "2026/01/01"},
            {"type": "File", "label": "选择文件", "nullText": "请选择", "kind": "OpenFile"},
            {
                "type": "Select",
                "label": "环境",
                "value": "prod",
                "options": [
                    {"display": "测试环境", "value": "test"},
                    {"display": "生产环境", "value": "prod"},
                ],
            },
        ]
    },
})
```

#### 支持的 13 种 `editors[].type` 控件

| `type` | 含义 | 特殊字段 |
|---|---|---|
| `TextBox` | 单行输入框 | `label`, `nullText`, `value` |
| `Number` | 数字框 | `label`, `value` |
| `Password` | 密码框 | `label`, `nullText`, `value` |
| `TextArea` | 多行文本域 | `label`, `nullText`, `value` |
| `Label` | 文本标签 | `label`, `value` |
| `CheckBox` | 复选框 | `label`, `value` (`bool`) |
| `Select` | 单选下拉框 | `options`: `[{'display': '显示名', 'value': '值'}]` |
| `MultiSelect` | 多选下拉框 | `options` |
| `Date` | 日期选择器 | `value`（如 `'2026/04/18'`） |
| `File` | 文件/文件夹选择器 | `kind`: `'OpenFile'`（选文件）/ `'SaveFile'`（保存文件）/ `'SelectFolder'`（选文件夹） |
| `List` | 列表 | `options` |
| `MultiList` | 多选列表 | `options` |
| `DataGrid` | 数据表格 | 表格配置 |

---

## 5. `xbot.app.databook`（影刀内置数据表格）

> **索引基准**：行号 `row_num` **从 1 开始**，列名 `col_name` **从 `'A'` 开始**。

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_row` | `app.databook.get_row(row_num)` | `List[str]` | 读取指定行内容（从 1 开始） |
| `set_row` | `app.databook.set_row(row_num, values, begin_column_name='A')` | `None` | 写入指定行；`values` 为列表 |
| `append_row` | `app.databook.append_row(values, begin_column_name='A')` | `None` | 在末尾追加一行 |
| `insert_row` | `app.databook.insert_row(row_num, values, begin_column_name='A')` | `None` | 在 `row_num` 处插入一行 |
| `remove_row` | `app.databook.remove_row(row_num)` | `None` | 删除指定行（6.x SDK 也支持行号列表） |
| `get_cell` | `app.databook.get_cell(row_num, col_name)` | `str` | 读取单元格，如 `get_cell(2, 'B')` |
| `set_cell` | `app.databook.set_cell(row_num, col_name, value)` | `None` | 写入单元格 |
| `set_column` | `app.databook.set_column(col_name, values, begin_row_num=1)` | `None` | 向指定列写入列表数据 |
| `get_range` | `app.databook.get_range(area_begin_row_num, area_begin_column_name, area_end_row_num, area_end_column_name)` | `List[Tuple]` | 读取矩形区域二维数据，如 `get_range(1, 'A', 3, 'F')` |
| `set_range` | `app.databook.set_range(row_num, col_name, values)` | `None` | 写入二维列表到指定起始区域 |
| `get_row_count` | `app.databook.get_row_count()` | `int` | 获取已写入数据的总行数 |
| `clear` | `app.databook.clear()` | `None` | 清空整个数据表格 |

> **6.x SDK 额外方法**：`get_column(col_name, begin_row_num=1)`、`remove_column(remove_column_index)`、`append_column(values, begin_row_num=1)`、`insert_column(col_name, values, begin_row_num=1)`、`get_column_count()`、`import_data(file_path, sheet_name, import_header)`、`export_data(file_path, export_header)`、`get_column_desc_by_name` / `set_column_desc_by_name` / `get_column_name_by_desc`。
