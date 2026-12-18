# Excel & Word 自动化参考手册（`xbot.excel` / `xbot.word`）

覆盖官方接口文档：`xbot.excel`、`xbot.excel.WorkBook`、`xbot.excel.WorkSheet`、`xbot.word`、`xbot.word.Document`、`xbot.word.Selection`。

> **通用铁律**：
> 1. 行号 `row_num`、Sheet 索引 `index`、Word 表格索引均**从 1 开始**；列名从 `'A'` 开始。
> 2. 打开 Excel / Word 后务必在 `try ... finally:` 中调用 `workbook.close()` / `document.close()`，避免后台残留 `EXCEL.EXE` / `WINWORD.EXE` 锁死文件。
> 3. `xbot.excel.create/open` 与 `xbot.word.create/open` 的 `kind`、`visible` 在 SDK 中均为 **keyword-only**，请务必写 `kind='auto_check', visible=True`。

---

## 1. `xbot.excel`（Excel 入口）

导入方式：`from xbot import excel`

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `create` | `excel.create(*, kind='office', visible=True, original_file='')` | `WorkBook` | `kind`: `'office'` / `'wps'` / `'openpyxl'` / `'auto_check'`（优先 Office，若均未安装抛 `ValueError`）；`visible` 仅对 office/wps 有效 |
| `open` | `excel.open(file_name, *, kind='office', visible=True, password='', write_password='', ignore_formula=False, update_links=False)` | `WorkBook` | 打开本地 Excel 文件（6.x 支持读写密码与公式忽略参数） |
| `get_active_workbook` | `excel.get_active_workbook(kind='auto_check')`（6.x 无参亦可） | `WorkBook` | 获取当前激活的 Excel 工作簿 |

> **选型提示**：不依赖宏/透视表/复杂样式且大数据量（>1 万行）纯读写时，可直接用 `kind='openpyxl'` 或 `pandas + xlsxwriter`；需要执行 VBA 宏、透视表、导出 PDF 或复用已打开窗口时用 `kind='auto_check'` / `'office'` / `'wps'`。

---

## 2. `xbot.excel.WorkBook`（工作簿对象）

