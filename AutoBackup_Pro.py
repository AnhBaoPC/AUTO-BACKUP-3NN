import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

try:
    import pyi_splash
    pyi_splash.update_text("Đang tải giao diện...")
except Exception:
    pyi_splash = None

if os.name == "nt":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("AnhBaoIT3NN.USBAUTOBACKUPIT.App.271")
    except Exception:
        pass

# ==============================================================================
# CẤU HÌNH PHIÊN BẢN & REPO GITHUB CHÍNH THỨC
# ==============================================================================
APP_NAME = "USB-A.UTO-B.ACKUP-IT"
APP_VERSION = "2.7.1"
AUTHOR_TAG = "by ANH BAO IT 3NN"

GITHUB_REPO = "AnhBaoPC/AUTO-BACKUP-3NN"
DEFAULT_UPDATE_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

EXT_CATALOG_GROUPS = [
    ("Hệ thống & Cài đặt", [
        ".dll", ".sys", ".drv", ".ocx", ".cpl", ".msi", ".cab", ".msp", ".msu", ".inf", ".cat"
    ]),
    ("File tạm, Rác & Bộ nhớ đệm", [
        ".tmp", ".temp", ".bak", ".old", ".chk", ".dmp", ".gid", ".cache", ".crdownload", ".part"
    ]),
    ("Phím tắt & File ẩn Hệ điều hành", [
        ".lnk", ".url", ".ini", ".db", ".ds_store", ".wer", ".etl"
    ]),
    ("Ảnh đĩa, Máy ảo & Gói nén lớn", [
        ".iso", ".img", ".vmdk", ".vdi", ".vhd", ".vhdx", ".ova", ".ovf", ".gho", ".tib"
    ]),
    ("Nhật ký & File khóa ứng dụng", [
        ".log", ".lck", ".lock", ".swp", ".swo"
    ])
]

ALL_CATALOG_EXTS = [ext for _, items in EXT_CATALOG_GROUPS for ext in items]

# ==============================================================================
# TỪ ĐIỂN ĐA NGÔN NGỮ (MẶC ĐỊNH TIẾNG VIỆT)
# ==============================================================================
LANG_TEXT = {
    "VN": {
        "subtitle": "Sao lưu dữ liệu nhanh chóng, an toàn",
        "nav_home": "🏠  Trang chủ",
        "nav_exts": "🚫  Đuôi file cấm",
        "nav_logs": "📋  Lịch sử & Log",
        "nav_guide": "📖  Hướng dẫn",
        "nav_update": "🔄  Cập nhật",
        "btn_open_log": "📄 Mở File Log",
        "btn_open_err": "⚠️ Mở Log Lỗi",
        "btn_open_dest": "📂 Mở Thư Mục Đã Lưu",
        "btn_open_log_dir": "🗂️ Mở Thư Mục _LOGS",
        "btn_rescan_logs": "🔄 Quét lại Log",
        "btn_goto_logs": "📋 Chi tiết Log ➔",
        "lbl_src": "THƯ MỤC / Ổ ĐĨA NGUỒN (BẮT BUỘC)",
        "lbl_dest": "THƯ MỤC ĐÍCH TRÊN Ổ DI ĐỘNG (BẮT BUỘC)",
        "lbl_pc": "TÊN MÁY / NHÂN VIÊN",
        "btn_browse": "Chọn...",
        "dest_preview_empty": "📁 Lưu kèm tên máy: <Chưa chọn thư mục đích> \\ {pc}",
        "dest_preview_val": "📁 Lưu kèm tên máy: {path}",
        "ext_tab_title": "QUẢN LÝ ĐUÔI FILE KHÔNG CHO PHÉP SAO LƯU",
        "ext_tab_sub": "Tích chọn = Chặn sao lưu  |  Bỏ tích = Tắt tạm thời  |  Mọi thay đổi tự động nhớ khi mở lại phần mềm",
        "btn_add_ext": "+ Thêm đuôi",
        "btn_check_all": "✅ Tích bật tất cả",
        "btn_uncheck_all": "⏸ Bỏ tích tất cả (Tắt tạm)",
        "btn_load_catalog": "📋 Nạp tất cả đuôi mẫu",
        "btn_save_temp": "💾 Lưu tạm (Nhớ trên máy)",
        "btn_export_file": "📤 Xuất thành file",
        "btn_load_ext": "📂 Nạp từ file",
        "log_tab_title": "LỊCH SỬ CÁC ĐỢT BACKUP & NHẬT KÝ CHI TIẾT",
        "log_tab_sub": "Tự động quét toàn bộ các file log cũ và mới trong thư mục _LOGS để đối chiếu nhanh",
        "chk_overwrite_all": "Ghi đè tất cả file (kể cả file chưa thay đổi)",
        "safe_badge_smart": "🛡️ MẶC ĐỊNH: CHÉP FILE MỚI & GHI ĐÈ FILE CÓ SỬA ĐỔI — KHÔNG XÓA FILE ĐÍCH",
        "safe_badge_all": "⚠️ CHẾ ĐỘ GHI ĐÈ TẤT CẢ: GHI ĐÈ TOÀN BỘ 100% FILE TỪ NGUỒN SANG ĐÍCH",
        "stat_scanned": "TỔNG FILE QUÉT",
        "stat_existing": "ĐÃ CÓ SẴN",
        "stat_blocked": "ĐUÔI CẤM BỎ QUA",
        "stat_copied": "ĐÃ CHÉP / CẦN CHÉP",
        "stat_size": "DUNG LƯỢNG (KB)",
        "stat_error": "FILE / THƯ MỤC LỖI",
        "btn_start": "▶  QUÉT & BACKUP NGAY",
        "btn_pause": "⏸  TẠM DỪNG",
        "btn_resume": "▶  TIẾP TỤC CHÉP",
        "btn_stop": "■  DỪNG KHẨN CẤP",
        "pill_need": "Chờ chọn đường dẫn",
        "pill_ready": "Sẵn sàng",
        "pill_running": "Đang sao lưu...",
        "pill_paused": "Đang tạm dừng",
        "status_need_paths": "⚠️ Vui lòng bấm [Chọn...] để chọn đủ Thư mục Nguồn và Thư mục Đích trước khi bắt đầu...",
        "status_ready": "✅ Đã sẵn sàng! Bấm [QUÉT & BACKUP NGAY] để tiến hành sao lưu...",
        "status_scanning": "Đang quét cấu trúc thư mục, lọc đuôi cấm & tính dung lượng...",
        "status_copying": "Đang sao lưu ({pct}%): {copied}/{total} file ({size_done} / {size_total})",
        "status_paused": "⏸ ĐANG TẠM DỪNG ({pct}%) — Bấm 'TIẾP TỤC CHÉP' để sao lưu tiếp...",
        "status_done_ok": "✅ HOÀN TẤT THÀNH CÔNG 100% lúc {time} | Đã chép: {new}/{total} file ({size_done})",
        "status_done_err": "⚠️ HOÀN TẤT (CÓ {err} LỖI) lúc {time} | Chép thành công: {new} file | Bấm 'Chi tiết Log' để kiểm tra!",
        "status_stopped": "■ ĐÃ DỪNG KHẨN CẤP lúc {time} | Đã lưu an toàn {new} file trước khi ngắt.",
        "col_file": "Tên File / Thư Mục (Đầy đủ đuôi mở rộng)",
        "col_size": "Dung lượng",
        "col_status": "Trạng thái",
        "col_time": "Ngày giờ xử lý",
        "tag_new": "Chép mới",
        "tag_overwrite": "Ghi đè",
        "tag_error": "Lỗi copy",
        "session_lbl": "Đợt backup:",
        "err_missing_title": "Chưa chọn đủ Nguồn và Đích",
        "err_missing_msg": "Bạn phải chọn đầy đủ cả [Thư mục / Ổ đĩa Nguồn] và [Thư mục Đích] trước khi bắt đầu sao lưu!",
        "err_no_src": "Thư mục hoặc ổ đĩa Nguồn không tồn tại. Vui lòng chọn lại!",
        "err_same_path": "Thư mục Đích không được trùng hoặc nằm bên trong Thư mục Nguồn!",
        "ext_saved_title": "Đã xuất danh sách đuôi cấm",
        "ext_saved_msg": "Đã xuất {active} đuôi đang chặn (và {paused} đuôi tắt tạm) thành file:\n{path}",
        "no_err_title": "Không có lỗi phát sinh",
        "no_err_msg": "Đợt backup này đã hoàn tất THÀNH CÔNG 100%, không có file hay thư mục nào bị lỗi!",
        "update_latest_title": "Đã là bản mới nhất",
        "update_latest_msg": "Bạn đang sử dụng phiên bản mới nhất (v{ver}).\nNgày phát hành trên GitHub: {rdate}",
        "update_avail_title": "Có bản cập nhật mới v{ver}",
        "update_avail_msg": (
            "• Phiên bản hiện tại : v{cur}\n"
            "• Phiên bản mới      : v{ver}\n"
            "• Ngày up lên GitHub : {rdate}\n"
            "• Tên file tải về    : {fname}\n\n"
            "Nội dung cập nhật:\n{log}\n\n"
            "Bấm 'Cập nhật ngay' để tải file mới, tự xóa bản cũ và mở phiên bản mới."
        ),
        "update_err_title": "Không kiểm tra được cập nhật",
        "btn_ok": "Cập nhật ngay",
        "btn_cancel": "Hủy bỏ",
        "btn_close": "Đóng",
        "guide_title": f"HƯỚNG DẪN SỬ DỤNG & CẬP NHẬT {APP_NAME}",
        "guide_content": (
            "I. QUY TRÌNH SAO LƯU & ĐỐI CHIẾU LỊCH SỬ ĐỢT BACKUP\n"
            "1. Chọn Nguồn & Đích: Phần mềm tự gắn thêm Tên Máy vào thư mục đích và tự nạp lại toàn bộ các đợt backup cũ từ thư mục _LOGS theo tên file chuẩn (VD: LOG_THANH-CONG_ANHBAO-PC_2026-11-30_22-08-20).\n"
            "2. Tab [Lịch sử & Log]: Xem trước trực tiếp nội dung file log, mở File Log bằng Notepad, mở Log Lỗi, mở Thư mục đã lưu hoặc mở thẳng Thư mục _LOGS.\n"
            "3. Tab [Đuôi file cấm]:\n"
            "   • Mặc định nạp tất cả các đuôi hệ thống/rác thường gặp. Tích chọn để chặn, bỏ tích để tắt tạm thời.\n"
            "   • Mọi thay đổi được tự động nhớ trên máy (không tạo file rác cạnh file .exe). Bấm [Xuất thành file] nếu muốn chép cấu hình sang máy khác.\n\n"
            "II. CÁCH ĐÓNG GÓI & UP LÊN GITHUB ĐỂ TỰ CẬP NHẬT KHÔNG LỖI\n"
            f"Kho GitHub: https://github.com/{GITHUB_REPO}\n"
            "• Bước 1: Tăng số APP_VERSION ở đầu file AutoBackup_Pro.py (VD: \"2.7.1\" -> \"2.8.0\") rồi bấm Ctrl + S.\n"
            "• Bước 2: Chạy Build_Portable.bat -> Tự động xuất 2 file vào Release_Portable và đẩy thẳng lên GitHub."
        )
    },
    "EN": {
        "subtitle": "Fast & safe incremental data backup",
        "nav_home": "🏠  Dashboard",
        "nav_exts": "🚫  Blocked Exts",
        "nav_logs": "📋  History & Logs",
        "nav_guide": "📖  User Guide",
        "nav_update": "🔄  Update",
        "btn_open_log": "📄 Open Full Log",
        "btn_open_err": "⚠️ Error Log",
        "btn_open_dest": "📂 Open Saved Folder",
        "btn_open_log_dir": "🗂️ Open _LOGS Folder",
        "btn_rescan_logs": "🔄 Rescan Logs",
        "btn_goto_logs": "📋 View Logs ➔",
        "lbl_src": "SOURCE DRIVE / FOLDER (REQUIRED)",
        "lbl_dest": "PORTABLE DESTINATION FOLDER (REQUIRED)",
        "lbl_pc": "COMPUTER / STAFF TAG",
        "btn_browse": "Browse...",
        "dest_preview_empty": "📁 Destination with PC tag: <Select destination> \\ {pc}",
        "dest_preview_val": "📁 Destination with PC tag: {path}",
        "ext_tab_title": "BLOCKED FILE EXTENSIONS MANAGER",
        "ext_tab_sub": "Checked = Block from backup  |  Unchecked = Temporarily paused  |  All states auto-save without cluttering .exe folder",
        "btn_add_ext": "+ Add Ext",
        "btn_check_all": "✅ Enable All",
        "btn_uncheck_all": "⏸ Uncheck All (Pause)",
        "btn_load_catalog": "📋 Load All Presets",
        "btn_save_temp": "💾 Save Temp (Remember)",
        "btn_export_file": "📤 Export to File",
        "btn_load_ext": "📂 Import File",
        "log_tab_title": "BACKUP SESSIONS HISTORY & LOG VIEWER",
        "log_tab_sub": "Automatically scans all old and new log files inside the _LOGS folder",
        "chk_overwrite_all": "Overwrite all files (including unchanged files)",
        "safe_badge_smart": "🛡️ DEFAULT: APPEND NEW & OVERWRITE MODIFIED FILES — NEVER DELETE DESTINATION",
        "safe_badge_all": "⚠️ FORCE OVERWRITE ALL: OVERWRITING 100% OF FILES FROM SOURCE TO DESTINATION",
        "stat_scanned": "TOTAL SCANNED",
        "stat_existing": "ALREADY EXISTS",
        "stat_blocked": "BLOCKED EXT",
        "stat_copied": "COPIED / TARGET",
        "stat_size": "SIZE (KB)",
        "stat_error": "FAILED ITEMS",
        "btn_start": "▶  SCAN & START BACKUP",
        "btn_pause": "⏸  PAUSE",
        "btn_resume": "▶  RESUME COPY",
        "btn_stop": "■  EMERGENCY STOP",
        "pill_need": "Select paths",
        "pill_ready": "Ready",
        "pill_running": "Backing up...",
        "pill_paused": "Paused",
        "status_need_paths": "⚠️ Please select both Source and Destination folders before starting...",
        "status_ready": "✅ Ready! Click [SCAN & START BACKUP] to begin...",
        "status_scanning": "Scanning directory tree, filtering extensions & calculating size...",
        "status_copying": "Backing up ({pct}%): {copied}/{total} files ({size_done} / {size_total})",
        "status_paused": "⏸ PAUSED ({pct}%) — Click 'RESUME COPY' to continue...",
        "status_done_ok": "✅ COMPLETED 100% SUCCESS at {time} | Copied: {new}/{total} files ({size_done})",
        "status_done_err": "⚠️ COMPLETED WITH {err} ERRORS at {time} | Copied: {new} | Click 'View Logs' to inspect!",
        "status_stopped": "■ EMERGENCY STOPPED at {time} | Safely saved {new} files before aborting.",
        "col_file": "File / Folder Name (With Extension)",
        "col_size": "Size",
        "col_status": "Status",
        "col_time": "Timestamp",
        "tag_new": "New File",
        "tag_overwrite": "Overwritten",
        "tag_error": "Copy Failed",
        "session_lbl": "Backup Session:",
        "err_missing_title": "Source & Destination Required",
        "err_missing_msg": "Please select both [Source Drive/Folder] and [Destination Folder] before starting!",
        "err_no_src": "Source drive or folder does not exist. Please check again!",
        "err_same_path": "Destination folder cannot be the same as or inside the Source folder!",
        "ext_saved_title": "Blocked Extensions Exported",
        "ext_saved_msg": "Exported {active} active blocked extensions ({paused} paused) to:\n{path}",
        "no_err_title": "No Errors Recorded",
        "no_err_msg": "This backup session completed with 100% SUCCESS and zero errors!",
        "update_latest_title": "Up to Date",
        "update_latest_msg": "You are running the latest version (v{ver}).\nGitHub Release Date: {rdate}",
        "update_avail_title": "New Update Available v{ver}",
        "update_avail_msg": (
            "• Current Version  : v{cur}\n"
            "• New Version      : v{ver}\n"
            "• GitHub Upload    : {rdate}\n"
            "• File Name        : {fname}\n\n"
            "Changelog:\n{log}\n\n"
            "Click 'Update Now' to download the new version, delete the old file, and launch."
        ),
        "update_err_title": "Update Check Failed",
        "btn_ok": "Update Now",
        "btn_cancel": "Cancel",
        "btn_close": "Close",
        "guide_title": f"{APP_NAME} USER GUIDE",
        "guide_content": (
            "1. Zero Clutter: Settings are stored in Windows AppData so no extra files appear next to the .exe.\n"
            "2. History & Logs Tab: View all old and new backup logs, inspect contents, or open the _LOGS folder.\n"
            "3. Blocked Exts Tab: Loads all presets by default, remembers check states across restarts, and exports to JSON."
        )
    }
}

