# AI 与 OCR 识别参考手册（`xbot.ai`）

覆盖官方接口文档：`xbot.ai.TencentAI`、`xbot.ai.AliyunAI`、`xbot.ai.BaiduAI` 与图像载体 `xbot.ai.XbotImage`。

---

## 1. 引擎初始化与 `XbotImage` 构造

### 1.1 三大 OCR 引擎初始化对比

| 引擎 | 推荐导入与构造方式 | 鉴权参数 | 官方文档已知笔误提醒 |
|---|---|---|---|
| 腾讯 OCR | `xbot.ai.TencentAI(api_key='...', secret_key='...')` 或 `xbot.ai.tencent.TencentAI(...)` | `api_key`, `secret_key` | 文档 `id_card` 的 `card_side` 描述误粘贴了 PDF 说明 |
| 阿里 OCR | `xbot.ai.AliyunAI(app_code='...')` 或 `xbot.ai.aliyun.AliyunAI(...)` | `app_code` | `license_plate` 真实参数名为 `multi_crop`（描述误写 `multi_detect`） |
| 百度 OCR | `xbot.ai.BaiduAI(api_key='...', secret_key='...')` 或 `xbot.ai.baidu.BaiduAI(...)` | `api_key`, `secret_key`（不传时可走影刀默认配额） | **文档多处示例误写 `xbot.baidu.BaiduAI`**（缺少 `.ai`）；且实机 `id_card` 参数为 `id_card_side='front'`、`license_plate` 为 `multi_detect=False` |

### 1.2 `xbot.ai.XbotImage`（结构化 OCR 输入图像对象）

导入方式：`from xbot.ai import XbotImage`（或 `xbot.ai.XbotImage` / `from xbot.ai.xbotimage import XbotImage`）。

| 工厂方法 | 签名 | 说明 |
|---|---|---|
| `from_disk` | `XbotImage.from_disk(path)` | 从本地图片/PDF 文件创建，如 `XbotImage.from_disk(r'D:\invoice.png')` |
| `from_url` | `XbotImage.from_url(url)` | 从网络图片 URL 创建 |
| `from_clipboard` | `XbotImage.from_clipboard()` | 从系统剪贴板图片创建 |
| `from_window` | `XbotImage.from_window(hwnd, region=None)` | 截取指定句柄窗口（`hwnd=0` 为当前激活窗口）；`region=[left, top, right, bottom]` |
| `from_screen` | `XbotImage.from_screen(region=None)` | 截取全屏或指定区域 `[left, top, right, bottom]` |

---

## 2. 三大引擎共有基础快捷方法（`AIBase`）

以下 4 个方法在 `TencentAI`、`AliyunAI`、`BaiduAI` 上签名与行为完全一致，均返回 **`List[str]`**：

| 方法 | 签名 | 返回值 | 说明 |
|---|---|---|---|
| `ocr_from_file` | `ocr.ocr_from_file(image_path)` | `List[str]` | 识别本地图片文字列表 |
| `ocr_from_window` | `ocr.ocr_from_window(hwnd, region=None)` | `List[str]` | 识别窗口内容；`hwnd=0` 识别当前激活窗口；`region=[x1, y1, x2, y2]` |
| `ocr_from_screen` | `ocr.ocr_from_screen(region=None)` | `List[str]` | 识别全屏或指定区域 `[x1, y1, x2, y2]` |
| `ocr_from_clipboard_image` | `ocr.ocr_from_clipboard_image()` | `List[str]` | 识别剪贴板中的图片 |

---

## 3. 结构化业务 OCR 方法对比（均接收 `xbot_image` 并返回 `dict`）

### 3.1 通用文字识别

