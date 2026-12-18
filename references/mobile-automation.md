# 手机自动化参考手册（`xbot.mobile`）

覆盖官方接口文档：`connect`、`connect_by_custom_name`、`mobilesession`（`xbot.mobile.session`）、`mobileelement`（`xbot.mobile.element`）。

---

## 1. 连接设备（U2 模式 vs Appium 模式）

> **强制导入规则**：影刀 4.7+ 新增的 **U2 模式**（推荐）与新版 **Appium 模式** 必须显式导入子模块：
> - ✅ `from xbot.mobile import u2; session = u2.connect('emulator-5554')`
> - ❌ `xbot.mobile.u2.connect(...)`（运行时不可用！）

### 1.1 按参数连接：`connect`

| 模式 | 导入与签名 | 说明 |
|---|---|---|
| **U2 模式（推荐）** | `from xbot.mobile import u2` <br> `u2.connect(id, *, custom_name='')` | `id` 为 `adb devices` 获取的设备序列号（如 `'emulator-5554'`） |
| **Appium 模式** | `from xbot.mobile import appium` <br> `appium.connect(appium_url, platform_name, platform_version, device_name, *, additional_capabilities=None, udid=None)` | `appium_url` 如 `'http://127.0.0.1:4723/wd/hub'`；`additional_capabilities` 为配置字典如 `{'newCommandTimeout': 60}` |
| 旧版兼容接口 | `xbot.mobile.connect(appium_url, platform_name, platform_version, device_name, *, additional_capabilities=None)` | 4.7 之前旧版 Appium 写法，新项目请改用上方 `u2` 或 `appium` 子模块 |

### 1.2 按设备别名连接：`connect_by_custom_name`

`custom_name` 为在影刀「手机管理器」中配置的设备别名：

```python
# U2 模式（推荐）
from xbot.mobile import u2
session = u2.connect_by_custom_name("我的小米手机")

# Appium 模式
from xbot.mobile import appium
session = appium.connect_by_custom_name("我的小米手机")
```

---

## 2. `MobileSession`（手机会话对象）

### 2.1 元素查找与存在检测

> 6.x SDK 中各 `find*` 方法均支持可选 `timeout=5` 参数。

| 定位方式 | 查找单个 (`MobileElement`) | 查找全部 (`List[MobileElement]`) | 参数说明 |
|---|---|---|---|
| 元素库选择器 | `session.find(selector, timeout=5)` | `session.find_all(selector, timeout=5)` | 元素库名 (`str`) 或 `package.selector(...)` |
| `resource-id` | `session.find_by_id(id, timeout=5)` | `session.find_all_by_id(id, timeout=5)` | 如 `'com.tencent.mm:id/cj'` |
| `content-desc` | `session.find_by_accessibility_id(accessibility_id, timeout=5)` | `session.find_all_by_accessibility_id(accessibility_id, timeout=5)` | 无障碍描述文本 |
| 类名 / 标签名 | `session.find_by_label_name(label_name, timeout=5)` | `session.find_all_by_label_name(label_name, timeout=5)` | 如 `'android.widget.TextView'` |
| XPath | `session.find_by_xpath(xpath, timeout=5)` | `session.find_all_by_xpath(xpath, timeout=5)` | 完整或相对 XPath |
| UiAutomator | `session.find_by_uiautomator_selector(uiautomator_selector, timeout=5)` | `session.find_all_by_uiautomator_selector(uiautomator_selector, timeout=5)` | 如 `'new UiSelector().className("android.widget.ImageView")'` |
| 文本（6.x） | `session.find_by_text(text, timeout=5)` | `session.find_all_by_text(text, timeout=5)` | 按界面显示文本定位 |
| 是否存在 | `session.contains_element(selector)` -> `bool` | — | 判断当前界面是否包含匹配元素 |

### 2.2 坐标手势、物理键与设备控制