# ==============================================================================
# BẢNG MÀU HIỆN ĐẠI (DARK NAVY & CLEAN LIGHT)
# ==============================================================================
THEMES = {
    "DARK": {
        "bg": "#0b1120",
        "sidebar": "#0f172a",
        "card": "#131c31",
        "card_border": "#22304a",
        "input_bg": "#0b1324",
        "fg": "#f8fafc",
        "fg_muted": "#94a3b8",
        "accent": "#2563eb",
        "accent_cyan": "#38bdf8",
        "accent_fg": "#ffffff",
        "btn_neutral": "#1e293b",
        "btn_neutral_fg": "#e2e8f0",
        "safe_bg": "#064e3b",
        "safe_fg": "#34d399",
        "warn_bg": "#451a03",
        "warn_fg": "#fbbf24",
        "green": "#10b981",
        "amber": "#f59e0b",
        "red": "#ef4444",
        "row_err_bg": "#3f151b",
        "table_bg": "#0f172a",
        "table_head": "#1e293b",
        "tooltip_bg": "#1e293b",
        "tooltip_fg": "#f8fafc"
    },
    "LIGHT": {
        "bg": "#f1f5f9",
        "sidebar": "#e2e8f0",
        "card": "#ffffff",
        "card_border": "#cbd5e1",
        "input_bg": "#f8fafc",
        "fg": "#0f172a",
        "fg_muted": "#475569",
        "accent": "#2563eb",
        "accent_cyan": "#0284c7",
        "accent_fg": "#ffffff",
        "btn_neutral": "#e2e8f0",
        "btn_neutral_fg": "#1e293b",
        "safe_bg": "#dcfce7",
        "safe_fg": "#15803d",
        "warn_bg": "#fef3c7",
        "warn_fg": "#b45309",
        "green": "#059669",
        "amber": "#d97706",
        "red": "#dc2626",
        "row_err_bg": "#fee2e2",
        "table_bg": "#ffffff",
        "table_head": "#e2e8f0",
        "tooltip_bg": "#0f172a",
        "tooltip_fg": "#f8fafc"
    }
}


def get_app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_internal_storage_dir() -> str:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or tempfile.gettempdir()
    target = os.path.join(base, "ANH_BAO_IT_3NN", "USB-AUTO-BACKUP-IT")
    os.makedirs(target, exist_ok=True)
    return target


def get_resource_path(filename: str) -> str:
    base_path = getattr(sys, "_MEIPASS", get_app_dir())
    return os.path.join(base_path, filename)


def win_long_path(path_str: str) -> str:
    abs_p = os.path.abspath(path_str)
    if os.name == "nt" and not abs_p.startswith("\\\\?\\"):
        if abs_p.startswith("\\\\"):
            return "\\\\?\\UNC\\" + abs_p[2:]
        return "\\\\?\\" + abs_p
    return abs_p


def format_kb(size_bytes: int) -> str:
    if size_bytes <= 0:
        return "0 KB"
    kb_val = size_bytes / 1024.0
    if kb_val < 10:
        return f"{kb_val:,.2f} KB"
    return f"{kb_val:,.1f} KB"


def format_bytes_human(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes:,} B"
    for unit in ("KB", "MB", "GB", "TB"):
        size_bytes /= 1024.0
        if size_bytes < 1024.0:
            return f"{size_bytes:,.2f} {unit}"
    return f"{size_bytes:,.2f} PB"


def normalize_single_ext(raw_token: str) -> str:
    t = raw_token.strip().lower()
    if not t:
        return ""
    if t.startswith("*."):
        t = t[1:]
    elif not t.startswith("."):
        t = "." + t
    t = re.sub(r'[\\/*?:"<>|\s,;]', "", t)
    return t if len(t) > 1 else ""


def parse_extensions(raw_text: str) -> list[str]:
    tokens = re.split(r"[,;\s]+", raw_text.strip())
    cleaned = []
    seen = set()
    for t in tokens:
        ext = normalize_single_ext(t)
        if ext and ext not in seen:
            seen.add(ext)
            cleaned.append(ext)
    return cleaned


class HoverSizeTooltip:
    def __init__(self, widgets: list[tk.Widget], text_provider, theme: dict):
        self.widgets = widgets
        self.text_provider = text_provider
        self.theme = theme
        self.tip_win = None
        for w in widgets:
            w.bind("<Enter>", self._show, add="+")
            w.bind("<Motion>", self._move, add="+")
            w.bind("<Leave>", self._hide, add="+")

    def _show(self, event=None):
        if self.tip_win:
            return
        self.tip_win = tk.Toplevel(self.widgets[0])
        self.tip_win.wm_overrideredirect(True)
        self.tip_win.attributes("-topmost", True)

        frame = tk.Frame(
            self.tip_win, bg=self.theme["tooltip_bg"],
            highlightbackground=self.theme["accent_cyan"], highlightthickness=1,
            padx=12, pady=8
        )
        frame.pack()

        tk.Label(
            frame, text=self.text_provider(), font=("Consolas", 9, "bold"),
            bg=self.theme["tooltip_bg"], fg=self.theme["tooltip_fg"], justify="left"
        ).pack()
        self._move(event)

    def _move(self, event=None):
        if not self.tip_win or not event:
            return
        self.tip_win.wm_geometry(f"+{event.x_root + 14}+{event.y_root + 18}")

    def _hide(self, event=None):
        if self.tip_win:
            try:
                self.tip_win.destroy()
            except Exception:
                pass
            self.tip_win = None


def create_vn_flag_button(parent, active: bool, border_color: str, command) -> tk.Canvas:
    w, h = 36, 24
    cv = tk.Canvas(
        parent, width=w, height=h,
        bg=border_color if active else parent["bg"],
        highlightthickness=2 if active else 0,
        highlightbackground=border_color,
        cursor="hand2"
    )
    cv.create_rectangle(2, 2, w - 2, h - 2, fill="#da251d", outline="")
    cx, cy = w / 2.0, h / 2.0
    r_outer = 6.8
    r_inner = r_outer * math.sin(math.radians(18)) / math.sin(math.radians(54))
    pts = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        pts.extend([cx + r * math.cos(angle), cy + r * math.sin(angle)])
    cv.create_polygon(pts, fill="#ffff00", outline="")
    cv.bind("<Button-1>", lambda e: command())
    return cv


def create_uk_flag_button(parent, active: bool, border_color: str, command) -> tk.Canvas:
    w, h = 36, 24
    cv = tk.Canvas(
        parent, width=w, height=h,
        bg=border_color if active else parent["bg"],
        highlightthickness=2 if active else 0,
        highlightbackground=border_color,
        cursor="hand2"
    )
    x0, y0, x1, y1 = 2, 2, w - 2, h - 2
    cx, cy = w / 2.0, h / 2.0
    cv.create_rectangle(x0, y0, x1, y1, fill="#012169", outline="")
    cv.create_line(x0, y0, x1, y1, fill="#ffffff", width=4.0)
    cv.create_line(x0, y1, x1, y0, fill="#ffffff", width=4.0)
    cv.create_line(x0, y0, x1, y1, fill="#c8102e", width=1.7)
    cv.create_line(x0, y1, x1, y0, fill="#c8102e", width=1.7)
    cv.create_rectangle(cx - 3.0, y0, cx + 3.0, y1, fill="#ffffff", outline="")
    cv.create_rectangle(x0, cy - 3.0, x1, cy + 3.0, fill="#ffffff", outline="")
    cv.create_rectangle(cx - 1.6, y0, cx + 1.6, y1, fill="#c8102e", outline="")
    cv.create_rectangle(x0, cy - 1.6, x1, cy + 1.6, fill="#c8102e", outline="")
    cv.bind("<Button-1>", lambda e: command())
    return cv


