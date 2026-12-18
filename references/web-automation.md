# 网页自动化参考手册（`xbot.web`）

覆盖官方接口文档：`xbot.web`、`xbot.web.Browser`、`xbot.web.Element`，并与影刀 6.0.25 SDK 核对关键字参数与兼容性细节。

---

## 1. 浏览器 `mode` 取值表

以下 `mode` 参数适用于 `xbot.web` 全部入口函数：

| `mode` 值 | 对应浏览器 | 备注 |
|---|---|---|
| `'cef'` | 影刀内置浏览器（默认值） | 唯一支持网络请求监听（`start_monitor_network`/`get_responses`）的官方模式 |
| `'chrome'` | Google Chrome | 需安装影刀扩展插件；不支持 `get_javascript_dialog_text` 与官方抓包接口 |
| `'edge'` | Microsoft Edge | 需安装影刀扩展插件 |
| `'ie'` | Internet Explorer | 老旧系统 / IE 控件场景 |
| `'360se'` | 360 安全浏览器 | 需安装插件 |
| `'firefox'` | Mozilla Firefox | Cookie v2 / set_cookie / remove_cookie 等支持 |
| 自定义 `ProductName` | 自定义浏览器 / 指纹浏览器 | 填写 `%localappdata%\shadowbot\ChromiumBrowser.config` 中的 `ProductName` |

---

## 2. `xbot.web` 模块级方法

导入方式：`from xbot import web` 或 `import xbot`。

### 2.1 打开、获取与关闭网页

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `create` | `web.create(url, mode='cef', *, load_timeout=20, stop_if_timeout=False, silent_running=False, executable_path=None, arguments=None)` | `WebBrowser` | 打开新网页；`silent_running=True` 不抢占键鼠；加载超时抛 `UIAError` |
| `get` | `web.get(title=None, url=None, mode='cef', *, load_timeout=20, use_wildcard=False, stop_if_timeout=False, open_page=False, page_url=None, silent_running=False)` | `WebBrowser` | 按标题或网址匹配已打开页面；`use_wildcard=False` 为模糊匹配，`True` 为通配符（匹配多个时返回最新打开的）；`open_page=True` 匹配不到时自动打开 `page_url` |
| `get_active` | `web.get_active(mode='cef', *, load_timeout=20, stop_if_timeout=False, silent_running=False)` | `WebBrowser` | 获取当前激活标签页 |
| `get_all` | `web.get_all(mode='cef', *, title=None, url=None, use_wildcard=False, silent_running=False)` | `List[WebBrowser]` | 获取符合条件的全部已打开网页对象 |
| `close_all` | `web.close_all(mode='cef', *, task_kill=False, ignore_beforeunload=False)` | `None` | 关闭该类型浏览器的全部网页；`task_kill=True` 强杀进程 |

