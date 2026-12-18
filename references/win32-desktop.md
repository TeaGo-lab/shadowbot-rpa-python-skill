# 桌面软件自动化参考手册（`xbot.win32`）

覆盖官方接口文档：`xbot.win32`、`xbot.win32.Window`、`xbot.win32.Element`、`xbot.win32.Image`、`xbot.win32.Screenshot`、`xbot.win32.Clipboard`、`xbot.win32.screensaver`。

---

## 1. `xbot.win32` 模块级方法（窗口获取与全局键鼠）

导入方式：`from xbot import win32` 或 `import xbot`。

### 1.1 窗口获取与检测

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get` | `win32.get(title=None, class_name=None, use_wildcard=False, *, timeout=5)` | `Win32Window` | 按标题或类名获取窗口；`use_wildcard=False` 模糊匹配，`True` 通配符匹配（如 `'hello*'`） |
| `get_by_handle` | `win32.get_by_handle(handle=None, *, timeout=5)` | `Win32Window` | 按窗口句柄获取，如 `0x01014A`；传 `0` 获取当前激活窗口 |
| `get_by_selector` | `win32.get_by_selector(selector=None, *, timeout=5)` | `Win32Window` | 按元素库名称 (`str`) 或 `package.selector(...)` 获取所属窗口 |
| `get_desktop` | `win32.get_desktop(timeout=5)` | `Win32Window` | 获取桌面窗口对象 |
| `get_active` | `win32.get_active(timeout=5)` | `Win32Window` | 获取当前激活（前景）窗口对象 |
| `exists` | `win32.exists(window)` | `bool` | 判断 `Win32Window` 对象对应窗口是否存在 |
| `minimize_all` | `win32.minimize_all()` | `None` | 最小化全部窗口 |

> **6.x SDK 额外工具**：`win32.get_list(title=None, *, use_wildcard=False, timeout=5)`、`win32.get_by_element(element)`、`win32.get_screen_size()`、`win32.get_real_resolution()`、`win32.get_selected_text(wait_time=0)`、`win32.set_ime(lang)` / `get_ime()`、`win32.lock_screen()` / `unlock_screen(user_name, password)`。

### 1.2 全局键鼠模拟与真人轨迹

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `mouse_move` | `win32.mouse_move(point_x, point_y, relative_to='screen', move_speed='instant', delay_after=1)` | `None` | `relative_to`: `'screen'`（屏幕）/ `'window'`（当前激活窗口）/ `'position'`（相对当前鼠标）；`move_speed`: `'instant'`/`'fast'`/`'middle'`/`'slow'` |
| `mouse_click` | `win32.mouse_click(button='left', click_type='click', hardware_driver_click=False, keys='none', delay_after=1)` | `None` | `button`: `'left'`/`'right'`；`click_type`: `'click'`/`'dbclick'`/`'down'`/`'up'`；`keys`: `'none'`/`'alt'`/`'ctrl'`/`'shift'`/`'win'`（注意 6.x 第 3 参为 `hardware_driver_click`，**建议全部使用关键字传参**） |
| `mouse_wheel` | `win32.mouse_wheel(wheel_direction='down', wheel_times=1, keys='none', delay_after=1)` | `None` | `wheel_direction`: `'up'` / `'down'` |
| `get_mouse_position` | `win32.get_mouse_position(relative_to='screen')` | `Tuple[int, int]` | `relative_to`: `'screen'` 或 `'currentactivatedwindow'` |
| `send_keys` | `win32.send_keys(keys='', send_key_delay=50, hardware_driver_input=False, delay_after=1, contains_hotkey=True, force_ime_eng=False)` | `None` | 发送键盘按键与组合键，如 `'hello world {enter}'`；防驱动拦截时设 `hardware_driver_input=True`；`send_key_delay` 单位 ms |
| `manual_motion_on` | `win32.manual_motion_on(motion_move=True, motion_click=True, motion_delay=False, min_time=1, max_time=3)` | `None` | 开启区间内模拟真人随机轨迹与点击偏移 |
| `manual_motion_off` | `win32.manual_motion_off()` | `None` | 结束模拟真人操作（务必与 `manual_motion_on` 在 `try...finally` 中配对） |

---

## 2. `xbot.win32.Window`（桌面窗口对象）

> 窗口对象具备句柄属性 `wnd.hWnd`，可直接传给 `win32.image.*_from_window`、`win32.screenshot.save_window_*`、`xbot.ai.*ocr_from_window`。

### 2.1 窗口控制与状态等待

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_detail` | `wnd.get_detail(operation)` | `str` | `operation`: `'title'`（标题）/ `'text'`（内容）/ `'process_name'`（进程名） |
| `activate` | `wnd.activate()` | `None` | 激活置顶窗口 |
| `set_state` | `wnd.set_state(flag)` | `None` | `flag`: `'hide'` / `'show'` / `'minimize'` / `'maximize'` / `'restore'` |
| `move` | `wnd.move(*, x=0, y=0)` | `None` | 移动窗口左上角到 `(x, y)`（关键字参数） |
| `resize` | `wnd.resize(*, width=1, height=1)` | `None` | 调整窗口宽高（关键字参数） |
| `close` | `wnd.close()` | `None` | 关闭窗口 |
| `is_active` | `wnd.is_active()` | `bool` | 是否处于激活态 |
| `wait_active` | `wnd.wait_active(timeout=20)` | `None` | 等待激活，超时抛 `UIAError` |
| `wait_close` | `wnd.wait_close(timeout=20)` | `bool` | 等待关闭，超时抛 `UIAError` |
| `wait_focus` | `wnd.wait_focus(timeout=20)` | `bool` | 等待获焦；`timeout=0` 不等待，`-1` 一直等待 |
| `wait_focusout` | `wnd.wait_focusout(timeout=20)` | `bool` | 等待失焦；`timeout=0` 不等待，`-1` 一直等待 |