class CustomModal(tk.Toplevel):
    def __init__(self, parent, theme: dict, title: str, message: str,
                 ok_text: str = "OK", cancel_text: str = "", confirm: bool = False,
                 large: bool = False, hero_brand: str = ""):
        super().__init__(parent)
        self.result = False
        self.title(title)
        self.configure(bg=theme["card"])
        self.resizable(large, large)
        self.transient(parent)
        self.grab_set()

        frame = tk.Frame(self, bg=theme["card"], padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        if hero_brand:
            brand_box = tk.Frame(
                frame, bg=theme["input_bg"],
                highlightbackground=theme["accent_cyan"], highlightthickness=1,
                padx=18, pady=12
            )
            brand_box.pack(fill="x", pady=(0, 12))

            spaced_brand = "  ".join(hero_brand.split())
            tk.Label(
                brand_box, text=f"✦  {spaced_brand}  ✦",
                font=("Segoe UI", 19, "bold"),
                fg=theme["accent_cyan"], bg=theme["input_bg"]
            ).pack(anchor="center")

            tk.Label(
                brand_box, text=f"{APP_NAME}  •  v{APP_VERSION}",
                font=("Segoe UI", 9, "bold"),
                fg=theme["fg_muted"], bg=theme["input_bg"]
            ).pack(anchor="center", pady=(2, 0))
        else:
            tk.Label(
                frame, text=title, font=("Segoe UI", 12, "bold"),
                fg=theme["accent_cyan"], bg=theme["card"], anchor="w"
            ).pack(fill="x", pady=(0, 10))

        if large:
            txt_wrap = tk.Frame(frame, bg=theme["input_bg"], padx=2, pady=2)
            txt_wrap.pack(fill="both", expand=True, pady=(0, 16))
            sb = ttk.Scrollbar(txt_wrap)
            sb.pack(side="right", fill="y")
            txt = tk.Text(
                txt_wrap, font=("Segoe UI", 10), bg=theme["input_bg"], fg=theme["fg"],
                relief="flat", wrap="word", width=78, height=20, padx=14, pady=12,
                yscrollcommand=sb.set
            )
            txt.insert("1.0", message)
            txt.configure(state="disabled")
            txt.pack(side="left", fill="both", expand=True)
            sb.config(command=txt.yview)
        else:
            tk.Label(
                frame, text=message, font=("Segoe UI", 10),
                fg=theme["fg"], bg=theme["card"], justify="left", wraplength=480
            ).pack(fill="x", pady=(0, 18))

        btn_row = tk.Frame(frame, bg=theme["card"])
        btn_row.pack(fill="x")

        if confirm:
            tk.Button(
                btn_row, text=cancel_text or "Cancel", font=("Segoe UI", 9, "bold"),
                bg=theme["btn_neutral"], fg=theme["btn_neutral_fg"],
                relief="flat", padx=16, pady=6, cursor="hand2",
                command=self._on_cancel
            ).pack(side="right", padx=(8, 0))

        tk.Button(
            btn_row, text=ok_text, font=("Segoe UI", 9, "bold"),
            bg=theme["accent"], fg=theme["accent_fg"],
            relief="flat", padx=20, pady=6, cursor="hand2",
            command=self._on_ok
        ).pack(side="right")

        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.wait_window()

    def _on_ok(self):
        self.result = True
        self.destroy()

    def _on_cancel(self):
        self.result = False
        self.destroy()


class UpdateDownloadDialog(tk.Toplevel):
    """Cửa sổ hiển thị tiến trình tải bản cập nhật từ GitHub."""
    def __init__(self, parent, theme: dict, remote_ver: str, file_name: str, release_date: str):
        super().__init__(parent)
        self.title(f"Đang cập nhật lên v{remote_ver}")
        self.configure(bg=theme["card"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", lambda: None)

        box = tk.Frame(self, bg=theme["card"], padx=24, pady=20)
        box.pack(fill="both", expand=True)

        tk.Label(
            box, text=f"⬇️  ĐANG TẢI PHIÊN BẢN MỚI v{remote_ver}",
            font=("Segoe UI", 12, "bold"), fg=theme["accent_cyan"], bg=theme["card"], anchor="w"
        ).pack(fill="x", pady=(0, 6))

        tk.Label(
            box, text=f"File tải về: {file_name}   |   Ngày GitHub: {release_date}",
            font=("Segoe UI", 9), fg=theme["fg_muted"], bg=theme["card"], anchor="w"
        ).pack(fill="x", pady=(0, 14))

        self.pbar = ttk.Progressbar(
            box, style="Pro.Horizontal.TProgressbar",
            orient="horizontal", mode="determinate", maximum=100, length=440
        )
        self.pbar.pack(fill="x", pady=(0, 8))

        self.lbl_detail = tk.Label(
            box, text="Đang kết nối tới máy chủ GitHub...",
            font=("Consolas", 9, "bold"), fg=theme["fg"], bg=theme["card"], anchor="w"
        )
        self.lbl_detail.pack(fill="x")

        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def update_progress(self, pct: float, downloaded: int, total: int, speed_bps: float):
        if not self.winfo_exists():
            return
        self.pbar["value"] = min(100.0, pct)
        dl_mb = downloaded / (1024.0 ** 2)
        tot_mb = total / (1024.0 ** 2) if total > 0 else 0.0
        spd_str = f"{speed_bps / (1024.0 ** 2):.2f} MB/s" if speed_bps >= 1024 * 1024 else f"{speed_bps / 1024.0:.0f} KB/s"
        if total > 0:
            self.lbl_detail.config(text=f"Tiến độ: {pct:.1f}%   ({dl_mb:.2f} MB / {tot_mb:.2f} MB)   •   Tốc độ: {spd_str}")
        else:
            self.lbl_detail.config(text=f"Đã tải: {dl_mb:.2f} MB   •   Tốc độ: {spd_str}")


class AutoBackupProApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.app_dir = get_app_dir()
        self.storage_dir = get_internal_storage_dir()
        self.usb_root = os.path.splitdrive(self.app_dir)[0] or "E:"

        self.config_path = os.path.join(self.storage_dir, "backup_config.json")
        self.blocked_ext_path = os.path.join(self.storage_dir, "blocked_extensions.json")

        self.config = self._load_config()
        self.lang = self.config.get("language", "VN")
        self.theme_name = self.config.get("theme", "DARK")

        self.src_var = tk.StringVar(value=self.config.get("last_src_dir", ""))
        self.dest_var = tk.StringVar(value=self.config.get("last_dest_dir", ""))
        self.pc_var = tk.StringVar(value=os.environ.get("COMPUTERNAME", "MAY-A"))
        self.new_ext_var = tk.StringVar(value="")

        self.overwrite_all_var = tk.BooleanVar(value=False)

        self.ext_states: dict[str, bool] = self._load_extension_states()
        self.ext_check_vars: dict[str, tk.BooleanVar] = {}

        self.src_var.trace_add("write", lambda *_: self._on_inputs_changed())
        self.dest_var.trace_add("write", lambda *_: self._on_dest_changed())
        self.pc_var.trace_add("write", lambda *_: self._on_inputs_changed())

        self.active_tab = "HOME"
        self.is_running = False
        self.is_paused = False
        self.stop_flag = False
        self.pause_event = threading.Event()
        self.pause_event.set()

        self.stat_scanned = 0
        self.stat_existing = 0
        self.stat_blocked = 0
        self.stat_target_files = 0
        self.stat_new = 0
        self.stat_error = 0
        self.bytes_to_copy = 0
        self.bytes_copied = 0
        self.progress_pct = 0.0
        self.status_key = "status_ready" if self._has_valid_inputs() else "status_need_paths"
        self.status_kwargs = {}

        self.records: list[tuple[str, str, str, str, str]] = []
        self.session_info: dict[str, dict] = {}
        self.selected_session = tk.StringVar(value="")
        self.selected_session.trace_add("write", lambda *_: self._refresh_log_preview_pane())
        self.latest_saved_dir = ""

        self.root.geometry("1140x755")
        self.root.minsize(1000, 680)
        self._build_ui()

        if pyi_splash is not None:
            try:
                pyi_splash.close()
            except Exception:
                pass

        if self.dest_var.get().strip():
            threading.Thread(
                target=self._scan_existing_logs,
                args=(self.dest_var.get().strip(),),
                daemon=True
            ).start()

        if self.config.get("auto_check_update", True):
            self.root.after(1500, lambda: self.check_for_updates(silent=True))

    def _load_config(self) -> dict:
        cfg = {
            "language": "VN",
            "theme": "DARK",
            "update_manifest_url": DEFAULT_UPDATE_URL,
            "auto_check_update": True,
            "last_src_dir": "",
            "last_dest_dir": ""
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    cfg.update(loaded)
                if "anhbaopc/autobackup" in cfg.get("update_manifest_url", "").lower():
                    cfg["update_manifest_url"] = DEFAULT_UPDATE_URL
                    with open(self.config_path, "w", encoding="utf-8") as f:
                        json.dump(cfg, f, indent=4, ensure_ascii=False)
            except Exception:
                pass
        else:
            try:
                with open(self.config_path, "w", encoding="utf-8") as f:
                    json.dump(cfg, f, indent=4, ensure_ascii=False)
            except Exception:
                pass
        return cfg

    def _save_config(self):
        self.config["language"] = self.lang
        self.config["theme"] = self.theme_name
        self.config["last_src_dir"] = self.src_var.get().strip()
        self.config["last_dest_dir"] = self.dest_var.get().strip()
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _load_extension_states(self, custom_file: str = "") -> dict[str, bool]:
        target_file = custom_file or self.blocked_ext_path
        if os.path.exists(target_file):
            try:
                with open(target_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    states: dict[str, bool] = {}
                    if isinstance(data, dict):
                        if "ext_states" in data and isinstance(data["ext_states"], dict):
                            for raw_k, val in data["ext_states"].items():
                                ext = normalize_single_ext(raw_k)
                                if ext:
                                    states[ext] = bool(val)
                            return states
                        if "blocked_extensions" in data or "disabled_extensions" in data:
                            for ext in parse_extensions(", ".join(data.get("blocked_extensions", []))):
                                states[ext] = True
                            for ext in parse_extensions(", ".join(data.get("disabled_extensions", []))):
                                if ext not in states:
                                    states[ext] = False
                            return states
                    elif isinstance(data, list):
                        for ext in parse_extensions(", ".join(data)):
                            states[ext] = True
                        return states
            except Exception:
                pass

        default_states = {ext: True for ext in ALL_CATALOG_EXTS}
        self._write_extension_states_file(default_states, self.blocked_ext_path)
        return default_states

    def _write_extension_states_file(self, states: dict[str, bool], file_path: str):
        active_list = [ext for ext, enabled in states.items() if enabled]
        paused_list = [ext for ext, enabled in states.items() if not enabled]
        payload = {
            "app": f"{APP_NAME} {AUTHOR_TAG}",
            "updated_at": datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "description": "Trang thai duoi file chan sao luu (ext_states luu chinh xac tung o tich)",
            "ext_states": states,
            "blocked_extensions": active_list,
            "disabled_extensions": paused_list
        }
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _get_active_blocked_exts(self) -> set[str]:
        return {ext for ext, enabled in self.ext_states.items() if enabled}

    def _get_paused_blocked_exts(self) -> list[str]:
        return [ext for ext, enabled in self.ext_states.items() if not enabled]

    def _update_ext_summary_badges(self):
        active_cnt = len(self._get_active_blocked_exts())
        if hasattr(self, "btn_nav_exts"):
            self.btn_nav_exts.config(text=f"{self.tr('nav_exts')} ({active_cnt})")

    def _set_ext_status_flash(self, msg: str):
        if hasattr(self, "lbl_ext_flash") and self.lbl_ext_flash.winfo_exists():
            self.lbl_ext_flash.config(text=msg, fg=self.th["green"])

    def _render_ext_manager_grid(self):
        if not hasattr(self, "ext_grid_inner"):
            return
        for w in self.ext_grid_inner.winfo_children():
            w.destroy()
        self.ext_check_vars.clear()

        th = self.th
        known_in_groups = set()

        def render_group_box(group_title: str, ext_items: list[str]):
            if not ext_items:
                return
            grp = tk.Frame(
                self.ext_grid_inner, bg=th["card"],
                highlightbackground=th["card_border"], highlightthickness=1,
                padx=12, pady=8
            )
            grp.pack(fill="x", pady=(0, 8))

            tk.Label(
                grp, text=f"📁  {group_title}", font=("Segoe UI", 9, "bold"),
                fg=th["accent_cyan"], bg=th["card"], anchor="w"
            ).pack(fill="x", pady=(0, 6))

            cells_wrap = tk.Frame(grp, bg=th["card"])
            cells_wrap.pack(fill="x")

            cols = 5
            for c in range(cols):
                cells_wrap.columnconfigure(c, weight=1, uniform="ext_col")

            for idx, ext in enumerate(ext_items):
                r, c = divmod(idx, cols)
                cell = tk.Frame(cells_wrap, bg=th["input_bg"], padx=8, pady=4)
                cell.grid(row=r, column=c, sticky="ew", padx=4, pady=3)

                var = tk.BooleanVar(value=self.ext_states.get(ext, True))
                self.ext_check_vars[ext] = var

                chk = tk.Checkbutton(
                    cell, text=ext, variable=var,
                    command=lambda x=ext, v=var: self._on_ext_checkbox_toggle(x, v.get()),
                    font=("Consolas", 10, "bold"),
                    fg=th["amber"] if var.get() else th["fg_muted"],
                    bg=th["input_bg"], activebackground=th["input_bg"],
                    activeforeground=th["amber"], selectcolor=th["card"],
                    cursor="hand2", anchor="w"
                )
                chk.pack(side="left", fill="x", expand=True)

                del_btn = tk.Label(
                    cell, text="✕", font=("Segoe UI", 8, "bold"),
                    fg=th["fg_muted"], bg=th["input_bg"], padx=4, cursor="hand2"
                )
                del_btn.pack(side="right")
                del_btn.bind("<Button-1>", lambda e, x=ext: self._delete_ext_from_manager(x))
                del_btn.bind("<Enter>", lambda e, b=del_btn: b.config(fg=th["red"]))
                del_btn.bind("<Leave>", lambda e, b=del_btn: b.config(fg=th["fg_muted"]))

        for g_name, g_exts in EXT_CATALOG_GROUPS:
            present = [e for e in g_exts if e in self.ext_states]
            known_in_groups.update(present)
            render_group_box(g_name, present)

        custom_exts = [e for e in self.ext_states.keys() if e not in known_in_groups]
        if custom_exts:
            render_group_box("Đuôi file tự thêm (Tùy chỉnh)", custom_exts)

        self._update_ext_summary_badges()

    def _on_ext_checkbox_toggle(self, ext: str, is_checked: bool):
        self.ext_states[ext] = bool(is_checked)
        self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
        self._render_ext_manager_grid()
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._set_ext_status_flash(f"✔ Đã tự lưu tạm trạng thái ({ts}) — Tự nhớ khi mở lại phần mềm")

    def _delete_ext_from_manager(self, ext: str):
        if ext in self.ext_states:
            del self.ext_states[ext]
            self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
            self._render_ext_manager_grid()
            self._set_ext_status_flash(f"✔ Đã xóa đuôi {ext} và lưu tạm trạng thái")

    def _add_ext_from_manager(self):
        raw = self.new_ext_var.get().strip()
        if not raw:
            return
        changed = False
        for token in re.split(r"[,;\s]+", raw):
            ext = normalize_single_ext(token)
            if ext:
                self.ext_states[ext] = True
                changed = True
        self.new_ext_var.set("")
        if changed:
            self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
            self._render_ext_manager_grid()
            self._set_ext_status_flash("✔ Đã thêm đuôi mới và lưu tạm trạng thái")

    def _toggle_all_exts(self, state_val: bool):
        for ext in list(self.ext_states.keys()):
            self.ext_states[ext] = state_val
        self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
        self._render_ext_manager_grid()
        self._set_ext_status_flash("✔ Đã cập nhật và lưu tạm trạng thái toàn bộ đuôi file")

    def _populate_full_preset_exts(self):
        for ext in ALL_CATALOG_EXTS:
            if ext not in self.ext_states:
                self.ext_states[ext] = True
        self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
        self._render_ext_manager_grid()
        self._set_ext_status_flash(f"✔ Đã nạp đủ {len(ALL_CATALOG_EXTS)} đuôi file mẫu")

    def _save_temp_ext_ui(self):
        self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
        active_cnt = len(self._get_active_blocked_exts())
        paused_cnt = len(self._get_paused_blocked_exts())
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._set_ext_status_flash(
            f"✅ Đã lưu tạm lúc {ts}: {active_cnt} đuôi đang chặn, {paused_cnt} đuôi tắt tạm (Tự nhớ khi mở lại phần mềm, không tạo file rác)"
        )

    def _export_blocked_ext_file_ui(self):
        default_name = f"blocked_extensions_{datetime.datetime.now().strftime('%Y-%m-%d')}.json"
        save_path = filedialog.asksaveasfilename(
            initialdir=self.app_dir,
            initialfile=default_name,
            title="Xuất danh sách đuôi cấm thành file JSON",
            defaultextension=".json",
            filetypes=[("JSON Config", "*.json"), ("All Files", "*.*")]
        )
        if not save_path:
            return
        self._write_extension_states_file(self.ext_states, save_path)
        CustomModal(
            self.root, self.th,
            self.tr("ext_saved_title"),
            self.tr("ext_saved_msg").format(
                active=len(self._get_active_blocked_exts()),
                paused=len(self._get_paused_blocked_exts()),
                path=save_path
            ),
            ok_text=self.tr("btn_close")
        )

    def _load_blocked_ext_ui(self):
        chosen = filedialog.askopenfilename(
            initialdir=self.app_dir,
            title="Chọn file cấu hình đuôi cấm chép (.json / .txt)",
            filetypes=[("JSON Config", "*.json"), ("Text File", "*.txt"), ("All Files", "*.*")]
        )
        if not chosen:
            return
        try:
            if chosen.lower().endswith(".json"):
                self.ext_states = self._load_extension_states(chosen)
            else:
                with open(chosen, "r", encoding="utf-8") as f:
                    self.ext_states = {e: True for e in parse_extensions(f.read())}
            self._write_extension_states_file(self.ext_states, self.blocked_ext_path)
            self._render_ext_manager_grid()
            self._set_ext_status_flash(f"✅ Đã nạp và nhớ cấu hình từ file: {os.path.basename(chosen)}")
        except Exception as e:
            CustomModal(self.root, self.th, "Lỗi nạp file", str(e), ok_text=self.tr("btn_close"))

    # ==========================================================================
    # TỰ QUÉT & NẠP TOÀN BỘ LỊCH SỬ ĐỢT BACKUP TỪ THƯ MỤC _LOGS
    # ==========================================================================
    def _find_logs_dirs(self, dest_root: str) -> list[str]:
        candidates = []
        if not dest_root:
            return candidates
        norm_dst = os.path.normpath(dest_root.strip())
        for d in (
            os.path.join(norm_dst, "_LOGS"),
            os.path.join(os.path.dirname(norm_dst), "_LOGS"),
        ):
            if os.path.isdir(d) and d not in candidates:
                candidates.append(d)
        return candidates

    def _scan_existing_logs(self, dest_root: str, keep_current_selection: bool = True):
        log_dirs = self._find_logs_dirs(dest_root)
        if not log_dirs:
            return

        found_sessions: list[tuple[float, str, dict]] = []
        seen_labels = set()

        for log_dir in log_dirs:
            base_backup_dir = os.path.dirname(log_dir)
            try:
                for fname in os.listdir(log_dir):
                    if not fname.lower().endswith(".txt"):
                        continue
                    if fname.upper().startswith("ERROR_LOG_"):
                        continue

                    full_log_p = os.path.join(log_dir, fname)
                    lbl = os.path.splitext(fname)[0]
                    if lbl in seen_labels:
                        continue
                    seen_labels.add(lbl)

                    m = re.match(r"^LOG_(?:THANH-CONG|CO-LOI|DUNG-KHAN-CAP)_(.+?)_(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})$", lbl)
                    if m:
                        pc_tag, stamp = m.groups()
                        err_log_p = os.path.join(log_dir, f"ERROR_LOG_{pc_tag}_{stamp}.txt")
                        dest_saved = os.path.join(base_backup_dir, pc_tag)
                        if not os.path.exists(dest_saved):
                            dest_saved = base_backup_dir
                    else:
                        err_log_p = ""
                        dest_saved = base_backup_dir

                    has_err = bool(err_log_p and os.path.exists(err_log_p))
                    try:
                        mtime = os.path.getmtime(full_log_p)
                    except Exception:
                        mtime = 0.0

                    found_sessions.append((mtime, lbl, {
                        "full_log": full_log_p,
                        "err_log": err_log_p if has_err else "",
                        "dest_dir": dest_saved,
                        "has_err": has_err
                    }))
            except Exception:
                continue

        found_sessions.sort(key=lambda x: x[0], reverse=True)

        def _apply_sessions():
            rebuilt: dict[str, dict] = {}
            for _, lbl, info in found_sessions:
                rebuilt[lbl] = info
            for old_lbl, old_info in self.session_info.items():
                if old_lbl not in rebuilt and os.path.exists(old_info.get("full_log", "")):
                    rebuilt[old_lbl] = old_info

            self.session_info = rebuilt
            vals = list(self.session_info.keys())
            if hasattr(self, "cb_sessions") and self.cb_sessions.winfo_exists():
                self.cb_sessions["values"] = vals
            if hasattr(self, "cb_sessions_tab") and self.cb_sessions_tab.winfo_exists():
                self.cb_sessions_tab["values"] = vals

            cur = self.selected_session.get()
            if vals:
                if not keep_current_selection or not cur or cur not in self.session_info:
                    self.selected_session.set(vals[0])
                else:
                    self._refresh_log_preview_pane()

        self.root.after(0, _apply_sessions)

    def _manual_rescan_logs(self):
        dest_val = self.dest_var.get().strip()
        if not dest_val:
            CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))
            return
        threading.Thread(target=self._scan_existing_logs, args=(dest_val, True), daemon=True).start()

    def _open_logs_folder(self):
        dest_root = self.dest_var.get().strip()
        log_dirs = self._find_logs_dirs(dest_root)
        if log_dirs:
            os.startfile(log_dirs[0])
        elif dest_root:
            log_dir = os.path.join(os.path.normpath(dest_root), "_LOGS")
            os.makedirs(log_dir, exist_ok=True)
            os.startfile(log_dir)
        else:
            CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))

    def _refresh_log_preview_pane(self):
        if not hasattr(self, "txt_log_viewer") or not self.txt_log_viewer.winfo_exists():
            return
        sess = self.selected_session.get()
        info = self.session_info.get(sess, {})
        log_file = info.get("full_log", "")

        self.txt_log_viewer.configure(state="normal")
        self.txt_log_viewer.delete("1.0", "end")
        if log_file and os.path.exists(log_file):
            try:
                with open(log_file, "r", encoding="utf-8") as f:
                    content = f.read(120_000)
                self.txt_log_viewer.insert("1.0", content)
            except Exception as e:
                self.txt_log_viewer.insert("1.0", f"Không thể đọc file log: {e}")
        else:
            self.txt_log_viewer.insert("1.0", "Chưa có dữ liệu nhật ký. Hãy chọn Thư mục Đích đã backup hoặc bấm [🔄 Quét lại Log].")
        self.txt_log_viewer.configure(state="disabled")

    def tr(self, key: str) -> str:
        return LANG_TEXT[self.lang].get(key, key)

    @property
    def th(self) -> dict:
        return THEMES[self.theme_name]

    def switch_language(self, new_lang: str):
        if self.lang != new_lang:
            self.lang = new_lang
            self._save_config()
            self._rebuild_ui()

    def switch_theme(self, new_theme: str):
        if self.theme_name != new_theme:
            self.theme_name = new_theme
            self._save_config()
            self._rebuild_ui()

    def switch_tab(self, tab_name: str):
        self.active_tab = tab_name
        th = self.th
        for page in (self.page_home, self.page_exts, self.page_logs):
            page.pack_forget()
        for btn in (self.btn_nav_home, self.btn_nav_exts, self.btn_nav_logs):
            btn.config(bg=th["sidebar"], fg=th["fg_muted"])

        if tab_name == "HOME":
            self.page_home.pack(fill="both", expand=True)
            self.btn_nav_home.config(bg=th["accent"], fg="#ffffff")
        elif tab_name == "EXTS":
            self.page_exts.pack(fill="both", expand=True)
            self.btn_nav_exts.config(bg=th["accent"], fg="#ffffff")
        elif tab_name == "LOGS":
            self.page_logs.pack(fill="both", expand=True)
            self.btn_nav_logs.config(bg=th["accent"], fg="#ffffff")
            if self.dest_var.get().strip():
                threading.Thread(
                    target=self._scan_existing_logs,
                    args=(self.dest_var.get().strip(), True),
                    daemon=True
                ).start()
            self._refresh_log_preview_pane()

    def _rebuild_ui(self):
        cur_tab = self.active_tab
        for widget in self.root.winfo_children():
            widget.destroy()
        self._build_ui()
        if cur_tab != "HOME":
            self.switch_tab(cur_tab)

    def _show_guide(self):
        CustomModal(
            self.root, self.th,
            self.tr("guide_title"),
            self.tr("guide_content"),
            ok_text=self.tr("btn_close"),
            large=True,
            hero_brand=AUTHOR_TAG
        )

    def _on_overwrite_toggled(self):
        if hasattr(self, "lbl_safe_banner") and hasattr(self, "safe_bar"):
            is_all = self.overwrite_all_var.get()
            key = "safe_badge_all" if is_all else "safe_badge_smart"
            bg_c = self.th["warn_bg"] if is_all else self.th["safe_bg"]
            fg_c = self.th["warn_fg"] if is_all else self.th["safe_fg"]
            self.safe_bar.config(bg=bg_c)
            self.lbl_safe_banner.config(text=self.tr(key), bg=bg_c, fg=fg_c)
            self.chk_ovw_widget.config(bg=bg_c, activebackground=bg_c)

    def _compute_target_folder(self, src_raw: str, dest_root: str, pc_raw: str) -> str:
        pc_tag = re.sub(r'[\\/*?:"<>|]', "_", pc_raw.strip() or "MAY-A")
        norm_dest = os.path.normpath(dest_root.strip())
        base_dest_name = os.path.basename(norm_dest).lower()

        if base_dest_name == pc_tag.lower():
            pc_base_dir = norm_dest
        else:
            pc_base_dir = os.path.join(norm_dest, pc_tag)

        if not src_raw.strip():
            return pc_base_dir

        drive, tail = os.path.splitdrive(os.path.normpath(src_raw.strip()))
        if tail in ("", "\\"):
            sub_folder_name = f"O_Dia_{drive.replace(':', '')}"
        else:
            sub_folder_name = os.path.basename(os.path.normpath(src_raw.strip()))

        return os.path.join(pc_base_dir, sub_folder_name)

    def _get_dest_preview_text(self) -> str:
        pc_tag = re.sub(r'[\\/*?:"<>|]', "_", self.pc_var.get().strip() or "MAY-A")
        dest_root = self.dest_var.get().strip()
        if not dest_root:
            return self.tr("dest_preview_empty").format(pc=pc_tag)
        preview_path = self._compute_target_folder(self.src_var.get(), dest_root, pc_tag)
        return self.tr("dest_preview_val").format(path=preview_path)

    def _has_valid_inputs(self) -> bool:
        return bool(self.src_var.get().strip() and self.dest_var.get().strip())

    def _on_dest_changed(self):
        self._on_inputs_changed()
        dest_val = self.dest_var.get().strip()
        if dest_val and os.path.isdir(dest_val):
            threading.Thread(target=self._scan_existing_logs, args=(dest_val, True), daemon=True).start()

    def _on_inputs_changed(self):
        if hasattr(self, "lbl_dest_preview"):
            self.lbl_dest_preview.config(text=self._get_dest_preview_text())

        if self.is_running:
            return
        ready = self._has_valid_inputs()
        if hasattr(self, "btn_start"):
            if ready:
                self.btn_start.config(bg=self.th["accent"], fg="#ffffff")
                if hasattr(self, "lbl_side_pill"):
                    self.lbl_side_pill.config(text=f"●  {self.tr('pill_ready')}", fg=self.th["green"])
                if self.status_key == "status_need_paths":
                    self.status_key = "status_ready"
                    self.lbl_status.config(text=self._format_status(), fg=self.th["accent_cyan"])
            else:
                self.btn_start.config(bg=self.th["btn_neutral"], fg=self.th["fg_muted"])
                if hasattr(self, "lbl_side_pill"):
                    self.lbl_side_pill.config(text=f"●  {self.tr('pill_need')}", fg=self.th["amber"])
                if self.status_key == "status_ready":
                    self.status_key = "status_need_paths"
                    self.lbl_status.config(text=self._format_status(), fg=self.th["amber"])

    def _get_size_tooltip_text(self) -> str:
        b_target = self.bytes_to_copy
        b_done = self.bytes_copied
        kb_t, mb_t, gb_t = b_target / 1024.0, b_target / (1024.0 ** 2), b_target / (1024.0 ** 3)
        kb_d, mb_d, gb_d = b_done / 1024.0, b_done / (1024.0 ** 2), b_done / (1024.0 ** 3)

        if self.lang == "VN":
            match_str = (
                "✅ KHỚP HOÀN TOÀN 100%"
                if (b_target > 0 and b_done == b_target)
                else f"⏳ Chênh lệch / Còn lại: {(b_target - b_done) / 1024.0:,.2f} KB ({(b_target - b_done) / (1024.0 ** 2):,.2f} MB)"
            )
            return (
                "📊 ĐỐI CHIẾU DUNG LƯỢNG CHI TIẾT\n"
                "──────────────────────────────────────────────\n"
                f"• Cần chép (Quét) : {kb_t:,.2f} KB  |  {mb_t:,.2f} MB  |  {gb_t:,.3f} GB ({b_target:,} B)\n"
                f"• Đã chép (Xong)  : {kb_d:,.2f} KB  |  {mb_d:,.2f} MB  |  {gb_d:,.3f} GB ({b_done:,} B)\n"
                "──────────────────────────────────────────────\n"
                f"{match_str}"
            )
        return (
            "📊 DETAILED SIZE COMPARISON\n"
            "──────────────────────────────────────────────\n"
            f"• Target (Scanned): {kb_t:,.2f} KB  |  {mb_t:,.2f} MB  |  {gb_t:,.3f} GB ({b_target:,} B)\n"
            f"• Copied (Done)   : {kb_d:,.2f} KB  |  {mb_d:,.2f} MB  |  {gb_d:,.3f} GB ({b_done:,} B)\n"
            "──────────────────────────────────────────────\n"
            f"{'✅ 100% MATCHED' if (b_target > 0 and b_done == b_target) else f'⏳ Remaining: {(b_target - b_done) / 1024.0:,.2f} KB'}"
        )

    def _fit_stat_font(self, text_val: str, base_size: int = 12) -> tuple:
        length = len(text_val)
        if length >= 18:
            sz = max(8, base_size - 4)
        elif length >= 13:
            sz = max(9, base_size - 2)
        elif length >= 10:
            sz = max(10, base_size - 1)
        else:
            sz = base_size
        return ("Segoe UI", sz, "bold")

    def _build_ui(self):
        th = self.th
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.configure(bg=th["bg"])

        ico_path = get_resource_path("app_icon.ico")
        png_path = get_resource_path("logo.png")
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(default=ico_path)
            except Exception:
                pass
        if os.path.exists(png_path):
            try:
                self._icon_img = tk.PhotoImage(file=png_path)
                self.root.wm_iconphoto(True, self._icon_img)
            except Exception:
                pass

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Pro.Horizontal.TProgressbar",
            troughcolor=th["input_bg"],
            background=th["accent"],
            bordercolor=th["card_border"],
            thickness=12
        )
        style.configure(
            "Pro.Treeview",
            background=th["table_bg"],
            foreground=th["fg"],
            fieldbackground=th["table_bg"],
            borderwidth=0,
            rowheight=24,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Pro.Treeview.Heading",
            background=th["table_head"],
            foreground=th["fg"],
            relief="flat",
            font=("Segoe UI", 9, "bold")
        )
        style.map("Pro.Treeview", background=[("selected", th["accent"])], foreground=[("selected", "#ffffff")])

        shell = tk.Frame(self.root, bg=th["bg"])
        shell.pack(fill="both", expand=True)

        # --- LEFT SIDEBAR ---
        sidebar = tk.Frame(shell, bg=th["sidebar"], width=182, highlightbackground=th["card_border"], highlightthickness=1)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand_top = tk.Frame(sidebar, bg=th["sidebar"], padx=14, pady=14)
        brand_top.pack(fill="x")
        tk.Label(
            brand_top, text="💾  BACKUP IT", font=("Segoe UI", 11, "bold"),
            fg=th["accent_cyan"], bg=th["sidebar"], anchor="w"
        ).pack(fill="x")
        tk.Label(
            brand_top, text=f"Phiên bản v{APP_VERSION}", font=("Segoe UI", 8),
            fg=th["fg_muted"], bg=th["sidebar"], anchor="w"
        ).pack(fill="x")

        nav_wrap = tk.Frame(sidebar, bg=th["sidebar"], padx=10, pady=4)
        nav_wrap.pack(fill="x")

        self.btn_nav_home = tk.Button(
            nav_wrap, text=self.tr("nav_home"), font=("Segoe UI", 9, "bold"),
            bg=th["accent"], fg="#ffffff", relief="flat", anchor="w",
            padx=12, pady=8, cursor="hand2",
            command=lambda: self.switch_tab("HOME")
        )
        self.btn_nav_home.pack(fill="x", pady=(0, 4))

        active_ext_cnt = len(self._get_active_blocked_exts())
        self.btn_nav_exts = tk.Button(
            nav_wrap, text=f"{self.tr('nav_exts')} ({active_ext_cnt})", font=("Segoe UI", 9, "bold"),
            bg=th["sidebar"], fg=th["fg_muted"], relief="flat", anchor="w",
            padx=12, pady=8, cursor="hand2",
            command=lambda: self.switch_tab("EXTS")
        )
        self.btn_nav_exts.pack(fill="x", pady=(0, 4))

        self.btn_nav_logs = tk.Button(
            nav_wrap, text=self.tr("nav_logs"), font=("Segoe UI", 9, "bold"),
            bg=th["sidebar"], fg=th["fg_muted"], relief="flat", anchor="w",
            padx=12, pady=8, cursor="hand2",
            command=lambda: self.switch_tab("LOGS")
        )
        self.btn_nav_logs.pack(fill="x", pady=(0, 4))

        for nav_key, cmd_fn in (
            ("nav_guide", self._show_guide),
            ("nav_update", lambda: self.check_for_updates(silent=False)),
        ):
            btn = tk.Button(
                nav_wrap, text=self.tr(nav_key), font=("Segoe UI", 9, "bold"),
                bg=th["sidebar"], fg=th["fg_muted"],
                activebackground=th["card"], activeforeground=th["fg"],
                relief="flat", anchor="w", padx=12, pady=8, cursor="hand2",
                command=cmd_fn
            )
            btn.pack(fill="x", pady=(0, 4))
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=th["card"], fg=th["fg"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=th["sidebar"], fg=th["fg_muted"]))

        side_bottom = tk.Frame(sidebar, bg=th["sidebar"], padx=10, pady=12)
        side_bottom.pack(side="bottom", fill="x")

        theme_box = tk.Frame(side_bottom, bg=th["input_bg"], padx=2, pady=2)
        theme_box.pack(fill="x", pady=(0, 10))
        for mode_code, mode_lbl in (("DARK", "🌙 Tối" if self.lang == "VN" else "🌙 Dark"),
                                    ("LIGHT", "☀️ Sáng" if self.lang == "VN" else "☀️ Light")):
            active = (self.theme_name == mode_code)
            tk.Button(
                theme_box, text=mode_lbl, font=("Segoe UI", 8, "bold"),
                bg=th["accent"] if active else th["input_bg"],
                fg="#ffffff" if active else th["fg_muted"],
                relief="flat", padx=6, pady=4, cursor="hand2",
                command=lambda m=mode_code: self.switch_theme(m)
            ).pack(side="left", fill="x", expand=True)

        pill_txt = self.tr("pill_ready") if self._has_valid_inputs() else self.tr("pill_need")
        pill_col = th["green"] if self._has_valid_inputs() else th["amber"]
        self.lbl_side_pill = tk.Label(
            side_bottom, text=f"●  {pill_txt}", font=("Segoe UI", 9, "bold"),
            fg=pill_col, bg=th["sidebar"], anchor="w"
        )
        self.lbl_side_pill.pack(fill="x", padx=4)

        # --- MAIN RIGHT CONTAINER ---
        main_area = tk.Frame(shell, bg=th["bg"], padx=16, pady=10)
        main_area.pack(side="right", fill="both", expand=True)

        # TOP HEADER BAR
        top_bar = tk.Frame(main_area, bg=th["bg"])
        top_bar.pack(fill="x", pady=(0, 8))

        title_left = tk.Frame(top_bar, bg=th["bg"])
        title_left.pack(side="left")

        t_row = tk.Frame(title_left, bg=th["bg"])
        t_row.pack(anchor="w")
        tk.Label(t_row, text=APP_NAME, font=("Segoe UI", 15, "bold"), fg=th["fg"], bg=th["bg"]).pack(side="left")
        tk.Label(t_row, text=f" v{APP_VERSION} ", font=("Segoe UI", 8, "bold"), fg="#ffffff", bg=th["accent"], padx=6).pack(side="left", padx=8)

        tk.Label(title_left, text=self.tr("subtitle"), font=("Segoe UI", 9), fg=th["fg_muted"], bg=th["bg"]).pack(anchor="w")

        lang_box = tk.Frame(top_bar, bg=th["card"], padx=6, pady=4, highlightbackground=th["card_border"], highlightthickness=1)
        lang_box.pack(side="right", pady=4)
        create_vn_flag_button(lang_box, self.lang == "VN", th["accent_cyan"], lambda: self.switch_language("VN")).pack(side="left", padx=(0, 5))
        create_uk_flag_button(lang_box, self.lang == "EN", th["accent_cyan"], lambda: self.switch_language("EN")).pack(side="left")

        # ======================================================================
        # VIEW 1: TRANG CHỦ
        # ======================================================================
        self.page_home = tk.Frame(main_area, bg=th["bg"])
        self.page_home.pack(fill="both", expand=True)

        cfg_grid = tk.Frame(self.page_home, bg=th["bg"])
        cfg_grid.pack(fill="x", pady=(0, 6))
        cfg_grid.columnconfigure(0, weight=4)
        cfg_grid.columnconfigure(1, weight=0)
        cfg_grid.columnconfigure(2, weight=5)
        cfg_grid.columnconfigure(3, weight=2)

        c_src = self._card(cfg_grid, f"📁  {self.tr('lbl_src')}")
        c_src.grid(row=0, column=0, sticky="nsew")
        src_row = tk.Frame(c_src, bg=th["card"])
        src_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            src_row, textvariable=self.src_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            src_row, text=f"📂 {self.tr('btn_browse')}", font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["fg"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._browse_source
        ).pack(side="right", padx=(6, 0))

        tk.Label(cfg_grid, text="➔", font=("Segoe UI", 13, "bold"), fg=th["accent_cyan"], bg=th["bg"], padx=6).grid(row=0, column=1)

        c_dst = self._card(cfg_grid, f"🔌  {self.tr('lbl_dest')}")
        c_dst.grid(row=0, column=2, sticky="nsew", padx=(0, 6))
        dst_row = tk.Frame(c_dst, bg=th["card"])
        dst_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            dst_row, textvariable=self.dest_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["accent_cyan"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            dst_row, text=f"📂 {self.tr('btn_browse')}", font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["fg"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._browse_dest
        ).pack(side="right", padx=(6, 0))

        self.lbl_dest_preview = tk.Label(
            c_dst, text=self._get_dest_preview_text(), font=("Segoe UI", 8, "bold"),
            fg=th["green"], bg=th["card"], anchor="w"
        )
        self.lbl_dest_preview.pack(fill="x", pady=(3, 0))

        c_pc = self._card(cfg_grid, f"💻  {self.tr('lbl_pc')}")
        c_pc.grid(row=0, column=3, sticky="nsew")
        tk.Entry(
            c_pc, textvariable=self.pc_var, font=("Segoe UI", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        # THANH CHẾ ĐỘ GHI ĐÈ
        is_all = self.overwrite_all_var.get()
        init_bar_bg = th["warn_bg"] if is_all else th["safe_bg"]
        init_bar_fg = th["warn_fg"] if is_all else th["safe_fg"]

        self.safe_bar = tk.Frame(self.page_home, bg=init_bar_bg, padx=12, pady=6)
        self.safe_bar.pack(fill="x", pady=(0, 6))

        self.lbl_safe_banner = tk.Label(
            self.safe_bar,
            text=self.tr("safe_badge_all" if is_all else "safe_badge_smart"),
            font=("Segoe UI", 8, "bold"), fg=init_bar_fg, bg=init_bar_bg, anchor="w"
        )
        self.lbl_safe_banner.pack(side="left", fill="x", expand=True)

        self.chk_ovw_widget = tk.Checkbutton(
            self.safe_bar,
            text=self.tr("chk_overwrite_all"),
            variable=self.overwrite_all_var,
            command=self._on_overwrite_toggled,
            font=("Segoe UI", 8, "bold"),
            fg="#fbbf24" if self.theme_name == "DARK" else "#92400e",
            bg=init_bar_bg,
            activebackground=init_bar_bg,
            activeforeground="#fbbf24",
            selectcolor=th["input_bg"],
            cursor="hand2"
        )
        self.chk_ovw_widget.pack(side="right")

        # 6 THẺ SỐ LIỆU
        stats_grid = tk.Frame(self.page_home, bg=th["bg"])
        stats_grid.pack(fill="x", pady=(0, 6))
        for i in range(6):
            stats_grid.columnconfigure(i, weight=1, uniform="stat_cols")

        self.lbl_scanned = self._stat_card(stats_grid, 0, self.tr("stat_scanned"), f"{self.stat_scanned:,}", th["fg"])
        self.lbl_existing = self._stat_card(stats_grid, 1, self.tr("stat_existing"), f"{self.stat_existing:,}", th["fg_muted"])
        self.lbl_blocked = self._stat_card(stats_grid, 2, self.tr("stat_blocked"), f"{self.stat_blocked:,}", th["amber"])

        copied_ratio = f"{self.stat_new:,} / {self.stat_target_files:,}"
        self.lbl_copied = self._stat_card(stats_grid, 3, self.tr("stat_copied"), copied_ratio, th["green"])

        size_display = f"{format_kb(self.bytes_copied)} / {format_kb(self.bytes_to_copy)}"
        self.lbl_size, size_box_widgets = self._stat_card(
            stats_grid, 4, self.tr("stat_size"), size_display, th["accent_cyan"], return_widgets=True
        )
        HoverSizeTooltip(size_box_widgets, self._get_size_tooltip_text, th)

        self.lbl_error = self._stat_card(stats_grid, 5, self.tr("stat_error"), f"{self.stat_error:,}", th["red"])

        # THANH TIẾN TRÌNH % + NÚT ĐIỀU KHIỂN + THANH CHỌN TÊN FILE ĐỢT BACKUP
        prog_card = self._card(self.page_home, "")
        prog_card.pack(fill="x", pady=(0, 6))

        top_prog = tk.Frame(prog_card, bg=th["card"])
        top_prog.pack(fill="x", pady=(0, 5))

        init_status_color = th["amber"] if (self.is_paused or not self._has_valid_inputs()) else th["accent_cyan"]
        self.lbl_status = tk.Label(
            top_prog, text=self._format_status(), font=("Segoe UI", 9, "bold"),
            fg=init_status_color, bg=th["card"], anchor="w"
        )
        self.lbl_status.pack(side="left", fill="x", expand=True)

        self.lbl_pct = tk.Label(
            top_prog, text=f"{self.progress_pct:.1f}%", font=("Segoe UI", 11, "bold"),
            fg=th["accent_cyan"], bg=th["card"]
        )
        self.lbl_pct.pack(side="right")

        self.progress = ttk.Progressbar(
            prog_card, style="Pro.Horizontal.TProgressbar",
            orient="horizontal", mode="determinate", maximum=100, value=self.progress_pct
        )
        self.progress.pack(fill="x", pady=(0, 7))

        btn_row = tk.Frame(prog_card, bg=th["card"])
        btn_row.pack(fill="x", pady=(0, 6))

        can_start_visual = (not self.is_running) and self._has_valid_inputs()
        self.btn_start = tk.Button(
            btn_row, text=self.tr("btn_start"), font=("Segoe UI", 10, "bold"),
            bg=th["accent"] if can_start_visual else th["btn_neutral"],
            fg="#ffffff" if can_start_visual else th["fg_muted"],
            relief="flat", padx=18, pady=7, cursor="hand2",
            state="disabled" if self.is_running else "normal",
            command=self.start_backup
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        pause_text = self.tr("btn_resume") if self.is_paused else self.tr("btn_pause")
        pause_bg = th["accent_cyan"] if self.is_paused else (th["amber"] if self.is_running else th["btn_neutral"])
        pause_fg = "#0b1120" if self.is_paused else ("#ffffff" if self.is_running else th["fg_muted"])

        self.btn_pause = tk.Button(
            btn_row, text=pause_text, font=("Segoe UI", 10, "bold"),
            bg=pause_bg, fg=pause_fg, relief="flat", padx=16, pady=7,
            cursor="hand2" if self.is_running else "arrow",
            state="normal" if self.is_running else "disabled",
            command=self.toggle_pause
        )
        self.btn_pause.pack(side="left", padx=(0, 8))

        self.btn_stop = tk.Button(
            btn_row, text=self.tr("btn_stop"), font=("Segoe UI", 10, "bold"),
            bg=th["red"] if self.is_running else th["btn_neutral"],
            fg="#ffffff" if self.is_running else th["fg_muted"],
            relief="flat", padx=16, pady=7,
            cursor="hand2" if self.is_running else "arrow",
            state="normal" if self.is_running else "disabled",
            command=self.stop_backup
        )
        self.btn_stop.pack(side="right")

        quick_bar = tk.Frame(prog_card, bg=th["input_bg"], padx=10, pady=5)
        quick_bar.pack(fill="x")

        tk.Label(quick_bar, text=self.tr("session_lbl"), font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["input_bg"]).pack(side="left")

        tk.Button(
            quick_bar, text=self.tr("btn_goto_logs"), font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg="#ffffff", relief="flat", padx=12, pady=4, cursor="hand2",
            command=lambda: self.switch_tab("LOGS")
        ).pack(side="right", padx=(8, 0))

        self.cb_sessions = ttk.Combobox(
            quick_bar, textvariable=self.selected_session,
            values=list(self.session_info.keys()), state="readonly", font=("Consolas", 9, "bold")
        )
        self.cb_sessions.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # BẢNG NHẬT KÝ FILE CHI TIẾT
        tbl_card = self._card(self.page_home, "")
        tbl_card.pack(fill="both", expand=True)

        tbl_wrap = tk.Frame(tbl_card, bg=th["table_bg"])
        tbl_wrap.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(tbl_wrap, orient="vertical")
        vsb.pack(side="right", fill="y")

        cols = ("file", "size", "status", "time")
        self.tree = ttk.Treeview(tbl_wrap, columns=cols, show="headings", style="Pro.Treeview", yscrollcommand=vsb.set)
        vsb.config(command=self.tree.yview)

        self.tree.heading("file", text=self.tr("col_file"), anchor="w")
        self.tree.heading("size", text=self.tr("col_size"), anchor="e")
        self.tree.heading("status", text=self.tr("col_status"), anchor="w")
        self.tree.heading("time", text=self.tr("col_time"), anchor="center")

        self.tree.column("file", width=420, anchor="w")
        self.tree.column("size", width=105, anchor="e")
        self.tree.column("status", width=165, anchor="w")
        self.tree.column("time", width=155, anchor="center")

        self.tree.tag_configure("new", foreground=th["green"])
        self.tree.tag_configure("overwrite", foreground=th["accent_cyan"])
        self.tree.tag_configure("error", background=th["row_err_bg"], foreground=th["red"])

        self.tree.pack(fill="both", expand=True)

        for rec in self.records[-500:]:
            self.tree.insert("", "end", values=rec[:4], tags=(rec[4],))
        if self.records:
            self.tree.yview_moveto(1.0)

        # ======================================================================
        # VIEW 2: TAB QUẢN LÝ ĐUÔI FILE KHÔNG CHO PHÉP SAO LƯU
        # ======================================================================
        self.page_exts = tk.Frame(main_area, bg=th["bg"])

        ext_hdr = self._card(self.page_exts, "")
        ext_hdr.pack(fill="x", pady=(0, 8))

        tk.Label(
            ext_hdr, text=f"🚫  {self.tr('ext_tab_title')}",
            font=("Segoe UI", 12, "bold"), fg=th["amber"], bg=th["card"], anchor="w"
        ).pack(fill="x")
        tk.Label(
            ext_hdr, text=self.tr("ext_tab_sub"),
            font=("Segoe UI", 8), fg=th["fg_muted"], bg=th["card"], anchor="w"
        ).pack(fill="x", pady=(2, 8))

        ctrl_row1 = tk.Frame(ext_hdr, bg=th["card"])
        ctrl_row1.pack(fill="x", pady=(0, 6))

        ext_in = tk.Entry(
            ctrl_row1, textvariable=self.new_ext_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5, width=18
        )
        ext_in.pack(side="left")
        ext_in.bind("<Return>", lambda e: self._add_ext_from_manager())

        tk.Button(
            ctrl_row1, text=self.tr("btn_add_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._add_ext_from_manager
        ).pack(side="left", padx=(6, 12))

        tk.Button(
            ctrl_row1, text=self.tr("btn_check_all"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["green"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=lambda: self._toggle_all_exts(True)
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            ctrl_row1, text=self.tr("btn_uncheck_all"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["amber"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=lambda: self._toggle_all_exts(False)
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            ctrl_row1, text=self.tr("btn_load_catalog"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["accent_cyan"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._populate_full_preset_exts
        ).pack(side="left")

        ctrl_row2 = tk.Frame(ext_hdr, bg=th["card"])
        ctrl_row2.pack(fill="x")

        tk.Button(
            ctrl_row2, text=self.tr("btn_save_temp"), font=("Segoe UI", 8, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._save_temp_ext_ui
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            ctrl_row2, text=self.tr("btn_export_file"), font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg="#ffffff", relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._export_blocked_ext_file_ui
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            ctrl_row2, text=self.tr("btn_load_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["btn_neutral_fg"], relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._load_blocked_ext_ui
        ).pack(side="left")

        self.lbl_ext_flash = tk.Label(
            ctrl_row2, text="✔ Trạng thái tích được tự động nhớ trên máy (không sinh file rác)",
            font=("Segoe UI", 8, "bold"), fg=th["green"], bg=th["card"], anchor="e"
        )
        self.lbl_ext_flash.pack(side="right", fill="x", expand=True)

        scroll_box = tk.Frame(self.page_exts, bg=th["bg"])
        scroll_box.pack(fill="both", expand=True)

        ext_cv = tk.Canvas(scroll_box, bg=th["bg"], highlightthickness=0)
        ext_sb = ttk.Scrollbar(scroll_box, orient="vertical", command=ext_cv.yview)
        self.ext_grid_inner = tk.Frame(ext_cv, bg=th["bg"])

        self.ext_grid_inner.bind(
            "<Configure>",
            lambda e: ext_cv.configure(scrollregion=ext_cv.bbox("all"))
        )
        win_id = ext_cv.create_window((0, 0), window=self.ext_grid_inner, anchor="nw")
        ext_cv.bind("<Configure>", lambda e: ext_cv.itemconfig(win_id, width=e.width))
        ext_cv.configure(yscrollcommand=ext_sb.set)

        ext_cv.pack(side="left", fill="both", expand=True)
        ext_sb.pack(side="right", fill="y")

        def _on_wheel(event):
            ext_cv.yview_scroll(int(-1 * (event.delta / 120)), "units")

        ext_cv.bind("<Enter>", lambda e: ext_cv.bind_all("<MouseWheel>", _on_wheel))
        ext_cv.bind("<Leave>", lambda e: ext_cv.unbind_all("<MouseWheel>"))

        self._render_ext_manager_grid()

        # ======================================================================
        # VIEW 3: TAB LỊCH SỬ & LOG (ĐẦY ĐỦ FILE CŨ/MỚI + NÚT MỞ THƯ MỤC _LOGS)
        # ======================================================================
        self.page_logs = tk.Frame(main_area, bg=th["bg"])

        log_hdr = self._card(self.page_logs, "")
        log_hdr.pack(fill="x", pady=(0, 8))

        tk.Label(
            log_hdr, text=f"📋  {self.tr('log_tab_title')}",
            font=("Segoe UI", 12, "bold"), fg=th["accent_cyan"], bg=th["card"], anchor="w"
        ).pack(fill="x")
        tk.Label(
            log_hdr, text=self.tr("log_tab_sub"),
            font=("Segoe UI", 8), fg=th["fg_muted"], bg=th["card"], anchor="w"
        ).pack(fill="x", pady=(2, 8))

        log_sel_row = tk.Frame(log_hdr, bg=th["card"])
        log_sel_row.pack(fill="x", pady=(0, 8))

        tk.Label(log_sel_row, text=self.tr("session_lbl"), font=("Segoe UI", 9, "bold"), fg=th["fg"], bg=th["card"]).pack(side="left")

        tk.Button(
            log_sel_row, text=self.tr("btn_rescan_logs"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["accent_cyan"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._manual_rescan_logs
        ).pack(side="right", padx=(8, 0))

        self.cb_sessions_tab = ttk.Combobox(
            log_sel_row, textvariable=self.selected_session,
            values=list(self.session_info.keys()), state="readonly", font=("Consolas", 10, "bold")
        )
        self.cb_sessions_tab.pack(side="left", fill="x", expand=True, padx=(8, 0))

        log_btn_row = tk.Frame(log_hdr, bg=th["card"])
        log_btn_row.pack(fill="x")

        tk.Button(
            log_btn_row, text=self.tr("btn_open_log"), font=("Segoe UI", 9, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=14, pady=6, cursor="hand2",
            command=self._open_selected_full_log
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            log_btn_row, text=self.tr("btn_open_err"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["amber"], relief="flat", padx=14, pady=6, cursor="hand2",
            command=self._open_selected_error_log
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            log_btn_row, text=self.tr("btn_open_log_dir"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["accent_cyan"], relief="flat", padx=14, pady=6, cursor="hand2",
            command=self._open_logs_folder
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            log_btn_row, text=self.tr("btn_open_dest"), font=("Segoe UI", 9, "bold"),
            bg=th["accent"], fg="#ffffff", relief="flat", padx=14, pady=6, cursor="hand2",
            command=self._open_saved_folder
        ).pack(side="left")

        log_view_card = self._card(self.page_logs, "")
        log_view_card.pack(fill="both", expand=True)

        lv_wrap = tk.Frame(log_view_card, bg=th["input_bg"])
        lv_wrap.pack(fill="both", expand=True)

        lv_sb = ttk.Scrollbar(lv_wrap, orient="vertical")
        lv_sb.pack(side="right", fill="y")

        self.txt_log_viewer = tk.Text(
            lv_wrap, font=("Consolas", 9), bg=th["input_bg"], fg=th["fg"],
            relief="flat", wrap="none", padx=12, pady=10, yscrollcommand=lv_sb.set
        )
        self.txt_log_viewer.pack(side="left", fill="both", expand=True)
        lv_sb.config(command=self.txt_log_viewer.yview)

    def _card(self, parent, title: str) -> tk.Frame:
        th = self.th
        c = tk.Frame(parent, bg=th["card"], padx=10, pady=6, highlightbackground=th["card_border"], highlightthickness=1)
        if title:
            tk.Label(c, text=title, font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["card"], anchor="w").pack(fill="x")
        return c

    def _stat_card(self, parent, col: int, title: str, val: str, color: str, return_widgets: bool = False):
        th = self.th
        box = tk.Frame(parent, bg=th["card"], padx=10, pady=6, highlightbackground=th["card_border"], highlightthickness=1)
        box.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 4, 0 if col == 5 else 4))
        t_lbl = tk.Label(box, text=title, font=("Segoe UI", 7, "bold"), fg=th["fg_muted"], bg=th["card"], anchor="w")
        t_lbl.pack(fill="x")
        v_lbl = tk.Label(box, text=val, font=self._fit_stat_font(val, 12), fg=color, bg=th["card"], anchor="w")
        v_lbl.pack(fill="x", pady=(2, 0))
        if return_widgets:
            return v_lbl, [box, t_lbl, v_lbl]
        return v_lbl

    def _format_status(self) -> str:
        tpl = self.tr(self.status_key)
        try:
            return tpl.format(**self.status_kwargs)
        except Exception:
            return tpl

    def _browse_source(self):
        chosen = filedialog.askdirectory(initialdir=self.src_var.get() or "D:\\")
        if chosen:
            self.src_var.set(os.path.normpath(chosen))
            self._save_config()

    def _browse_dest(self):
        chosen = filedialog.askdirectory(initialdir=self.dest_var.get() or self.usb_root)
        if chosen:
            self.dest_var.set(os.path.normpath(chosen))
            self._save_config()

    def _open_saved_folder(self):
        sess = self.selected_session.get()
        info = self.session_info.get(sess, {})
        target = info.get("dest_dir") or self.latest_saved_dir
        if not target and self.dest_var.get().strip():
            target = self._compute_target_folder(self.src_var.get(), self.dest_var.get(), self.pc_var.get())

        if target and os.path.exists(target):
            os.startfile(target)
        elif target:
            os.makedirs(target, exist_ok=True)
            os.startfile(target)
        else:
            CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))

    def _open_selected_full_log(self):
        sess = self.selected_session.get()
        info = self.session_info.get(sess, {})
        log_file = info.get("full_log", "")
        if log_file and os.path.exists(log_file):
            os.startfile(log_file)
        else:
            self._open_logs_folder()

    def _open_selected_error_log(self):
        sess = self.selected_session.get()
        info = self.session_info.get(sess, {})
        err_file = info.get("err_log", "")
        if err_file and os.path.exists(err_file):
            os.startfile(err_file)
        elif sess in self.session_info and not info.get("has_err", False):
            CustomModal(self.root, self.th, self.tr("no_err_title"), self.tr("no_err_msg"), ok_text=self.tr("btn_close"))
        else:
            self._open_logs_folder()

    # ==========================================================================
    # TẠM DỪNG / TIẾP TỤC CHÉP & DỪNG KHẨN CẤP
    # ==========================================================================
    def toggle_pause(self):
        if not self.is_running:
            return
        if not self.is_paused:
            self.is_paused = True
            self.pause_event.clear()
            self.btn_pause.config(text=self.tr("btn_resume"), bg=self.th["accent_cyan"], fg="#0b1120")
            self.lbl_status.config(fg=self.th["amber"])
            if hasattr(self, "lbl_side_pill"):
                self.lbl_side_pill.config(text=f"●  {self.tr('pill_paused')}", fg=self.th["amber"])
            self._set_status("status_paused", pct=f"{self.progress_pct:.1f}")
        else:
            self.is_paused = False
            self.pause_event.set()
            self.btn_pause.config(text=self.tr("btn_pause"), bg=self.th["amber"], fg="#ffffff")
            self.lbl_status.config(fg=self.th["accent_cyan"])
            if hasattr(self, "lbl_side_pill"):
                self.lbl_side_pill.config(text=f"●  {self.tr('pill_running')}", fg=self.th["accent_cyan"])

    def stop_backup(self):
        if self.is_running:
            self.stop_flag = True
            self.is_paused = False
            self.pause_event.set()

    # ==========================================================================
    # QUÉT CẤU TRÚC THƯ MỤC & SAO LƯU BỔ SUNG
    # ==========================================================================
    def start_backup(self):
        if self.is_running:
            return

        src_raw = self.src_var.get().strip()
        dest_root = self.dest_var.get().strip()

        if not src_raw or not dest_root:
            CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))
            return

        if not os.path.exists(win_long_path(src_raw)):
            CustomModal(self.root, self.th, "Lỗi nguồn dữ liệu", self.tr("err_no_src"), ok_text=self.tr("btn_close"))
            return

        src_abs = os.path.abspath(src_raw)
        dst_abs = os.path.abspath(dest_root)
        if dst_abs.lower() == src_abs.lower() or dst_abs.lower().startswith(src_abs.lower().rstrip("\\") + "\\"):
            CustomModal(self.root, self.th, "Lỗi đường dẫn Đích", self.tr("err_same_path"), ok_text=self.tr("btn_close"))
            return

        self._save_config()
        blocked_exts = self._get_active_blocked_exts()
        self._write_extension_states_file(self.ext_states, self.blocked_ext_path)

        force_overwrite_all = bool(self.overwrite_all_var.get())
        pc_tag = re.sub(r'[\\/*?:"<>|]', "_", self.pc_var.get().strip() or "MAY-A")
        final_dest = self._compute_target_folder(src_raw, dest_root, pc_tag)
        log_dir = os.path.join(dest_root, "_LOGS")

        os.makedirs(win_long_path(final_dest), exist_ok=True)
        os.makedirs(win_long_path(log_dir), exist_ok=True)
        self.latest_saved_dir = final_dest

        session_dt = datetime.datetime.now()
        session_time_str = session_dt.strftime("%d/%m/%Y %H:%M:%S")
        file_stamp = session_dt.strftime("%Y-%m-%d_%H-%M-%S")

        self.is_running = True
        self.is_paused = False
        self.stop_flag = False
        self.pause_event.set()

        self.stat_scanned = 0
        self.stat_existing = 0
        self.stat_blocked = 0
        self.stat_target_files = 0
        self.stat_new = 0
        self.stat_error = 0
        self.bytes_to_copy = 0
        self.bytes_copied = 0
        self.progress_pct = 0.0
        self.records.clear()
        for row in self.tree.get_children():
            self.tree.delete(row)

        self.btn_start.config(state="disabled", bg=self.th["btn_neutral"], fg=self.th["fg_muted"])
        self.btn_pause.config(state="normal", text=self.tr("btn_pause"), bg=self.th["amber"], fg="#ffffff", cursor="hand2")
        self.btn_stop.config(state="normal", bg=self.th["red"], fg="#ffffff", cursor="hand2")
        self.lbl_status.config(fg=self.th["accent_cyan"])
        if hasattr(self, "lbl_side_pill"):
            self.lbl_side_pill.config(text=f"●  {self.tr('pill_running')}", fg=self.th["accent_cyan"])
        self._set_status("status_scanning")

        threading.Thread(
            target=self._backup_worker,
            args=(os.path.normpath(src_raw), final_dest, log_dir, pc_tag, session_dt, session_time_str, file_stamp, blocked_exts, force_overwrite_all, 6),
            daemon=True
        ).start()

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.root.after(0, lambda: self.lbl_status.config(text=self._format_status()) if self.lbl_status.winfo_exists() else None)

    def _refresh_counters(self):
        def _upd():
            if not self.lbl_scanned.winfo_exists():
                return
            v_scan = f"{self.stat_scanned:,}"
            v_exist = f"{self.stat_existing:,}"
            v_blk = f"{self.stat_blocked:,}"
            v_cop = f"{self.stat_new:,} / {self.stat_target_files:,}"
            v_sz = f"{format_kb(self.bytes_copied)} / {format_kb(self.bytes_to_copy)}"
            v_err = f"{self.stat_error:,}"

            self.lbl_scanned.config(text=v_scan, font=self._fit_stat_font(v_scan, 12))
            self.lbl_existing.config(text=v_exist, font=self._fit_stat_font(v_exist, 12))
            self.lbl_blocked.config(text=v_blk, font=self._fit_stat_font(v_blk, 12))
            self.lbl_copied.config(text=v_cop, font=self._fit_stat_font(v_cop, 12))
            self.lbl_size.config(text=v_sz, font=self._fit_stat_font(v_sz, 11))
            self.lbl_error.config(text=v_err, font=self._fit_stat_font(v_err, 12))

            self.lbl_pct.config(text=f"{self.progress_pct:.1f}%")
            self.progress["value"] = self.progress_pct
            self.lbl_status.config(text=self._format_status())
        self.root.after(0, _upd)

    def _push_table_row(self, filename_with_ext: str, size_str: str, status_text: str, ts: str, tag: str):
        rec = (filename_with_ext, size_str, status_text, ts, tag)
        self.records.append(rec)

        def _ins():
            if self.tree.winfo_exists():
                self.tree.insert("", "end", values=rec[:4], tags=(tag,))
                self.tree.yview_moveto(1.0)
        self.root.after(0, _ins)

    def _fast_chunked_copy(self, src_lp: str, dst_lp: str):
        chunk_size = 4 * 1024 * 1024  # 4 MB
        completed = False
        try:
            with open(src_lp, "rb") as fsrc, open(dst_lp, "wb") as fdst:
                while True:
                    self.pause_event.wait()
                    if self.stop_flag:
                        raise InterruptedError("Dừng khẩn cấp bởi người dùng")
                    buf = fsrc.read(chunk_size)
                    if not buf:
                        break
                    fdst.write(buf)
            shutil.copystat(src_lp, dst_lp)
            completed = True
        finally:
            if not completed and self.stop_flag and os.path.exists(dst_lp):
                try:
                    os.remove(dst_lp)
                except Exception:
                    pass

    def _backup_worker(self, src_root: str, dst_root: str, log_dir: str, pc_tag: str,
                       session_dt: datetime.datetime, session_time_str: str,
                       file_stamp: str, blocked_exts: set[str], force_overwrite_all: bool, workers: int):
        import concurrent.futures

        skip_dirs = {
            "$recycle.bin", "system volume information", "recovery", "config.msi",
            "windows", "program files", "program files (x86)", "programdata", "temp", "tmp"
        }
        skip_files = {"pagefile.sys", "hiberfil.sys", "swapfile.sys", "thumbs.db", "desktop.ini"}

        tasks = []
        scan_errors = []

        stack = [src_root]
        while stack and not self.stop_flag:
            self.pause_event.wait()
            if self.stop_flag:
                break

            cur_dir = stack.pop()
            rel_dir = os.path.relpath(cur_dir, src_root)
            target_dir = dst_root if rel_dir == "." else os.path.join(dst_root, rel_dir)

            try:
                os.makedirs(win_long_path(target_dir), exist_ok=True)
            except Exception as e:
                ts = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                scan_errors.append((cur_dir, f"Lỗi tạo thư mục đích: {e}", ts))
                self.stat_error += 1
                self._push_table_row(os.path.basename(cur_dir) + "\\", "-", f"{self.tr('tag_error')}: {e}", ts, "error")
                continue

            try:
                with os.scandir(win_long_path(cur_dir)) as entries:
                    for entry in entries:
                        self.pause_event.wait()
                        if self.stop_flag:
                            break
                        name_lower = entry.name.lower()
                        raw_entry_path = os.path.join(cur_dir, entry.name)

                        if entry.is_dir(follow_symlinks=False):
                            if name_lower not in skip_dirs:
                                stack.append(raw_entry_path)
                        elif entry.is_file(follow_symlinks=False):
                            if name_lower in skip_files or entry.name.startswith("~$"):
                                continue

                            self.stat_scanned += 1
                            ext_lower = os.path.splitext(name_lower)[1]
                            if ext_lower in blocked_exts:
                                self.stat_blocked += 1
                                if self.stat_scanned % 250 == 0:
                                    self._refresh_counters()
                                continue

                            try:
                                s_stat = entry.stat(follow_symlinks=False)
                                dst_file = os.path.join(target_dir, entry.name)
                                dst_lp = win_long_path(dst_file)

                                need_copy = False
                                is_overwrite = False
                                if not os.path.exists(dst_lp):
                                    need_copy = True
                                elif force_overwrite_all:
                                    need_copy = True
                                    is_overwrite = True
                                else:
                                    d_stat = os.stat(dst_lp)
                                    if s_stat.st_size != d_stat.st_size or (s_stat.st_mtime - d_stat.st_mtime) > 2.0:
                                        need_copy = True
                                        is_overwrite = True

                                if need_copy:
                                    rel_display = entry.name if rel_dir == "." else os.path.join(rel_dir, entry.name)
                                    tasks.append((raw_entry_path, dst_file, rel_display, s_stat.st_size, is_overwrite))
                                    self.stat_target_files += 1
                                    self.bytes_to_copy += s_stat.st_size
                                else:
                                    self.stat_existing += 1
                            except Exception as e:
                                ts = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                                scan_errors.append((raw_entry_path, str(e), ts))
                                self.stat_error += 1
                                self._push_table_row(entry.name, "-", f"{self.tr('tag_error')}: {e}", ts, "error")

                            if self.stat_scanned % 250 == 0:
                                self._refresh_counters()
            except Exception as e:
                ts = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                scan_errors.append((cur_dir, f"Không đọc được thư mục: {e}", ts))
                self.stat_error += 1
                self._push_table_row(os.path.basename(cur_dir) + "\\", "-", f"{self.tr('tag_error')}: {e}", ts, "error")

        self._refresh_counters()

        lock = threading.Lock()
        total_tasks = len(tasks)
        copied_records = []
        copy_errors = list(scan_errors)

        def copy_one(item):
            src_f, dst_f, rel_disp, f_size, is_ovw = item
            self.pause_event.wait()
            if self.stop_flag:
                return
            ts_now = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            try:
                self._fast_chunked_copy(win_long_path(src_f), win_long_path(dst_f))
                with lock:
                    self.stat_new += 1
                    self.bytes_copied += f_size
                    if self.bytes_to_copy > 0:
                        self.progress_pct = min(100.0, (self.bytes_copied / self.bytes_to_copy) * 100.0)
                    else:
                        self.progress_pct = 100.0

                    tag_code = "overwrite" if is_ovw else "new"
                    status_lbl = self.tr("tag_overwrite") if is_ovw else self.tr("tag_new")
                    copied_records.append((ts_now, status_lbl, src_f, dst_f, f_size))

                    if not self.is_paused:
                        self.status_key = "status_copying"
                        self.status_kwargs = {
                            "pct": f"{self.progress_pct:.1f}",
                            "copied": f"{self.stat_new:,}",
                            "total": f"{total_tasks:,}",
                            "size_done": format_kb(self.bytes_copied),
                            "size_total": format_kb(self.bytes_to_copy)
                        }
                    self._push_table_row(rel_disp, format_kb(f_size), status_lbl, ts_now, tag_code)
                    self._refresh_counters()
            except InterruptedError:
                return
            except Exception as exc:
                with lock:
                    self.stat_error += 1
                    copy_errors.append((src_f, str(exc), ts_now))
                    self._push_table_row(rel_disp, format_kb(f_size), f"{self.tr('tag_error')}: {exc}", ts_now, "error")
                    self._refresh_counters()

        if tasks and not self.stop_flag:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(copy_one, tasks))

        if not self.stop_flag:
            self.progress_pct = 100.0

        end_dt = datetime.datetime.now()
        end_ts = end_dt.strftime("%d/%m/%Y %H:%M:%S")
        duration_sec = int((end_dt - session_dt).total_seconds())
        mins, secs = divmod(duration_sec, 60)
        hours, mins = divmod(mins, 60)
        duration_str = f"{hours:02d} giờ {mins:02d} phút {secs:02d} giây"

        if self.stop_flag:
            result_slug = "DUNG-KHAN-CAP"
            result_title = "DỪNG KHẨN CẤP BỞI NGƯỜI DÙNG"
        elif self.stat_error > 0:
            result_slug = "CO-LOI"
            result_title = f"HOÀN TẤT NHƯNG CÓ {self.stat_error} FILE/THƯ MỤC LỖI"
        else:
            result_slug = "THANH-CONG"
            result_title = "HOÀN TẤT THÀNH CÔNG 100% (KHÔNG CÓ LỖI)"

        session_dropdown_lbl = f"LOG_{result_slug}_{pc_tag}_{file_stamp}"
        full_log_path = os.path.join(log_dir, f"{session_dropdown_lbl}.txt")
        err_log_path = os.path.join(log_dir, f"ERROR_LOG_{pc_tag}_{file_stamp}.txt") if copy_errors else ""

        try:
            with open(full_log_path, "w", encoding="utf-8") as f:
                f.write("====================================================================================================\n")
                f.write(f"  BÁO CÁO NHẬT KÝ SAO LƯU DỮ LIỆU — {APP_NAME} v{APP_VERSION} ({AUTHOR_TAG})\n")
                f.write("====================================================================================================\n\n")

                f.write("I. THÔNG TIN TỔNG QUAN ĐỢT SAO LƯU\n")
                f.write("----------------------------------------------------------------------------------------------------\n")
                f.write(f"  * KẾT QUẢ CHUNG          : {result_title}\n")
                f.write(f"  * Máy tính / Nhân viên   : {pc_tag}\n")
                f.write(f"  * Thời gian bắt đầu      : {session_time_str}\n")
                f.write(f"  * Thời gian kết thúc     : {end_ts}\n")
                f.write(f"  * Tổng thời gian chạy    : {duration_str}\n")
                f.write(f"  * Thư mục / Ổ đĩa Nguồn  : {src_root}\n")
                f.write(f"  * Thư mục Đích đã lưu    : {dst_root}\n")
                f.write(f"  * Chế độ ghi đè          : {'GHI ĐÈ TẤT CẢ 100% FILE' if force_overwrite_all else 'MẶC ĐỊNH (CHÉP MỚI & GHI ĐÈ FILE SỬA ĐỔI)'}\n")
                f.write(f"  * Đuôi file cấm chép     : {', '.join(sorted(blocked_exts)) or '(Không có)'}\n")
                f.write("----------------------------------------------------------------------------------------------------\n")
                f.write(f"  * Tổng file đã quét      : {self.stat_scanned:,} file\n")
                f.write(f"  * Đã có sẵn (Bỏ qua)     : {self.stat_existing:,} file\n")
                f.write(f"  * Bỏ qua do đuôi cấm     : {self.stat_blocked:,} file\n")
                f.write(f"  * Đã chép / Cần chép     : {self.stat_new:,} / {self.stat_target_files:,} file\n")
                f.write(f"  * Dung lượng đã chép     : {format_kb(self.bytes_copied)} ({format_bytes_human(self.bytes_copied)} | {self.bytes_copied:,} Bytes)\n")
                f.write(f"  * File / Thư mục bị lỗi  : {self.stat_error:,} mục\n")
                f.write("====================================================================================================\n\n")

                f.write(f"II. CHI TIẾT CÁC FILE ĐÃ SAO LƯU THÀNH CÔNG ({len(copied_records):,} FILE)\n")
                f.write("    (Mẹo: Bấm Ctrl + F và gõ tên file hoặc tên thư mục để tìm nhanh vị trí đã lưu)\n")
                f.write("====================================================================================================\n")
                if not copied_records:
                    f.write("  (Không có file mới hay file thay đổi nào cần sao lưu trong đợt này)\n")
                else:
                    for idx, (t_item, st_lbl, s_path, d_path, sz_bytes) in enumerate(copied_records, start=1):
                        f.write(f"[STT: {idx:04d}] | Ngày giờ: {t_item} | Trạng thái: {st_lbl} | Dung lượng: {format_kb(sz_bytes)} ({format_bytes_human(sz_bytes)})\n")
                        f.write(f"   + Nguồn : {s_path}\n")
                        f.write(f"   + Đích  : {d_path}\n")
                        f.write("----------------------------------------------------------------------------------------------------\n")

                if copy_errors:
                    f.write(f"\nIII. DANH SÁCH FILE / THƯ MỤC BỊ LỖI ({len(copy_errors):,} MỤC)\n")
                    f.write("====================================================================================================\n")
                    for idx_e, (path_err, reason, t_err) in enumerate(copy_errors, start=1):
                        f.write(f"[LỖI #{idx_e:03d}] | Thời điểm: {t_err}\n")
                        f.write(f"   + Đường dẫn : {path_err}\n")
                        f.write(f"   + Nguyên nhân: {reason}\n")
                        f.write("----------------------------------------------------------------------------------------------------\n")

            if copy_errors and err_log_path:
                with open(err_log_path, "w", encoding="utf-8") as ef:
                    ef.write("====================================================================================================\n")
                    ef.write(f"  NHẬT KÝ CHI TIẾT CÁC FILE / THƯ MỤC LỖI — {APP_NAME} v{APP_VERSION}\n")
                    ef.write("====================================================================================================\n")
                    ef.write(f"  * Thời gian đợt backup : {session_time_str}  -->  {end_ts}\n")
                    ef.write(f"  * Nguồn                : {src_root}\n")
                    ef.write(f"  * Đích                 : {dst_root}\n")
                    ef.write(f"  * Tổng số mục lỗi      : {len(copy_errors):,}\n")
                    ef.write("====================================================================================================\n\n")
                    for idx_e, (path_err, reason, t_err) in enumerate(copy_errors, start=1):
                        ef.write(f"[LỖI #{idx_e:03d}] | Ngày giờ: {t_err}\n")
                        ef.write(f"   + Đường dẫn  : {path_err}\n")
                        ef.write(f"   + Nguyên nhân: {reason}\n")
                        ef.write("----------------------------------------------------------------------------------------------------\n")
        except Exception:
            pass

        def _finish_ui():
            self.is_running = False
            self.is_paused = False

            updated_sessions = {
                session_dropdown_lbl: {
                    "full_log": full_log_path,
                    "err_log": err_log_path,
                    "dest_dir": dst_root,
                    "has_err": bool(copy_errors)
                }
            }
            updated_sessions.update(self.session_info)
            self.session_info = updated_sessions
            vals = list(self.session_info.keys())
            self.selected_session.set(session_dropdown_lbl)
            self.cb_sessions["values"] = vals
            if hasattr(self, "cb_sessions_tab"):
                self.cb_sessions_tab["values"] = vals
            self._refresh_log_preview_pane()

            # Quét lại toàn bộ thư mục _LOGS để gom đủ tất cả các bản log cũ lẫn mới
            dest_root_cur = os.path.dirname(log_dir)
            threading.Thread(target=self._scan_existing_logs, args=(dest_root_cur, True), daemon=True).start()

            can_start_now = self._has_valid_inputs()
            self.btn_start.config(
                state="normal",
                bg=self.th["accent"] if can_start_now else self.th["btn_neutral"],
                fg="#ffffff" if can_start_now else self.th["fg_muted"]
            )
            self.btn_pause.config(state="disabled", text=self.tr("btn_pause"), bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")
            self.btn_stop.config(state="disabled", bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")

            if hasattr(self, "lbl_side_pill"):
                self.lbl_side_pill.config(
                    text=f"●  {self.tr('pill_ready') if can_start_now else self.tr('pill_need')}",
                    fg=self.th["green"] if can_start_now else self.th["amber"]
                )

            if self.stop_flag:
                self.lbl_status.config(fg=self.th["red"])
                self._set_status("status_stopped", time=end_ts, new=f"{self.stat_new:,}")
            elif self.stat_error > 0:
                self.lbl_status.config(fg=self.th["amber"])
                self._set_status("status_done_err", time=end_ts, new=f"{self.stat_new:,}", err=f"{self.stat_error:,}")
            else:
                self.lbl_status.config(fg=self.th["green"])
                self._set_status(
                    "status_done_ok",
                    time=end_ts,
                    new=f"{self.stat_new:,}",
                    total=f"{self.stat_target_files:,}",
                    size_done=format_kb(self.bytes_copied)
                )
            self._refresh_counters()

        self.root.after(0, _finish_ui)

    # ==========================================================================
    # KIỂM TRA & CẬP NHẬT THEO TÊN PHIÊN BẢN + GIAO DIỆN TẢI + TỰ XÓA BẢN CŨ
    # ==========================================================================
    def check_for_updates(self, silent: bool = False):
        url = self.config.get("update_manifest_url", DEFAULT_UPDATE_URL).strip()
        if not url:
            return
        threading.Thread(target=self._update_worker, args=(url, silent), daemon=True).start()

    def _fetch_github_file_date(self, file_path_in_repo: str) -> str:
        import urllib.request

        try:
            api_url = f"https://api.github.com/repos/{GITHUB_REPO}/commits?path={file_path_in_repo}&per_page=1"
            req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                commits = json.loads(resp.read().decode("utf-8"))
                if commits and isinstance(commits, list):
                    iso_dt = commits[0]["commit"]["committer"]["date"]
                    dt_utc = datetime.datetime.strptime(iso_dt, "%Y-%m-%dT%H:%M:%SZ")
                    dt_vn = dt_utc + datetime.timedelta(hours=7)
                    return dt_vn.strftime("%d/%m/%Y %H:%M")
        except Exception:
            pass
        return "Không rõ"

    def _fetch_manifest(self, url: str) -> dict:
        import urllib.request

        urls_to_try = [url]
        if "/main/" in url:
            urls_to_try.append(url.replace("/main/", "/master/"))

        last_err = None
        for u in urls_to_try:
            try:
                if u.startswith(("http://", "https://")):
                    sep = "&" if "?" in u else "?"
                    target_uri = f"{u}{sep}t={int(time.time())}"
                else:
                    target_uri = Path(u).as_uri()
                req = urllib.request.Request(target_uri, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as e:
                last_err = e
        raise last_err

    def _update_worker(self, url: str, silent: bool):
        try:
            data = self._fetch_manifest(url)
            remote_ver = data.get("version", APP_VERSION).strip()
            exe_url = data.get("exe_url", "").strip()
            changelog = data.get("changelog", "")
            release_date = data.get("release_date", "").strip()

            target_fname = data.get("exe_name", "").strip()
            if not target_fname:
                if exe_url:
                    target_fname = os.path.basename(exe_url.split("?")[0])
                if not target_fname or not target_fname.lower().endswith(".exe"):
                    target_fname = f"{APP_NAME}_v{remote_ver}.exe"

            if not release_date:
                release_date = self._fetch_github_file_date(target_fname)

            r_parts = [int(x) for x in remote_ver.split(".")]
            l_parts = [int(x) for x in APP_VERSION.split(".")]

            if r_parts > l_parts and exe_url:
                self.root.after(0, lambda: self._confirm_update(remote_ver, exe_url, target_fname, release_date, changelog))
            elif not silent:
                self.root.after(0, lambda: CustomModal(
                    self.root, self.th,
                    self.tr("update_latest_title"),
                    self.tr("update_latest_msg").format(ver=APP_VERSION, rdate=release_date),
                    ok_text=self.tr("btn_close")
                ))
        except Exception as e:
            if not silent:
                self.root.after(0, lambda: CustomModal(
                    self.root, self.th, self.tr("update_err_title"),
                    f"Lỗi kiểm tra file version.json trên GitHub:\n{e}\n\nHãy đảm bảo bạn đã upload cả file .exe mới và version.json lên GitHub.",
                    ok_text=self.tr("btn_close")
                ))

    def _confirm_update(self, remote_ver: str, exe_url: str, target_fname: str, release_date: str, changelog: str):
        modal = CustomModal(
            self.root, self.th,
            self.tr("update_avail_title").format(ver=remote_ver),
            self.tr("update_avail_msg").format(
                cur=APP_VERSION, ver=remote_ver, rdate=release_date, fname=target_fname, log=changelog
            ),
            ok_text=self.tr("btn_ok"),
            cancel_text=self.tr("btn_cancel"),
            confirm=True
        )
        if modal.result:
            if not getattr(sys, "frozen", False):
                CustomModal(
                    self.root, self.th, "Thông báo",
                    "Bạn đang chạy trực tiếp file .py. Hãy chạy Build_Portable.bat để đóng gói ra file .exe trước khi dùng tính năng tự cập nhật!",
                    ok_text=self.tr("btn_close")
                )
                return
            dlg = UpdateDownloadDialog(self.root, self.th, remote_ver, target_fname, release_date)
            threading.Thread(
                target=self._download_and_replace_exe,
                args=(exe_url, target_fname, dlg),
                daemon=True
            ).start()

    def _download_and_replace_exe(self, exe_url: str, target_fname: str, dlg: UpdateDownloadDialog):
        import urllib.request

        cur_exe = os.path.abspath(sys.executable)
        cur_dir = os.path.dirname(cur_exe)
        new_exe_path = os.path.join(cur_dir, target_fname)
        part_path = new_exe_path + ".part"

        try:
            stamp = int(time.time())
            if exe_url.startswith(("http://", "https://")):
                sep = "&" if "?" in exe_url else "?"
                target_uri = f"{exe_url}{sep}t={stamp}"
            else:
                target_uri = Path(exe_url).as_uri()

            req = urllib.request.Request(target_uri, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                total_size = int(resp.headers.get("Content-Length", "0") or 0)
                downloaded = 0
                start_t = time.time()
                last_ui_t = 0.0

                with open(part_path, "wb") as out_f:
                    while True:
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        out_f.write(chunk)
                        downloaded += len(chunk)
                        now_t = time.time()
                        if now_t - last_ui_t >= 0.08 or (total_size > 0 and downloaded >= total_size):
                            last_ui_t = now_t
                            elapsed = max(0.05, now_t - start_t)
                            speed = downloaded / elapsed
                            pct = (downloaded / total_size * 100.0) if total_size > 0 else 50.0
                            self.root.after(0, lambda p=pct, d=downloaded, t=total_size, s=speed: dlg.update_progress(p, d, t, s))

            with open(part_path, "rb") as chk_f:
                magic = chk_f.read(2)
            if magic != b"MZ" or os.path.getsize(part_path) < 500_000:
                try:
                    os.remove(part_path)
                except Exception:
                    pass
                raise RuntimeError("File tải về từ GitHub không phải file .exe hợp lệ (kiểm tra lại tên file hoặc nhánh main).")

            pid = os.getpid()
            bat_file = os.path.join(tempfile.gettempdir(), f"usb_backup_upd_{stamp}.bat")

            same_file = (os.path.normcase(cur_exe) == os.path.normcase(new_exe_path))
            if same_file:
                swap_cmds = (
                    ":retry_move\n"
                    f'move /y "{part_path}" "{cur_exe}" >nul 2>&1\n'
                    f'if exist "{part_path}" (\n'
                    "    timeout /t 1 /nobreak >nul\n"
                    "    goto retry_move\n"
                    ")\n"
                )
            else:
                swap_cmds = (
                    f'if exist "{new_exe_path}" del /f /q "{new_exe_path}" >nul 2>&1\n'
                    ":retry_move\n"
                    f'move /y "{part_path}" "{new_exe_path}" >nul 2>&1\n'
                    f'if exist "{part_path}" (\n'
                    "    timeout /t 1 /nobreak >nul\n"
                    "    goto retry_move\n"
                    ")\n"
                    f'if exist "{cur_exe}" del /f /q "{cur_exe}" >nul 2>&1\n'
                )

            bat_script = (
                "@echo off\n"
                "set /a tries=0\n"
                ":wait_proc\n"
                f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul\n'
                "if not errorlevel 1 (\n"
                "    set /a tries+=1\n"
                "    if %tries% LSS 20 (\n"
                "        timeout /t 1 /nobreak >nul\n"
                "        goto wait_proc\n"
                "    )\n"
                ")\n"
                "timeout /t 1 /nobreak >nul\n"
                f"{swap_cmds}"
                f'explorer.exe "{new_exe_path}"\n'
                'del /f /q "%~f0"\n'
            )
            with open(bat_file, "w", encoding="utf-8") as f:
                f.write(bat_script)

            clean_env = os.environ.copy()
            for k in list(clean_env.keys()):
                if k.upper().startswith(("_MEIPASS", "_PYI_", "PYTHON")):
                    clean_env.pop(k, None)

            subprocess.Popen(
                ["cmd.exe", "/c", bat_file],
                env=clean_env,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            self.root.after(0, self.root.destroy)

        except Exception as e:
            if os.path.exists(part_path):
                try:
                    os.remove(part_path)
                except Exception:
                    pass

            def _show_err():
                if dlg.winfo_exists():
                    dlg.destroy()
                CustomModal(
                    self.root, self.th, self.tr("update_err_title"),
                    f"Không thể tải bản cập nhật:\n{e}",
                    ok_text=self.tr("btn_close")
                )
            self.root.after(0, _show_err)


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoBackupProApp(root)
    root.mainloop()