| 引擎 | 方法与真实 SDK 签名 | 常见结果取值 |
|---|---|---|
| **TencentAI** | `general_basic(xbot_image, is_pdf=False, pdf_page_number=1)` <br> `general_accurate(xbot_image)`（高精度） <br> `general_efficient(xbot_image)`（精简版） <br> `general_fast(xbot_image)`（高速版） | `res['words']` |
| **AliyunAI** | `general(xbot_image, min_size=16, output_prob=True, output_keypoints=False, skip_detection=False, without_predicting_direction=False)` <br> `advanced(xbot_image, prob=False, char_info=False, rotate=False, table=False, sort_page=False)` | `res['words']` |
| **BaiduAI** | `general_basic(xbot_image, detect_direction=False, detect_language=False, paragraph=False, probability=False)` <br> `accurate_basic(xbot_image, detect_direction=False, paragraph=False, probability=False)` <br> `general(xbot_image, recognize_granularity='big', detect_direction=False, detect_language=False, paragraph=False, vertexes_location=False, probability=False)` <br> `accurate(xbot_image, recognize_granularity='big', detect_direction=False, vertexes_location=False, paragraph=False, probability=False)` | `res['words']`（每项含 `word['text']`；`general`/`accurate` 含位置坐标） |

### 3.2 卡证、票据与表格识别

| 场景 | TencentAI | AliyunAI | BaiduAI（SDK 实机签名） | 典型返回键 |
|---|---|---|---|---|
| **增值税发票** | `vat_invoice(img, is_pdf=False, pdf_page_number=1)` | `vat_invoice(img)` | `vat_invoice(img, is_pdf=False, pdf_page_number=1)` | `res['invoice_num']` |
| **身份证** | `id_card(img, card_side='FRONT', crop_idcard=False, crop_portrait=False, quality=False, multi_card_detect=False, copy_warn=False, border_check_warn=False, reshoot_warn=False, detect_ps_warn=False, tempid_warn=False, invalid_date_warn=False, reflect_warn=False)` | `id_card(img, side='face')`（`'face'` / `'back'`） | `id_card(img, id_card_side='front', detect_risk=False, detect_photo=False)`（`'front'` / `'back'`） | `res['id_num']` |
| **车牌** | `license_plate(img)` | `license_plate(img, multi_crop=False)` | `license_plate(img, multi_detect=False)` | `res['number']` |
| **银行卡** | `bank_card(img)` | `bank_card(img)` | `bank_card(img, detect_direction=True)` | `res['card_number']` |
| **火车票** | `train_ticket(img)` | `train_ticket(img)` | `train_ticket(img)` | `res['train_num']` |
| **出租车票** | `taxi_invoice(img)` | `taxi_invoice(img)` | `taxi_invoice(img)` | `res['invoice_num']` |
| **表格识别** | `table(img, is_pdf=False, pdf_page_number=1, save_to_excel=False, excel_path='')` | `table(img, dir_assure=False, line_less=False, save_to_excel=False, excel_path='')` | `table(img, save_to_excel=False, excel_path='')` | `res['forms'][i]['form_cells']` |

> **6.x SDK 补充 NLP 方法**（`TencentAI` 与 `BaiduAI` 均提供）：`lexical_analysis(text, flag)`、`lexical_analysis_include_location(text, flag)`、`sentiment_analysis(text)`、`text_similarity(src_text, target_text)`。

### 3.3 实用调用示例

```python
import xbot
from xbot.ai import XbotImage

def recognize_invoice_and_table(api_key: str, secret_key: str):
    engine = xbot.ai.TencentAI(api_key=api_key, secret_key=secret_key)

    # 识别 PDF 第 1 页增值税发票
    inv_img = XbotImage.from_disk(r"D:\invoices\inv01.pdf")
    inv_res = engine.vat_invoice(inv_img, is_pdf=True, pdf_page_number=1)
    xbot.logging.info(f"发票号码: {inv_res.get('invoice_num')}")

    # 识别表格图片并读取单元格
    tbl_img = XbotImage.from_disk(r"D:\invoices\table.jpg")
    tbl_res = engine.table(tbl_img)
    for form in tbl_res.get("forms", []):
        for cell in form.get("form_cells", []):
            xbot.logging.debug(str(cell))
```
