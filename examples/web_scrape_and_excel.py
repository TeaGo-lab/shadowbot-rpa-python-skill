# 使用提醒:
# 1. 本模板演示：网页打开/复用 -> 模拟搜索 -> 分页抓取（CSS/XPath 与 JS 注入）-> 写入 Excel 与影刀数据表格
# 2. 所有可选参数均严格按影刀 6.x SDK 关键字传参规范书写，并包含 UIAError 容错与资源释放

import json
import xbot
from xbot import app, excel, sleep, web
from xbot.errors import UIAError
from . import package
from .package import variables as glv


def main(args):
    keyword = args.get("keyword", "影刀RPA")
    max_pages = int(args.get("max_pages", 3))
    output_path = args.get("output_path", r"D:\rpa_output\web_results.xlsx")

    browser = None
    try:
        # 优先复用已打开网页，匹配不到时自动新开
        browser = web.get(
            title="示例列表*",
            mode="chrome",
            use_wildcard=True,
            open_page=True,
            page_url="https://example.com/search",
            load_timeout=20,
        )
        rows = scrape_paginated_table(browser, keyword, max_pages)
        save_to_databook(rows)
        save_to_excel(rows, output_path)
        args["row_count"] = len(rows)
        app.dialog.show_notifycation(
            f"抓取完成，共 {len(rows)} 条记录",
            placement="rightbottom",
            level="info",
            timeout=3,
        )
    except UIAError as exc:
        xbot.logging.error(f"网页自动化异常: {exc}")
        raise
    finally:
        if browser is not None and args.get("close_browser", False):
            browser.close(ignore_beforeunload=True)


def scrape_paginated_table(browser, keyword: str, max_pages: int):
    """纯代码 CSS/XPath + JS 注入分页采集示例"""
    search_input = browser.find_by_css("input[name='q']", timeout=15)
    search_input.clipboard_input(keyword, append=False, delay_after=0.5)
    browser.find_by_css("button[type='submit']", timeout=10).click(delay_after=1)
    browser.wait_load_completed(timeout=20)

    all_rows = []
    extract_js = """
    function (context, args) {
        const cfg = JSON.parse(args);
        const trs = Array.from(document.querySelectorAll(cfg.selector));
        return trs.map(tr => Array.from(tr.cells).map(td => td.innerText.trim()));
    }
    """

    for page_idx in range(1, max_pages + 1):
        xbot.logging.info(f"正在抓取第 {page_idx}/{max_pages} 页")
        page_rows = browser.execute_javascript(
            extract_js,
            json.dumps({"selector": "table tbody tr"}, ensure_ascii=False),
        )
        if page_rows:
            all_rows.extend(page_rows)

        if page_idx >= max_pages:
            break

        try:
            next_btn = browser.find_by_xpath("//a[contains(text(),'下一页')]", timeout=5)
            if not next_btn.is_enabled():
                break
            next_btn.click(delay_after=1)
            browser.wait_load_completed(timeout=15)
            sleep(0.5)
        except UIAError:
            xbot.logging.warning("未找到下一页按钮，提前结束翻页")
            break

    return all_rows


def save_to_databook(rows):
    """写入影刀内置数据表格（1-based 索引）"""
    app.databook.clear()
    if not rows:
        return
    app.databook.set_range(1, "A", rows)


def save_to_excel(rows, output_path: str):
    """批量写入 Excel 并可靠关闭句柄"""
    wb = excel.create(kind="auto_check", visible=False)
    try:
        ws = wb.get_active_sheet()
        if rows:
            ws.set_range(1, "A", rows)
        wb.save_as(output_path)
    finally:
        wb.close()