### 2.2 Cookie 操作

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_cookies` | `web.get_cookies(url, mode='cef', *, name=None, domain=None, path=None, secure=None, session=None)` | `List[dict]` | **注意**：不同版本首参次序存在差异（文档写 `(mode='cef', url=None, ...)`，6.0.25 SDK 为 `(url, mode='cef', ...)`），**建议统一用关键字传参或使用 `get_cookies_v2` / `browser.get_cookies()`** |
| `get_cookies_v2` | `web.get_cookies_v2(mode='cef', *, name=None, url=None, domain=None, path=None, partition_key=None, secure=None, session=None)` | `List[dict]` | 支持 Chrome `PartitionKey`（若 Cookie 含 PartitionKey 必须传 `partition_key` 才能读到）；IE 下 `url` 不可为空且忽略 `secure`/`session` |
| `set_cookie` | `web.set_cookie(url, mode='cef', *, name=None, value=None, sessionCookie=True, expires=100, domain=None, path=None, httpOnly=False, secure=False)` | `None` | `url` 与 `name` 必填；`sessionCookie=False` 时为持久化 Cookie，`expires` 为有效时长（秒）；注意驼峰参数名 `sessionCookie`、`httpOnly` |
| `remove_cookie` | `web.remove_cookie(url, name, mode='cef')` | `None` | 删除指定 `url` 和 `name` 的 Cookie |

### 2.3 浏览器上传 / 下载系统对话框

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `handle_save_dialog` | `web.handle_save_dialog(file_folder, dialog_result='ok', mode='cef', *, file_name=None, overwrite=True, wait_complete=False, wait_complete_timeout=300, simulative=False, clipboard_input=True, wait_appear_timeout=20, force_ime_ENG=False, send_key_delay=50, focus_timeout=1000)` | `str` / `None` | 处理浏览器「另存为」下载弹窗；`dialog_result`: `'ok'` / `'cancel'`；`file_name=None` 自动生成不重名文件 |
| `handle_upload_dialog` | `web.handle_upload_dialog(filenames, dialog_result='ok', mode='cef', *, simulative=False, clipboard_input=True, wait_appear_timeout=20, force_ime_ENG=False, send_key_delay=50, focus_timeout=1000)` | `None` | 处理浏览器「打开」上传文件弹窗（点击上传按钮触发系统弹窗后调用） |

---

## 3. `xbot.web.Browser`（网页对象）

### 3.1 页面信息、导航与生命周期

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_url` | `browser.get_url()` | `str` | 获取当前网址 |
| `get_title` | `browser.get_title()` | `str` | 获取当前网页标题 |
| `get_text` | `browser.get_text()` | `str` | 获取网页纯文本 |
| `get_html` | `browser.get_html()` | `str` | 获取网页完整 HTML 源码 |
| `activate` | `browser.activate()` | `None` | 激活该网页窗口与标签页 |
| `navigate` | `browser.navigate(url, *, load_timeout=20)` | `None` | 跳转到新网址；超时抛 `UIAError` |
| `go_back` | `browser.go_back(*, load_timeout=20)` | `None` | 网页后退 |
| `go_forward` | `browser.go_forward(*, load_timeout=20)` | `None` | 网页前进 |
| `reload` | `browser.reload(ignore_cache=False, *, load_timeout=20)` | `None` | 刷新网页；`ignore_cache=True` 忽略缓存强刷 |
| `stop_load` | `browser.stop_load()` | `None` | 停止加载 |
| `is_load_completed` | `browser.is_load_completed()` | `bool` | 判断网页是否加载完成 |
| `wait_load_completed` | `browser.wait_load_completed(timeout=20)` | `None` | 等待网页加载完成 |
| `close` | `browser.close(*, ignore_beforeunload=False)` | `None` | 关闭当前标签页 |

### 3.2 元素定位、等待与批量表格抓取

> **重要**：`find*` / `find_all*` 的 `timeout` 在 SDK 中为 **keyword-only**，请始终写 `timeout=10`。元素超时未找到抛 `UIAError`。

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `find` | `browser.find(selector, *, timeout=20)` | `WebElement` | 用元素库名称 (`str`) 或 `package.selector(...)` 定位首个匹配元素 |
| `find_all` | `browser.find_all(selector, *, timeout=20)` | `List[WebElement]` | 查找全部相似元素 |
| `find_by_css` | `browser.find_by_css(css_selector, *, timeout=20)` | `WebElement` | **纯代码定位**：按 CSS 选择器查找首个元素，如 `'#su'` |
| `find_all_by_css` | `browser.find_all_by_css(css_selector, *, timeout=20)` | `List[WebElement]` | 按 CSS 选择器查找全部匹配元素 |
| `find_by_xpath` | `browser.find_by_xpath(xpath_selector, *, timeout=20)` | `WebElement` | **纯代码定位**：按 XPath 查找首个元素，如 `'//*[@id="su"]'` |
| `find_all_by_xpath` | `browser.find_all_by_xpath(xpath_selector, *, timeout=20)` | `List[WebElement]` | 按 XPath 查找全部匹配元素 |
| `wait_appear` | `browser.wait_appear(selector_or_element, timeout=20)` | `bool` | 等待元素出现（不抛异常，返回布尔） |
| `wait_disappear` | `browser.wait_disappear(selector_or_element, timeout=20)` | `bool` | 等待元素消失 |
| `is_element_displayed` | `browser.is_element_displayed(selector)` | `bool` | 判断元素对用户是否可见 |
| `extract_table` | `browser.extract_table(table_selector, *, exclude_thead=False, timeout=20)` | `List[List[str]]` | 抓取元素库中配置的数据表格；多页抓取时设置 `exclude_thead=True` 可仅保留首页表头 |

