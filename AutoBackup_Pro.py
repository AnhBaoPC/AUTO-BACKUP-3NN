import concurrent.futures
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
import urllib.request

# ==============================================================================
# CẤU HÌNH PHIÊN BẢN & REPO GITHUB CHÍNH THỨC
# (Mỗi lần sửa code, tăng số APP_VERSION lên VD: "2.1.1", "2.2.0")
# ==============================================================================
APP_NAME = "AUTO BACKUP PRO"
APP_VERSION = "2.1.0"
AUTHOR_TAG = "BY ANH BẢO PC"

GITHUB_REPO = "AnhBaoPC/AUTO-BACKUP-3NN"
DEFAULT_UPDATE_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

# ==============================================================================
# TỪ ĐIỂN ĐA NGÔN NGỮ (MẶC ĐỊNH TIẾNG VIỆT)
# ==============================================================================
LANG_TEXT = {
    "VN": {
        "subtitle": "CÔNG CỤ SAO LƯU BỔ SUNG & ĐỒNG BỘ CẤU TRÚC THƯ MỤC",
        "btn_guide": "📖 Hướng dẫn",
        "btn_update": "🔄 Cập nhật",
        "btn_open_dest": "📂 Mở ổ Backup",
        "btn_open_err": "⚠️ Mở Log Lỗi",
        "lbl_src": "THƯ MỤC / Ổ ĐĨA NGUỒN (VD: D:\\ HOẶC THƯ MỤC BẤT KỲ)",
        "lbl_dest": "THƯ MỤC ĐÍCH TRÊN Ổ CỨNG DI ĐỘNG",
        "lbl_pc": "TÊN MÁY / NHÂN VIÊN",
        "btn_browse": "Chọn...",
        "safe_badge": "🛡️ CHẾ ĐỘ AN TOÀN: CHỈ GHI THÊM & GHI ĐÈ — TUYỆT ĐỐI KHÔNG XÓA FILE ĐÍCH (TỐI ƯU ĐA LUỒNG TỰ ĐỘNG)",
        "stat_scanned": "TỔNG FILE QUÉT",
        "stat_existing": "ĐÃ CÓ SẴN (BỎ QUA)",
        "stat_new": "CHÉP MỚI / GHI ĐÈ",
        "stat_size": "DUNG LƯỢNG CẦN CHÉP",
        "stat_error": "FILE / THƯ MỤC LỖI",
        "btn_start": "▶  QUÉT & BACKUP BỔ SUNG NGAY",
        "btn_pause": "⏸  TẠM DỪNG",
        "btn_resume": "▶  TIẾP TỤC CHÉP",
        "btn_stop": "■  DỪNG KHẨN CẤP",
        "status_ready": "Sẵn sàng quét cấu trúc thư mục và đối chiếu dữ liệu...",
        "status_scanning": "Đang quét cấu trúc thư mục & tính toán dung lượng cần chép...",
        "status_copying": "Đang sao lưu bổ sung ({pct}%): {copied}/{total} file ({size_done} / {size_total})",
        "status_paused": "⏸ ĐANG TẠM DỪNG ({pct}%) — Bấm 'TIẾP TỤC CHÉP' để sao lưu tiếp...",
        "status_done": "Hoàn tất đợt backup lúc {time} | Chép mới/Ghi đè: {new} file | Lỗi: {err} file",
        "status_stopped": "■ ĐÃ DỪNG KHẨN CẤP lúc {time} | Đã lưu {new} file trước khi ngắt.",
        "status_updating": "Đang tải bản cập nhật v{ver} từ GitHub, vui lòng chờ...",
        "col_file": "Tên File / Thư Mục (Đầy đủ đuôi mở rộng)",
        "col_size": "Dung lượng",
        "col_status": "Trạng thái",
        "col_time": "Ngày giờ xử lý",
        "tag_new": "Chép mới",
        "tag_overwrite": "Ghi đè (File mới hơn)",
        "tag_error": "Lỗi copy",
        "session_lbl": "Đợt backup:",
        "err_no_src": "Thư mục hoặc ổ đĩa nguồn không tồn tại. Vui lòng kiểm tra lại!",
        "update_latest_title": "Đã là bản mới nhất",
        "update_latest_msg": "Bạn đang sử dụng phiên bản mới nhất (v{ver}).",
        "update_avail_title": "Có bản cập nhật mới v{ver}",
        "update_avail_msg": "Phiên bản hiện tại: v{cur}  →  Mới: v{ver}\n\nNội dung cập nhật:\n{log}\n\nBấm 'Đồng ý' để tự tải bản mới, hoặc 'Hủy bỏ' để dùng tiếp bản hiện tại.",
        "update_err_title": "Không kiểm tra được cập nhật",
        "btn_ok": "Đồng ý",
        "btn_cancel": "Hủy bỏ",
        "btn_close": "Đóng",
        "guide_title": "HƯỚNG DẪN SỬ DỤNG & CẬP NHẬT GITHUB",
        "guide_content": (
            "I. HƯỚNG DẪN SAO LƯU DỮ LIỆU AN TOÀN\n"
            "1. Chọn Nguồn dữ liệu: Bấm nút [Chọn...] ở ô Nguồn để chọn nguyên ổ đĩa D:\\ hoặc một thư mục bất kỳ trên máy khách.\n"
            "2. Chọn Thư mục Đích: Bấm nút [Chọn...] ở ô Đích để trỏ vào thư mục chứa backup trên ổ cứng di động (mặc định tự nhận ổ chứa file .exe).\n"
            "3. Nhập Tên Máy / Nhân Viên: Phần mềm tự tạo thư mục con theo tên máy và giữ nguyên 100% cấu trúc thư mục bên trong.\n"
            "4. Cơ chế An toàn tuyệt đối:\n"
            "   • Phần mềm chỉ CHÉP THÊM file mới và GHI ĐÈ file có nội dung mới hơn.\n"
            "   • Tuyệt đối KHÔNG BAO GIỜ XÓA bất kỳ file hay thư mục nào đã có trên ổ cứng di động.\n"
            "   • Hỗ trợ đầy đủ tên file tiếng Việt có dấu, ký tự đặc biệt (#, &, %, ngoặc...) và đường dẫn dài trên Windows.\n"
            "5. Điều khiển linh hoạt:\n"
            "   • [Tạm dừng / Tiếp tục chép]: Tạm ngưng tiến trình copy bất cứ lúc nào và bấm Tiếp tục để chép nối tiếp không cần quét lại.\n"
            "   • [Dừng khẩn cấp]: Ngắt ngay lập tức quá trình sao lưu, tự hủy file đang chép dở để tránh lỗi file và xuất log đến thời điểm dừng.\n"
            "   • [Mở Log Lỗi]: Xem danh sách chi tiết các file đang mở hoặc bị khóa quyền kèm ngày giờ chính xác.\n\n"
            "II. HƯỚNG DẪN SỬA CODE & ĐẨY BẢN CẬP NHẬT LÊN GITHUB\n"
            f"Kho lưu trữ cấu hình sẵn: https://github.com/{GITHUB_REPO}\n"
            "Mỗi khi bạn chỉnh sửa code trong file AutoBackup_Pro.py:\n"
            "• Bước 1: Mở file AutoBackup_Pro.py, tìm dòng APP_VERSION ở đầu file và tăng số phiên bản lên (ví dụ: từ \"2.1.0\" thành \"2.1.1\"), sau đó bấm Ctrl + S.\n"
            "• Bước 2: Chạy file Build_Portable.bat để xuất ra 2 file mới trong thư mục Release_Portable là:\n"
            "     1) AutoBackup_Pro.exe\n"
            "     2) version.json\n"
            "• Bước 3: Mở trang GitHub của bạn trên trình duyệt → bấm [Add file] → [Upload files] → kéo thả đè cả 2 file trên vào và bấm nút xanh [Commit changes].\n"
            "• Bước 4: Khi cắm ổ cứng di động vào máy tính có mạng và mở app, phần mềm sẽ tự báo có phiên bản mới để bạn bấm [Đồng ý] tự cập nhật hoặc [Hủy bỏ] để dùng tiếp bản hiện tại."
        )
    },
    "EN": {
        "subtitle": "INCREMENTAL FOLDER STRUCTURE BACKUP UTILITY",
        "btn_guide": "📖 Guide",
        "btn_update": "🔄 Update",
        "btn_open_dest": "📂 Open Backup",
        "btn_open_err": "⚠️ Error Log",
        "lbl_src": "SOURCE DRIVE / FOLDER (E.G. D:\\ OR SPECIFIC FOLDER)",
        "lbl_dest": "PORTABLE DESTINATION FOLDER",
        "lbl_pc": "COMPUTER / STAFF TAG",
        "btn_browse": "Browse...",
        "safe_badge": "🛡️ SAFE MODE: APPEND & OVERWRITE ONLY — NEVER DELETE DESTINATION FILES (AUTO-OPTIMIZED I/O)",
        "stat_scanned": "TOTAL SCANNED",
        "stat_existing": "ALREADY EXISTS",
        "stat_new": "NEW / OVERWRITE",
        "stat_size": "SIZE TO COPY",
        "stat_error": "FAILED ITEMS",
        "btn_start": "▶  SCAN & START INCREMENTAL BACKUP",
        "btn_pause": "⏸  PAUSE",
        "btn_resume": "▶  RESUME COPY",
        "btn_stop": "■  EMERGENCY STOP",
        "status_ready": "Ready to scan directory structure and compare files...",
        "status_scanning": "Scanning directory tree & calculating size to copy...",
        "status_copying": "Backing up ({pct}%): {copied}/{total} files ({size_done} / {size_total})",
        "status_paused": "⏸ PAUSED ({pct}%) — Click 'RESUME COPY' to continue...",
        "status_done": "Backup finished at {time} | Copied/Overwritten: {new} | Failed: {err}",
        "status_stopped": "■ EMERGENCY STOPPED at {time} | Saved {new} files before aborting.",
        "status_updating": "Downloading update v{ver} from GitHub, please wait...",
        "col_file": "File / Folder Name (With Extension)",
        "col_size": "Size",
        "col_status": "Status",
        "col_time": "Timestamp",
        "tag_new": "New File",
        "tag_overwrite": "Overwritten",
        "tag_error": "Copy Failed",
        "session_lbl": "Backup Session:",
        "err_no_src": "Source drive or folder does not exist. Please check again!",
        "update_latest_title": "Up to Date",
        "update_latest_msg": "You are running the latest version (v{ver}).",
        "update_avail_title": "New Update Available v{ver}",
        "update_avail_msg": "Current: v{cur}  →  New: v{ver}\n\nChangelog:\n{log}\n\nClick 'Update Now' to install, or 'Cancel' to keep using current version.",
        "update_err_title": "Update Check Failed",
        "btn_ok": "Update Now",
        "btn_cancel": "Cancel",
        "btn_close": "Close",
        "guide_title": "USER MANUAL & GITHUB AUTO-UPDATE GUIDE",
        "guide_content": (
            "I. HOW TO PERFORM SAFE INCREMENTAL BACKUPS\n"
            "1. Select Source:
