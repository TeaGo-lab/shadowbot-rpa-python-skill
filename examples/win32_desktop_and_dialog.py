# 使用提醒:
# 1. 本模板演示：自定义交互弹窗 -> 屏保提示 -> Win32 窗口/控件自动化 -> 剪贴板防输入法 -> 图像兜底点击
# 2. 需在影刀元素库准备软件元素（如 '登录输入框'、'确认按钮'），在图像库准备图像（如 '确认按钮图标'）

import xbot
from xbot import app, sleep, win32
from xbot.errors import UIAError
from . import package
from .package import variables as glv


def main(args):
    # 1) 弹出自定义配置表单，支持超时自动确认
    form = app.dialog.show_custom_dialog({
        "dialog_title": "桌面客户端自动化参数",
        "default_btn": "确定",
        "use_wait_timeout": True,
        "timeout": 15,
        "settings": {
            "editors": [
                {"type": "TextBox", "label": "目标窗口标题", "nullText": "如：财务客户端*", "value": "财务客户端*"},
                {"type": "TextBox", "label": "单据编号", "nullText": "请输入单据号", "value": ""},
                {"type": "CheckBox", "label": "开启真人模拟轨迹", "value": False},
            ]
        },
    })
    xbot.logging.info(f"弹窗返回参数: {form}")

    title_pattern = args.get("window_title", "财务客户端*")
    order_no = args.get("order_no", "SO20261217001")
    use_manual_motion = bool(args.get("manual_motion", False))

    if use_manual_motion:
        win32.manual_motion_on(motion_move=True, motion_click=True)

    win32.screensaver.open_screen_saver(default_text="影刀正在操作桌面客户端，请勿移动鼠标...")
    try:
        win32.screensaver.append_screen_saver_text(f"正在处理单据: {order_no}")
        process_desktop_order(title_pattern, order_no)
        app.dialog.show_notifycation(
            f"单据 {order_no} 处理完成",
            placement="top",
            level="info",
            timeout=3,
        )
    finally:
        win32.screensaver.close()
        if use_manual_motion:
            win32.manual_motion_off()


def process_desktop_order(title_pattern: str, order_no: str):
    """定位 Win32 窗口并执行安全输入与确认（含图像识别兜底）"""
    wnd = win32.get(title=title_pattern, use_wildcard=True, timeout=10)
    if not win32.exists(wnd):
        raise RuntimeError(f"未找到目标窗口: {title_pattern}")

    wnd.set_state("restore")
    wnd.activate()
    wnd.wait_active(timeout=10)

    # 通过剪贴板输入彻底避免中文输入法问题
    input_el = wnd.find(package.selector("单据输入框"), timeout=15)
    input_el.clipboard_input(order_no, append=False, delay_after=0.5)

    # 优先用 UIA 控件点击，找不到时降级到窗口内图像点击
    try:
        confirm_btn = wnd.find("确认按钮", timeout=5)
        confirm_btn.click(button="left", simulative=True, delay_after=1)
    except UIAError:
        xbot.logging.warning("UIA 控件未命中，降级使用窗口图像匹配点击")
        if win32.image.wait_appear_from_window(wnd.hWnd, "确认按钮图标", timeout=10):
            win32.image.click_on_window(
                wnd.hWnd,
                "确认按钮图标",
                anchor=("middleCenter", 0, 0),
                button="left",
                move_mouse=True,
            )
        else:
            win32.screenshot.save_window_to_file(wnd.hWnd, r"D:\rpa_output\error_wnd.png", "png")
            raise
    sleep(0.5)