### 3.3 执行 JavaScript、滚动、JS 弹窗与网络监听

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `execute_javascript` | `browser.execute_javascript(code, argument=None, execution_world='ISOLATED')` | `Any` | `code` **必须为函数** `function(context, args) { ... }`；`argument` 必须为 `str`（复杂参数用 `json.dumps` 传入） |
| `scroll_to` | `browser.scroll_to(*, location='bottom', behavior='instant', top=0, left=0)` | `None` | `location`: `'bottom'` / `'top'` / `'point'`；`behavior`: `'instant'` / `'smooth'`；`'point'` 时使用 `top`/`left` |
| `handle_javascript_dialog` | `browser.handle_javascript_dialog(dialog_result='ok', *, text=None, wait_appear_timeout=20)` | `None` | 处理网页 `alert`/`confirm`/`prompt` 弹窗；`dialog_result`: `'ok'`/`'cancel'`；`text` 用于 `prompt` 输入 |
| `get_javascript_dialog_text` | `browser.get_javascript_dialog_text(*, wait_appear_timeout=20)` | `str` | 获取网页 JS 弹窗文本（**Chrome 不支持**） |
| `start_monitor_network` | `browser.start_monitor_network(*, url='', use_wildcard=False, resource_type='All')` | `None` | 开始监听网页网络请求（**仅 `'cef'` 影刀浏览器支持，Chrome/IE 不支持**） |
| `get_responses` | `browser.get_responses(*, url='', use_wildcard=False, resource_type='All')` | `List[dict]` | 获取已捕获的请求响应；`resource_type` 可选：`All`, `XHR`, `Fetch`, `Script`, `Style sheet`, `Image`, `Media`, `Font`, `Document`, `WebSocket`, `Manifest`, `TextTrack`, `EventSource`, `Other` |
| `stop_monitor_network` | `browser.stop_monitor_network()` | `None` | 停止监听网页请求（务必放在 `finally` 中释放） |

> **6.x SDK 额外能力**：`browser.screenshot(folder_path, *, file_name=None, full_size=True, ...)`、`browser.screenshot_to_clipboard(...)`、`browser.get_cookies(...)`、`browser.set_cookie(...)`、`browser.http_request(url, *, method='GET', headers=None, body=None, save_filename=None, ...)`（复用浏览器登录态直接发请求）。

```python
import json
from xbot import web

def eval_js_example(browser):
    payload = json.dumps({"min_price": 100}, ensure_ascii=False)
    js = """
    function (context, args) {
        const cfg = JSON.parse(args);
        const rows = Array.from(document.querySelectorAll('table tbody tr'));
        return rows.map(tr => Array.from(tr.cells).map(td => td.innerText.trim()));
    }
    """
    return browser.execute_javascript(js, payload)
```

---

## 4. `xbot.web.Element`（网页元素对象）

### 4.1 锚点元组 `anchor` 规范

`click`、`dblclick`、`input`、`clipboard_input`、`hover`、`drag_to` 均支持 `anchor=(sudoku_part, offset_x, offset_y)`：
- `sudoku_part` 可选：`'topLeft'`, `'topCenter'`, `'topRight'`, `'middleLeft'`, `'middleCenter'`, `'middleRight'`, `'bottomLeft'`, `'bottomCenter'`, `'bottomRight'`, `'random'`（其中 `'random'` 用于随机点击防风控）。
- `anchor=None` 表示点击元素中心且偏移量为 `(0, 0)`。

### 4.2 DOM 树导航与局部查找

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `parent` | `el.parent()` | `WebElement` | 父元素 |
| `children` | `el.children()` | `List[WebElement]` | 全部子元素 |
| `child_at` | `el.child_at(index)` | `WebElement` | 第 `index` 个子元素（**从 0 开始**） |
| `previous_sibling` | `el.previous_sibling()` | `WebElement` | 上一个兄弟元素 |
| `next_sibling` | `el.next_sibling()` | `WebElement` | 下一个兄弟元素 |
| 子域查找（6.x） | `el.find/find_by_css/find_by_xpath/find_all*` | `WebElement` / `List` | 在当前元素子树内局部定位（默认 `timeout=10`） |

### 4.3 鼠标与输入交互