### 2.2 窗口内元素查找与等待

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `find` | `wnd.find(selector, *, timeout=20)` | `Win32Element` | 查找首个匹配控件（`timeout` 为 keyword-only，超时抛 `UIAError`） |
| `find_all` | `wnd.find_all(selector, *, timeout=20)` | `List[Win32Element]` | 查找全部相似控件（`timeout` 为 keyword-only） |
| `wait_appear` | `wnd.wait_appear(selector_or_element, timeout=20)` | `bool` | 等待控件出现（支持 `str` / `Selector` / `Win32Element`） |
| `wait_disappear` | `wnd.wait_disappear(selector_or_element, timeout=20)` | `bool` | 等待控件消失 |
| `contains_element` | `wnd.contains_element(selector)` | `bool` | 立即判断窗口中是否存在匹配控件 |

### 2.3 SAP GUI 专用窗口方法

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `call_transaction` | `sap_wnd.call_transaction(tcode)` | `None` | 在 SAP 中执行事务码，如 `'MM01'` |
| `wait_load_completed` | `sap_wnd.wait_load_completed(timeout=20)` | `bool` | 等待 SAP 界面加载完成 |
| `read_status_bar` | `sap_wnd.read_status_bar()` | `List[str]` | 返回二元列表 `[status_type, status_content]` |
| `select_menu_item` | `sap_wnd.select_menu_item(path)` | `None` | 选中 SAP 菜单栏项，如 `'菜单/业务工作台'` |

---

## 3. `xbot.win32.Element`（桌面软件元素对象）

> 锚点 `anchor=(sudoku_part, offset_x, offset_y)` 支持 9 宫格：`'topLeft'`, `'topCenter'`, `'topRight'`, `'middleLeft'`, `'middleCenter'`, `'middleRight'`, `'bottomLeft'`, `'bottomCenter'`, `'bottomRight'`。

### 3.1 元素树导航

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `parent` | `el.parent()` | `Win32Element` | 获取父控件 |
| `children` | `el.children()` | `List[Win32Element]` | 获取全部直接子控件 |
| `child_at` | `el.child_at(index)` | `Win32Element` | 获取第 `index` 个子控件（**从 0 开始**） |
| `next_sibling` | `el.next_sibling()` | `Win32Element` | 获取下一个兄弟控件（6.x 亦提供 `previous_sibling()`） |

### 3.2 交互操作

