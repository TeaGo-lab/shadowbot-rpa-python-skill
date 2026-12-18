# 文件、压缩、数据库与 FTP 参考手册（`xbot.pdf` / `xbot.xzip` / `xbot.ado` / `xbot.ftp`）

覆盖官方接口文档：`xbot.pdf`、`xbot.xzip`、`xbot.ado`、`xbot.ftp.FTPBase`（并补全经 6.0.25 SDK 验证的 `xbot.ftp.connect` 完整签名）。

---

## 1. `xbot.pdf`（PDF 处理）

导入方式：`import xbot` 或 `from xbot import pdf`。

> **重要**：所有可选参数（`password`、`passwords`、`name_prefix`）在真实 SDK 中均为 **keyword-only**；页码 `from_page` / `to_page` **从 1 开始**。

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `extract_text` | `xbot.pdf.extract_text(path, from_page, to_page, *, password=None)` | `str` | 提取指定页码区间文本 |
| `extract_images` | `xbot.pdf.extract_images(path, from_page, to_page, save_to_dir, *, password=None, name_prefix='pdf_image')` | `List[str]` | 提取 PDF 内嵌图片到本地目录，返回图片完整路径列表 |
| `extract_pages` | `xbot.pdf.extract_pages(path, from_page, to_page, save_to, *, password=None)` | `str` | 导出指定页为新 PDF（`save_to` 必须含文件名，如 `r'D:\out.pdf'`），返回新文件路径 |
| `merge_pdfs` | `xbot.pdf.merge_pdfs(paths, save_to, *, passwords=None)` | `str` | 合并多个 PDF；**参数名为复数 `passwords`**（`List[str]`，与 `paths` 一一对应，官方示例曾误写为 `password=`） |
| `save_pages_to_images`（6.x） | `xbot.pdf.save_pages_to_images(path, from_page, to_page, save_to_dir, *, password=None, name_prefix='pdf_page_image')` | `List[str]` | 将 PDF 整页渲染导出为图片 |

```python
import xbot

text = xbot.pdf.extract_text(r"D:\report.pdf", 1, 3, password=None)
imgs = xbot.pdf.extract_images(r"D:\report.pdf", 1, 2, r"D:\imgs", name_prefix="page")
sub_pdf = xbot.pdf.extract_pages(r"D:\report.pdf", 1, 2, r"D:\part.pdf")
merged = xbot.pdf.merge_pdfs(
    [r"D:\a.pdf", r"D:\b.pdf"],
    r"D:\merged.pdf",
    passwords=["pwd_a", "pwd_b"],
)
```

---

## 2. `xbot.xzip`（ZIP 压缩与解压）

导入方式：`from xbot import xzip`。

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `zip` | `xzip.zip(file_folder_path, zip_file_path, *, compress_level=5, password=None)` | `None` | `file_folder_path` 多个路径时用空格+双引号拼接，如 `r'"C:\1.txt" "C:\2.txt"'`；`compress_level` 取值 `1~9`（越大压缩率越高，默认 `5`） |
| `unzip` | `xzip.unzip(zip_file_path, unzip_dir_path, *, password=None)` | `None` | **参数名为 `unzip_dir_path`**（官方示例曾误写 `unzip_dir_pat=`）；`password` 为 keyword-only |

```python
from xbot import xzip

xzip.zip(r'"D:\data\a.txt" "D:\data\b.txt"', r"D:\out.zip", compress_level=6, password="secret")
xzip.unzip(r"D:\out.zip", unzip_dir_path=r"D:\extracted", password="secret")
```

---

## 3. `xbot.ado`（ADO 数据库操作）

导入方式：`from xbot import ado`。

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `Database()` | `db = ado.Database()` | `Database` | 创建 ADO 数据库连接实例 |
| `open` | `db.open(conn_str)` | `None` | 通过 ADO 连接字符串打开数据库 |
| `exec` | `db.exec(sql, timeout_seconds=20, result_toString=True)` | `List[Any]` | 执行 SQL 语句，默认超时 20s（6.x 支持 `result_toString` 控制是否转字符串） |
| `exec_many`（6.x） | `db.exec_many(sql, data)` | `Any` | 批量执行参数化 SQL |
| `close` | `db.close()` | `None` | 关闭数据库连接（务必放 `finally` 中） |