> **注意拼写与关键字参数**：
> - `getoriention()` / `setoriention()` 拼写为 **`oriention`**（无 `a`），且 `switchapp`、`longpress` 无下划线。
> - 坐标手势 `click`/`dblclick`/`longpress`/`swipe` 的 `delay_after`、`swipe_time` 在 SDK 中为 **keyword-only**。

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `click` | `session.click(point_x, point_y, *, delay_after=1)` | `None` | 单击屏幕坐标 |
| `dblclick` | `session.dblclick(point_x, point_y, *, delay_after=1)` | `None` | 双击屏幕坐标 |
| `longpress` | `session.longpress(point_x, point_y, *, delay_after=1)` | `None` | 长按屏幕坐标（官方页面曾误复制 `dblclick` 签名） |
| `swipe` | `session.swipe(start_point_x, start_point_y, end_point_x, end_point_y, *, swipe_time=800, delay_after=1)` | `None` | 滑动手指；`swipe_time` 单位 ms |
| `back` | `session.back(delay_after=1)` | `None` | 按返回键 |
| `home` | `session.home(delay_after=1)` | `None` | 按主页键 |
| `switchapp` | `session.switchapp(delay_after=1)` | `None` | 呼出多任务切换应用 |
| `getoriention` | `session.getoriention()` | `int` | `0` 横屏，`1` 竖屏 |
| `setoriention` | `session.setoriention(screenOrientation)` | `None` | `0` 设横屏，`1` 设竖屏 |
| `screenshot` | `session.screenshot(folder_path, *, filename=None)` | `None` | 截屏保存；`filename=None` 按时间自动命名 |
| `get_page_source` | `session.get_page_source()` | `str` | 获取当前页面 UI 树 XML（调试 XPath/属性利器） |
| `get_clipboard_text` | `session.get_clipboard_text()` | `str` | 读取手机剪贴板文本 |
| `set_clipboard_text` | `session.set_clipboard_text(value)` | `None` | 写入手机剪贴板文本 |
| `get_session_detail` | `session.get_session_detail()` | `dict` | 获取设备会话详情字典 |
| `close` | `session.close()` | `None` | 关闭手机会话（放 `finally` 中） |

> **6.x SDK 扩展方法**：`open_app(package_name)`、`close_app(package_name)`、`get_window_size()`、`lock_screen()`、`unlock_screen()`、`push_file(file_path, path_on_device)`、`pull_file(path_on_device, file_path)`、`enter(delay_after=1)`、`wait_appear(image_selectors, ...)`、`wait_disappear(image_selectors, ...)`。

---

## 3. `MobileElement`（手机元素对象）

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `click` | `el.click(*, delay_after=1, anchor_type='center')` | `None` | 单击元素 |
| `dblclick` | `el.dblclick(*, delay_after=1, anchor_type='center')` | `None` | 双击元素 |
| `longpress` | `el.longpress(*, delay_after=1, anchor_type='center')` | `None` | 长按元素 |
| `input` | `el.input(text, *, append=False, end_with_enter=False, delay_after=1)` | `None` | 填写输入框；`append=False` 覆盖写入，`True` 追加 |
| `get_text` | `el.get_text()` | `str` | 获取元素文本 |
| `get_attribute` | `el.get_attribute(name)` | `str` | 获取元素 XML 属性（如 `'text'`、`'resource-id'`、`'content-desc'`） |
| `screenshot` | `el.screenshot(folder_path, *, filename=None)` | `None` | 元素截图保存 |
| `get_bounding` | `el.get_bounding()` | `Tuple` | 返回 `(x, y, width, height)` 位置边框 |
| 树导航（6.x） | `parent()` / `children()` / `child_at(index)` / `previous_sibling()` / `next_sibling()` / `get_xpath()` | `MobileElement` / `List` / `str` | 元素层级导航与 XPath 反查 |

```python
import xbot
from xbot.mobile import u2

def main(args):
    session = u2.connect_by_custom_name("我的安卓手机")
    try:
        session.swipe(500, 1200, 500, 300, swipe_time=600)
        if session.contains_element("聊天输入框"):
            box = session.find("聊天输入框", timeout=10)
            box.input("影刀自动化消息", append=False, delay_after=0.5)
        items = session.find_all_by_label_name("android.widget.TextView")
        xbot.logging.info(f"当前页面 TextView 数量: {len(items)}")
    finally:
        session.close()
```