| 方法 | 真实 SDK 签名 | 说明 |
|---|---|---|
| `click` | `el.click(*, button='left', simulative=True, keys='none', delay_after=1, move_mouse=False, anchor=None)` | `button`: `'left'`/`'right'`；`keys`: `'none'`/`'alt'`/`'ctrl'`/`'shift'`/`'win'` |
| `dblclick` | `el.dblclick(*, simulative=True, delay_after=1, move_mouse=False, anchor=None)` | 双击元素 |
| `input` | `el.input(text, simulative=True, append=False, contains_hotkey=False, force_ime_ENG=False, send_key_delay=50, focus_timeout=1000, delay_after=1, anchor=None, ...)` | **注意参数名是 `force_ime_ENG`**（非文档笔误的 `force_img_ENG`）；含 `{enter}` 等按键时需 `contains_hotkey=True`；6.x 还支持 `cdp_input`、`driver_input`、`click_before_input`、`input_check` |
| `clipboard_input` | `el.clipboard_input(text, *, append=False, focus_timeout=1000, delay_after=1, send_key_delay=50, click_before_input=True, anchor=None)` | 走剪贴板粘贴，彻底规避中文输入法乱码问题 |
| `focus` | `el.focus()` | 聚焦/激活元素 |
| `hover` | `el.hover(simulative=True, delay_after=1, anchor=None)` | 鼠标悬停 |
| `drag_to` | `el.drag_to(*, simulative=True, behavior='smooth', top=0, left=0, delay_after=1, anchor=None, move_speed='middle')` | 拖拽元素；`behavior`: `'smooth'` / `'instant'` |

### 4.4 复选框、下拉框、属性、取值与状态

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `check` | `el.check(mode='check', delay_after=1)` | `None` | `mode`: `'check'`（选中）/ `'uncheck'`（取消）/ `'toggle'`（反选） |
| `select` | `el.select(item, *, mode='fuzzy', delay_after=1)` | `None` | 单选下拉框；`mode`: `'fuzzy'`（模糊）/ `'exact'`（精确）/ `'regex'`（正则） |
| `select_multiple` | `el.select_multiple(items, *, mode='fuzzy', append=False, delay_after=1)` | `None` | 多选下拉框；`items` 为 `List[str]` |
| `select_by_index` | `el.select_by_index(index, delay_after=1)` | `None` | 按下标单选（**从 0 开始**） |
| `select_multiple_by_index` | `el.select_multiple_by_index(indexes, *, append=False, delay_after=1)` | `None` | 按下标列表多选（**从 0 开始**） |
| `get_select_options` | `el.get_select_options()` | `List[Tuple]` | 返回 `(选项文本, 选项值, 是否选中)` 元组列表 |
| `get_all_select_items` | `el.get_all_select_items()` | `List[str]` | 返回下拉框全部选项文本 |
| `get_selected_item` | `el.get_selected_item()` | `List[str]` | 返回下拉框当前选中项文本列表 |
| `get_text` | `el.get_text()` | `str` | 获取元素文本 |
| `get_html` | `el.get_html()` | `str` | 获取元素 HTML |
| `get_value` / `set_value` | `el.get_value()` / `el.set_value(value)` | `str` / `None` | 读写元素值（如 `<input>` 的 `value`） |
| `get_attribute` / `set_attribute` | `el.get_attribute(name)` / `el.set_attribute(name, value)` | `str` / `None` | 读写单个 HTML 属性 |
| `get_all_attributes` | `el.get_all_attributes()` | `List[Tuple]` | 获取全部 `(属性名, 属性值)` 列表 |
| `get_bounding` | `el.get_bounding(to96dpi=True, relative_to='screen')` | `Tuple` | 返回 `(x, y, width, height)` 边框坐标 |
| `is_checked` / `is_enabled` / `is_displayed` | `el.is_checked()` / `is_enabled()` / `is_displayed()` | `bool` | 复选框选中态 / 元素可用态 / 元素可见态 |

### 4.5 元素级表格抓取、截图与一步上传/下载

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `extract_table` | `el.extract_table()` | `List[List[str]]` | 提取当前 `<table>` 元素所属表格内容 |
| `screenshot` | `el.screenshot(folder_path, *, filename=None)` | `str` / `None` | 元素截图保存到文件夹，`filename=None` 按时间自动命名 |
| `screenshot_to_clipboard` | `el.screenshot_to_clipboard()` | `None` | 元素截图复制到剪贴板 |
| `upload` | `el.upload(file_names, *, simulative=False, clipboard_input=True, dialog_timeout=20, force_ime_ENG=False, send_key_delay=50, focus_timeout=1000)` | `None` | 一键完成「点击上传按钮 + 填文件路径 + 确认」；**`file_names` 必须为列表**，如 `[r'D:\a.pdf']` |
| `download` | `el.download(file_folder, *, file_name=None, overwrite=True, wait_complete=True, wait_complete_timeout=300, simulative=False, clipboard_input=True, dialog_timeout=20, force_ime_ENG=False, send_key_delay=50, focus_timeout=1000)` | `str` | 一键完成「点击下载按钮 + 填保存路径 + 等待下载完成」，返回本地文件完整路径 |