| 方法 | 真实 SDK 签名 | 说明 |
|---|---|---|
| `click` | `el.click(button='left', simulative=True, keys='none', delay_after=1, move_mouse=True, anchor=None)` | 单击控件；`button`: `'left'`/`'right'`；`keys`: `'none'`/`'alt'`/`'ctrl'`/`'shift'`/`'win'` |
| `dblclick` | `el.dblclick(simulative=True, delay_after=1, move_mouse=True, anchor=None)` | 双击控件 |
| `input` | `el.input(text, simulative=True, append=False, contains_hotkey=False, send_key_delay=50, focus_timeout=1000, delay_after=1, click_before_input=True, anchor=None, force_ime_ENG=False)` | 填写输入框；`simulative=False` 走自动化接口直写；含快捷键设 `contains_hotkey=True`；**建议使用关键字传参避免 5.x/6.x 位置参数偏移** |
| `clipboard_input` | `el.clipboard_input(text, append=False, focus_timeout=1000, delay_after=1, send_key_delay=50, click_before_input=True, anchor=None)` | 通过剪贴板粘贴输入，避免中文输入法问题 |
| `hover` | `el.hover(simulative=True, delay_after=1, anchor=None)` | 鼠标悬停 |
| `check` | `el.check(mode='check', delay_after=1)` | 复选框：`mode` 为 `'check'` 或 `'uncheck'` |
| `select` | `el.select(item, mode='fuzzy', delay_after=1)` | 下拉框按文本选择；`mode`: `'fuzzy'`/`'exact'`/`'regex'` |
| `select_by_index` | `el.select_by_index(index, delay_after=1)` | 下拉框按下标选择（**从 0 开始**） |
| `drag_to` | `el.drag_to(simulative=True, behavior='smooth', top=0, left=0, delay_after=1, anchor=None, move_speed='middle')` | 拖拽控件相对中心偏移 `(left, top)`；`behavior`: `'smooth'`/`'instant'` |

### 3.3 属性、取值、下拉选项与截图

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `get_text` | `el.get_text()` | `str` | 获取控件文本 |
| `get_value` / `set_value` | `el.get_value()` / `el.set_value(value)` | `str` / `None` | 读写控件值（Java/Oracle Forms 表格单元格常用 `get_value()`） |
| `get_attribute` | `el.get_attribute(name)` | `str` | 获取指定属性（如 `'name'`、`'height'`） |
| `get_all_attributes` | `el.get_all_attributes()` | `List[Tuple]` | 获取全部 `(属性名, 属性值)` 列表 |
| `get_bounding` | `el.get_bounding(to96dpi=True, relative_to='screen')` | `Tuple` | 获取边框 `(x, y, width, height)`；`to96dpi=True` 换算为 96 DPI 逻辑坐标 |
| `get_all_select_items` | `el.get_all_select_items()` | `List[str]` | 获取下拉框全部选项 |
| `get_selected_item` | `el.get_selected_item()` | `List[str]` | 获取下拉框当前选中项列表 |
| `screenshot` | `el.screenshot(folder_path, *, filename=None)` | `None` | 元素截图保存（`filename` 为 keyword-only） |
| `screenshot_to_clipboard` | `el.screenshot_to_clipboard()` | `None` | 元素截图到剪贴板 |

---

## 4. `xbot.win32.image`（图像自动化）

> 调用入口为小写实例 **`win32.image.*`**。`image_selectors` 支持单个名称 `'图像1'` / `package.image_selector('图像1')`，或列表 `['图1', '图2']`。

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `wait_appear` | `win32.image.wait_appear(image_selectors, *, wait_all=False, timeout=20)` | `bool` | 全屏等待目标图像出现；`wait_all=True` 等待列表全部出现 |
| `wait_appear_from_window` | `win32.image.wait_appear_from_window(hWnd, image_selectors, *, wait_all=False, timeout=20)` | `bool` | 在指定句柄窗口内等待图像出现 |
| `wait_disappear` | `win32.image.wait_disappear(image_selectors, *, wait_all=False, timeout=20)` | `bool` | 全屏等待目标图像消失 |
| `wait_disappear_from_window` | `win32.image.wait_disappear_from_window(hWnd, image_selectors, *, wait_all=False, timeout=20)` | `bool` | 在指定句柄窗口内等待图像消失 |
| `hover` | `win32.image.hover(image_selectors, *, anchor=None, timeout=5, delay_after=1)` | `None` | 全屏查找图像并悬停 |
| `hover_on_window` | `win32.image.hover_on_window(hWnd, image_selectors, *, anchor=None, timeout=5, delay_after=1)` | `None` | 在窗口内查找图像并悬停 |
| `click` | `win32.image.click(image_selectors, *, anchor=None, button='left', keys='none', move_mouse=True, timeout=5, delay_after=1)` | `None` | 全屏查找图像并单击 |
| `click_on_window` | `win32.image.click_on_window(hWnd, image_selectors, *, anchor=None, button='left', keys='none', move_mouse=True, timeout=5, delay_after=1)` | `None` | 在窗口内查找图像并单击 |
| `dblclick` | `win32.image.dblclick(image_selectors, *, anchor=None, move_mouse=True, timeout=5, delay_after=1)` | `None` | 全屏查找图像并双击 |
| `dblclick_on_window` | `win32.image.dblclick_on_window(hWnd, image_selectors, *, anchor=None, move_mouse=True, timeout=5, delay_after=1)` | `None` | 在窗口内查找图像并双击 |