### 2.1 Sheet 管理与保存关闭

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_active_sheet` | `wb.get_active_sheet()` | `WorkSheet` | 获取当前激活 Sheet |
| `get_sheet_by_index` | `wb.get_sheet_by_index(index)` | `WorkSheet` | 按索引获取（**从 1 开始**） |
| `get_sheet_by_name` | `wb.get_sheet_by_name(name)` | `WorkSheet` | 按名称获取 |
| `get_all_sheets` | `wb.get_all_sheets()` | `List[WorkSheet]` | 获取全部 Sheet 对象（官方标题曾误拼 `get_all_sheetsZ`） |
| `create_sheet` | `wb.create_sheet(name, create_way)` | `WorkSheet` | `create_way`: `'first'`（首位）/ `'last'`（末位） |
| `active_sheet_by_index` | `wb.active_sheet_by_index(index)` | `None` | 按索引激活（**从 1 开始**） |
| `active_sheet_by_name` | `wb.active_sheet_by_name(name)` | `None` | 按名称激活 |
| `rename_sheet` | `wb.rename_sheet(name, new_name)` | `None` | 重命名 Sheet |
| `copy_sheet` | `wb.copy_sheet(name, new_name)` | `None` | 工作簿内拷贝 Sheet（6.x 第三参 `is_cover`） |
| `copy_sheet_to_workbook` | `wb.copy_sheet_to_workbook(name, workbook, new_name)` | `None` | 跨工作簿拷贝；`workbook` 为目标 `WorkBook` 对象 |
| `delete_sheet` | `wb.delete_sheet(name)` | `None` | 删除指定 Sheet |
| `get_selected_range` | `wb.get_selected_range()` | `Tuple` | 返回 `(起始行号, 起始列名, 结束行号, 结束列名)` |
| `save` / `save_as` | `wb.save()` / `wb.save_as(filename)` | `None` | 保存 / 另存为 |
| `close` | `wb.close()` | `None` | 关闭工作簿 |

### 2.2 宏、数据刷新、透视表与导出 PDF

| 方法 | 签名 | 说明 |
|---|---|---|
| `execute_macro` | `wb.execute_macro(macro)` | 执行指定名称的 VBA 宏 |
| `refresh_data` | `wb.refresh_data()` | 刷新工作簿外部数据与透视表连接 |
| `create_pivot_table` | `wb.create_pivot_table(setting, source, sheet_name=None, pivot_name=None)` | `setting` 为通过影刀 Excel 拾取工具导出的 JSON 字符串；`source` 如 `'Sheet1!$C$1:$E$4'` |
| `refresh_pivot_table` | `wb.refresh_pivot_table(name_or_index, sheet_name=None, refresh_all=False)` | `name_or_index`: 透视表名称或 1-based 位置字符串如 `'1'`；`sheet_name=None` 为当前激活页 |
| `filter_pivot_table` | `wb.filter_pivot_table(sheet_name, name_or_index, field_name, select_type, filter_value_list)` | `select_type`: `'all'` / `'none'` / `'partial'`；`filter_value_list`: 如 `['经理', '文员']` |
| `export_to_pdf` | `wb.export_to_pdf(pdf_name, sheet_name=None, all_sheets=False, override=True)` | 导出 PDF；`sheet_name=None` 导当前激活页，`all_sheets=True` 导全部 Sheet |

---

## 3. `xbot.excel.WorkSheet`（工作表对象）

### 3.1 读写单元格、行、列与区域

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_cell` | `ws.get_cell(row_num, col_name, *, using_text=False)` | `Any` | 读取单元格（6.x `using_text=True` 读取显示文本而非原始值） |
| `get_row` | `ws.get_row(row_num, *, using_text=False, using_text_cols=[])` | `List[Any]` | 读取整行 |
| `get_column` | `ws.get_column(col_name, *, using_text=False)` | `List[Any]` | 读取整列 |
| `get_range` | `ws.get_range(begin_row_num, begin_column_name, end_row_num, end_column_name, *, using_text=False, using_text_cols=[])` | `List[Tuple]` | 读取矩形区域二维数据 |
| `set_cell` | `ws.set_cell(row_num, col_name, value)` | `None` | 写入单个单元格 |
| `set_row` | `ws.set_row(row_num, values, begin_column_name='A')` | `None` | 写入一行（`values` 为列表） |
| `set_column` | `ws.set_column(col_name, values, begin_row_num=1)` | `None` | 写入一列（`values` 为列表） |
| `set_range` | `ws.set_range(row_num, col_name, values)` | `None` | 批量写入二维数组（大范围写入时优先使用，比循环 `set_cell` 快几十倍） |
| `append_row` | `ws.append_row(values, begin_column_name='A')` | `None` | 在表尾追加一行 |
| `insert_row` | `ws.insert_row(row_num, values, begin_column_name='A')` | `None` | 在第 `row_num` 行插入一行 |
| `insert_column` | `ws.insert_column(column_name, values, begin_row_index=1)` | `None` | 插入列（注意官方页面签名误写 `select_range`、示例误写 `insert`） |
| `remove_row` / `remove_column` | `ws.remove_row(row_num)` / `ws.remove_column(column_name)` | `None` | 删除指定行 / 删除指定列 |
| `clear` / `clear_range` | `ws.clear()` / `ws.clear_range(begin_row_num, begin_column_name, end_row_num, end_column_name, target='all')` | `None` | 清空整表 / 清空指定区域 |