```python
from xbot import ado

db = ado.Database()
try:
    db.open(conn_str)
    rows = db.exec("SELECT id, name FROM orders WHERE status = 'NEW'", timeout_seconds=30)
finally:
    db.close()
```

> **提示**：复杂事务、参数化防 SQL 注入或 PostgreSQL / MySQL / SQLite / Oracle 驱动场景，也可直接在「Python包管理」安装 `pymysql` / `psycopg2-binary` / `sqlalchemy` 使用。

---

## 4. `xbot.ftp` 与 `xbot.ftp.FTPBase`（FTP / SFTP 文件传输）

导入方式：`import xbot`（使用 `xbot.ftp.connect(...)`）。

> **安全与语法注意**：
> 1. 官方示例中有变量名笔误（`ftp_instance` 与 `ftp` 混用）及非法 Python 语法 `r'D:\'`（raw string 不能以单个 `\` 结尾），本地目录请写 `'D:\\'` 或 `'D:/download'`。
> 2. 所有 `download_mode` / `upload_mode` / `remote_path` 在真实 SDK 中为 **keyword-only**，请务必使用关键字传参。
> 3. 务必在 `finally` 中调用 `ftp_client.unlogin()` 断开连接。

### 4.1 建立连接：`xbot.ftp.connect`（SDK 实机签名）

```python
ftp_client = xbot.ftp.connect(
    server_ip,
    user_name,
    *,
    server_port=21,
    ispasv=False,              # True 使用被动模式 PASV
    server_kind='FTP',         # 'FTP' / 'SFTP' / 'FTPS'
    login_kind='usePassword',  # 'usePassword' / 私钥方式
    password=None,
    private_key=None,
    timeout=10,
    is_active=False,
)
```

### 4.2 `FTPBase` 全部方法

| 方法 | 真实 SDK 签名 | 返回值 | 说明 |
|---|---|---|---|
| `unlogin` | `ftp.unlogin()` | `None` | 退出登录并断开连接 |
| `get_ftp_files` | `ftp.get_ftp_files(remote_path='')` | `dict` | 返回 `{'remote_files': [...], 'remote_folders': [...]}`；`remote_path=''` 为当前工作目录 |
| `download_file` | `ftp.download_file(local_path, remote_file, *, download_mode='overwrite')` | `None` | 下载单文件；`download_mode`: `'overwrite'` / `'notdownload'` / `'uniquename'` |
| `download_files` | `ftp.download_files(local_path, download_files, *, download_mode='overwrite')` | `None` | 批量下载文件列表 |
| `download_folder` | `ftp.download_folder(local_path, remote_path, *, download_mode='overwrite')` | `None` | 下载单个远程文件夹（含子文件） |
| `download_folders` | `ftp.download_folders(local_path, remote_paths, *, download_mode='overwrite')` | `None` | 批量下载多个远程文件夹 |
| `upload_file` | `ftp.upload_file(local_file, *, remote_path='', upload_mode='overwrite')` | `None` | 上传单文件；`upload_mode`: `'overwrite'` / `'notupload'` / `'uniquename'` |
| `upload_files` | `ftp.upload_files(local_files, *, remote_path='', upload_mode='overwrite')` | `None` | 批量上传本地文件列表 |
| `upload_folder` | `ftp.upload_folder(local_folder, *, remote_path='', upload_mode='overwrite')` | `None` | 上传单个本地文件夹 |
| `upload_folders` | `ftp.upload_folders(local_folders, *, remote_path='', upload_mode='overwrite')` | `None` | 批量上传多个本地文件夹 |
| `change_workspace_path` | `ftp.change_workspace_path(new_remote_path)` | `None` | 切换远程当前工作目录 |
| `delete_file` | `ftp.delete_file(remote_file)` | `None` | 删除当前工作目录下指定文件 |
| `rename_file` | `ftp.rename_file(remote_file, new_name)` | `None` | 重命名远程文件 |
| `create_directory` | `ftp.create_directory(new_remote_path)` | `None` | 创建远程文件夹 |
| `delete_folder` | `ftp.delete_folder(remote_path)` | `None` | 删除远程文件夹 |
| `sendcmd_to_remote`（6.x） | `ftp.sendcmd_to_remote(cmd)` | `Any` | 发送自定义 FTP 指令 |