---

## 5. `xbot.win32.screenshot`（屏幕与窗口截图）

> 调用入口为小写 **`win32.screenshot.*`**；`hwnd=0` 表示当前激活窗口；6.x 额外支持 `(left, top, right, bottom)` 区域裁剪。

| 方法 | 真实 SDK 签名 | 说明 |
|---|---|---|
| `save_screen_to_clipboard` | `win32.screenshot.save_screen_to_clipboard(left=0, top=0, right=0, bottom=0)` | 截取屏幕到剪贴板 |
| `save_screen_to_file` | `win32.screenshot.save_screen_to_file(image_path, image_format, left=0, top=0, right=0, bottom=0)` | 截取屏幕保存到文件，如 `('D:\\123.png', 'png')` |
| `save_window_to_clipboard` | `win32.screenshot.save_window_to_clipboard(hwnd, left=0, top=0, right=0, bottom=0)` | 截取指定句柄窗口到剪贴板 |
| `save_window_to_file` | `win32.screenshot.save_window_to_file(hwnd, image_path, image_format, left=0, top=0, right=0, bottom=0)` | 截取指定句柄窗口保存到文件 |

---

## 6. `xbot.win32.clipboard`（系统剪贴板）

> 调用入口为小写 **`win32.clipboard.*`**。

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `set_text` | `win32.clipboard.set_text(value)` | `None` | 写入剪贴板文本 |
| `get_text` | `win32.clipboard.get_text()` | `str` | 读取剪贴板文本 |
| `clear` | `win32.clipboard.clear()` | `None` | 清空剪贴板 |
| `set_file` | `win32.clipboard.set_file(file_paths)` | `None` | 将本地文件列表放入剪贴板，如 `[r'D:\123.txt', r'D:\234.xml']` |
| `get_file_path`（6.x） | `win32.clipboard.get_file_path()` | `List[str]` | 获取剪贴板中文件路径 |

---

## 7. `xbot.win32.screensaver`（影刀屏幕保护遮罩）

用于在无人值守或防误触时遮盖屏幕并实时滚动提示当前进度。

| 方法 | 真实 SDK 签名 | 说明 |
|---|---|---|
| `open_screen_saver` | `win32.screensaver.open_screen_saver(*, settings=None, default_text=None)` | 唤起屏保（`settings` 与 `default_text` 均为 keyword-only） |
| `append_screen_saver_text` | `win32.screensaver.append_screen_saver_text(text, *, settings=None)` | 追加屏保提示文字；可选传入字体样式字典 |
| `clear` | `win32.screensaver.clear()` | 清空屏保上所有提示文字 |
| `close` | `win32.screensaver.close()` | 关闭屏保（务必放 `finally` 中防异常卡死遮屏） |

```python
from xbot import win32, sleep

try:
    win32.screensaver.open_screen_saver(
        settings={
            "bounding": {"left": 256.0, "top": 0.0, "width": 1024.0, "height": 172.0},
            "background": {"color": 16777215, "opacity": 0.1},
            "blur": True,
            "font": {
                "family": "微软雅黑",
                "size": 36.0,
                "style": "normal",
                "weight": 450,
                "foreground": 5985023,
            },
        },
        default_text="影刀正在执行自动化任务...",
    )
    win32.screensaver.append_screen_saver_text(
        "正在同步订单数据",
        settings={"family": "微软雅黑", "size": 28, "style": "normal", "weight": 600, "foreground": 255},
    )
    sleep(2)
    win32.screensaver.clear()
finally:
    win32.screensaver.close()
```