### 3.2 行列统计、空闲位置、选中、隐藏与选择性粘贴

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_name` | `ws.get_name()` | `str` | 工作表名称 |
| `get_row_count` / `get_column_count` | `ws.get_row_count()` / `ws.get_column_count()` | `int` | 已使用总行数 / 总列数 |
| `get_first_free_row` | `ws.get_first_free_row()` | `int` | 第一个可用行号 |
| `get_first_free_row_on_column` | `ws.get_first_free_row_on_column(column_name)` | `int` | 指定列上的第一个可用行号 |
| `get_first_free_column` | `ws.get_first_free_column()` | `str` | 第一个可用列名 |
| `get_first_free_column_on_row` | `ws.get_first_free_column_on_row(row_num)` | `str` | 指定行上的第一个可用列名 |
| `select_range` | `ws.select_range(begin_row_num, begin_column_name, end_row_num, end_column_name)` | `None` | 选中矩形区域 |
| `set_row_hidden` | `ws.set_row_hidden(row_num, hidden=False)` | `None` | **`row_num` 为行号列表**如 `[1, 2, 3]`；`hidden=True` 隐藏 |
| `set_column_hidden` | `ws.set_column_hidden(column_name, hidden=False)` | `None` | **`column_name` 为列名列表**如 `['A', 'B', 'C']`；`hidden=True` 隐藏 |
| `copy_range` | `ws.copy_range(begin_row_num, begin_column_name, end_row_num, end_column_name)` | `None` | 复制区域到剪贴板 |
| `paste_range_ex` | `ws.paste_range_ex(row_num, column_name, paste_type=-4104, paste_special_operation=-4142, skip_blanks=False, transpose=False)` | `None` | 选择性粘贴（**替代已弃用的 `paste_range`**） |

#### `paste_range_ex` 常量对照表

| `paste_type` 含义 | 常量值 | `paste_special_operation` 含义 | 常量值 |
|---|---:|---|---:|
| 全部（All） | `-4104` | 无运算（None） | `-4142` |
| 公式（Formulas） | `-4123` | 加（Add） | `2` |
| 数值（Values） | `-4163` | 减（Subtract） | `3` |
| 格式（Formats） | `-4122` | 乘（Multiply） | `4` |
| 批注（Comments） | `-4144` | 除（Divide） | `5` |
| 有效性验证 | `6` | | |
| 边框除外 | `7` | | |
| 列宽 | `8` | | |
| 公式和数字格式 | `11` | | |
| 值和数字格式 | `12` | | |
| 所有使用源主题的单元 | `13` | | |

---

## 4. `xbot.word`（Word 入口）

导入方式：`from xbot import word`

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `create` | `word.create(*, kind='office', visible=True, original_file='')` | `Document` | `kind`: `'office'` / `'wps'` / `'auto_check'`（无 Office/WPS 抛 `ValueError`） |
| `open` | `word.open(file_name, *, kind='office', visible=True, open_password='', edit_password='')` | `Document` | 打开 Word 文档，支持打开密码与编辑密码 |

---

## 5. `xbot.word.Document`（Word 文档对象）

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `save` / `save_as` / `close` | `doc.save()` / `doc.save_as(filename)` / `doc.close()` | `None` | 保存 / 另存为 / 关闭 |
| `get_selection` | `doc.get_selection()` | `Selection` | 获取当前光标/选区对象 |
| `export_to_pdf` | `doc.export_to_pdf(pdf_name, export_range=0, page_from=0, page_to=0, overwrite=True)` | `None` | `export_range`: `0` 全部页面、`1` 当前选择区域、`2` 当前页面、`3` 指定页范围（配合 `page_from`/`page_to`） |
| `insert_hyperlink` | `doc.insert_hyperlink(text, hyperlink_url, newline=False)` | `None` | 插入超链接；`newline=True` 插入前先换行 |
| `insert_table` | `doc.insert_table(table_data, table_data_format, grid=True, newline=False)` | `None` | `table_data` 为二维列表；`table_data_format` 为 JSON 格式字符串（见下例）；`grid` 是否显示边框 |
| `read_table_from_document` | `doc.read_table_from_document(find_way, table_index, table_content)` | `List[List]` | `find_way`: `'index'`（按 1-based 序号 `table_index`）或 `'content'`（按包含内容 `table_content`）；注意 3 参签名（按序号查时第 3 参传 `''` 或 `None` 更稳妥） |
| `locate_cursor_to_bookmark` | `doc.locate_cursor_to_bookmark(bookmark_name, bookmark_cursor_position='after_bookmark')` | `None` | 定位光标到书签；位置可选 `'before_bookmark'` / `'after_bookmark'` |

---

## 6. `xbot.word.Selection`（Word 选区与光标对象）

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `read_text` | `sel.read_text()` | `str` | 读取当前选区文本 |
| `write_text` | `sel.write_text(text, text_format, newline=False)` | `None` | 在光标处写入文本；`text_format` 为字体样式 JSON 字符串（见下例） |
| `insert_newline` | `sel.insert_newline()` | `None` | 插入换行符 |
| `insert_picture` | `sel.insert_picture(image_source, image_path, image_scale, newline=False)` | `None` | `image_source`: `'file'`（本地文件）或 `'clipboard'`（剪贴板图片）；`image_scale` 为缩放百分比（如 `100`） |
| `replace_text` | `sel.replace_text(search_text, replace_text, replace_all=True, case_sensitive=False)` | `int` | 替换文本并返回替换次数 |
| `move_cursor` | `sel.move_cursor(move_direction, move_count, press_shift=False)` | `None` | `move_direction`: `'move_left'`/`'move_right'`/`'move_up'`/`'move_down'`；`press_shift=True` 选中移动路径文本 |
| `locate_cursor_to_document` | `sel.locate_cursor_to_document(document_cursor_position='end_document')` | `None` | 定位光标到 `'begin_document'`（文档开头）或 `'end_document'`（文档结尾） |
| `locate_cursor_to_text` | `sel.locate_cursor_to_text(text_content, text_index=1, text_cursor_position='after_text', from_start=True)` | `None` | 定位到第 `text_index` 次出现的 `text_content` 的 `'before_text'` 或 `'after_text'` |

### Word 样式 JSON 格式模板

```python
import json

TEXT_FORMAT = json.dumps({
    "font": {
        "name": "宋体",
        "size": 11,
        "color": 0,
        "subscript": False,
        "superscript": False,
        "bold": False,
        "italic": False,
    }
}, ensure_ascii=False)

TABLE_FORMAT = json.dumps({
    "font": {
        "name": "宋体",
        "style": "常规",
        "size": 11,
        "color": 0,
        "strikethrough": False,
        "subscript": False,
        "superscript": False,
        "bold": False,
        "italic": False,
    },
    "alignment": {"horizontalAlignment": 1, "verticalAlignment": 1},
}, ensure_ascii=False)
```
