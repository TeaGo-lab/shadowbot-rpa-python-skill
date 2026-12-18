# 使用提醒:
# 1. 本模板演示：FTP 下载压缩包 -> ZIP 解压 -> PDF 文本提取 / 腾讯 OCR 发票识别 -> ADO 入库 -> Word 报告导出 PDF
# 2. 所有外部句柄（FTP / ADO / Word）均在 try...finally 中释放

import json
import os
import xbot
from xbot import ado, word, xzip
from xbot.ai import XbotImage
from . import package
from .package import variables as glv


WORD_TEXT_FORMAT = json.dumps({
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

WORD_TABLE_FORMAT = json.dumps({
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


def main(args):
    work_dir = args.get("work_dir", r"D:\rpa_pipeline")
    os.makedirs(work_dir, exist_ok=True)

    # 1) 从 FTP 下载归档包
    local_zip = os.path.join(work_dir, "batch.zip")
    ftp_client = xbot.ftp.connect(
        args["ftp_host"],
        args["ftp_user"],
        server_port=int(args.get("ftp_port", 21)),
        ispasv=True,
        server_kind="FTP",
        password=args["ftp_password"],
        timeout=15,
    )
    try:
        ftp_client.change_workspace_path(args.get("ftp_dir", "/inbox"))
        listing = ftp_client.get_ftp_files()
        xbot.logging.info(f"远程文件列表: {listing.get('remote_files', [])}")
        ftp_client.download_file(work_dir, "batch.zip", download_mode="overwrite")
    finally:
        ftp_client.unlogin()

    # 2) 解压文件（注意参数名为 unzip_dir_path）
    extract_dir = os.path.join(work_dir, "unzipped")
    os.makedirs(extract_dir, exist_ok=True)
    xzip.unzip(local_zip, unzip_dir_path=extract_dir, password=args.get("zip_password"))

    # 3) 提取 PDF 文本并做 OCR 发票号识别
    pdf_path = os.path.join(extract_dir, "invoice.pdf")
    raw_text = xbot.pdf.extract_text(pdf_path, 1, 1, password=args.get("pdf_password"))
    ocr = xbot.ai.TencentAI(api_key=args["ocr_api_key"], secret_key=args["ocr_secret_key"])
    inv_info = ocr.vat_invoice(XbotImage.from_disk(pdf_path), is_pdf=True, pdf_page_number=1)
    invoice_num = inv_info.get("invoice_num", "UNKNOWN")

    # 4) 写入数据库（ADO）
    db = ado.Database()
    try:
        db.open(args["db_conn_str"])
        safe_num = str(invoice_num).replace("'", "''")
        db.exec(f"INSERT INTO invoice_log(invoice_num) VALUES ('{safe_num}')", timeout_seconds=30)
    finally:
        db.close()

    # 5) 生成 Word 汇总报告并导出 PDF
    docx_out = os.path.join(work_dir, "summary.docx")
    pdf_out = os.path.join(work_dir, "summary.pdf")
    doc = word.create(kind="auto_check", visible=False)
    try:
        sel = doc.get_selection()
        sel.write_text(f"发票汇总报告 - 发票号：{invoice_num}", WORD_TEXT_FORMAT, newline=False)
        sel.insert_newline()
        doc.insert_table(
            [["发票号", "文本摘录"], [invoice_num, raw_text[:60].replace("\n", " ")]],
            WORD_TABLE_FORMAT,
            grid=True,
            newline=True,
        )
        doc.save_as(docx_out)
        doc.export_to_pdf(pdf_out, export_range=0, overwrite=True)
    finally:
        doc.close()

    args["invoice_num"] = invoice_num
    args["pdf_report"] = pdf_out
