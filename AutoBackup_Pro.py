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

# Bắt buộc Windows nhận diện icon riêng của ứng dụng trên thanh Taskbar bên dưới
if os.name == "nt":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("AnhBaoIT3NN.USBAUTOBACKUPIT.App.240")
    except Exception:
        pass

# ==============================================================================
# CẤU HÌNH PHIÊN BẢN & REPO GITHUB CHÍNH THỨC
# (Mỗi lần sửa code, tăng số APP_VERSION lên VD: "2.4.1", "2.5.0")
# ==============================================================================
APP_NAME = "USB-A.UTO-B.ACKUP-IT"
APP_VERSION = "2.4.0"
AUTHOR_TAG = "by ANH BAO IT 3NN"

GITHUB_REPO = "AnhBaoPC/AUTO-BACKUP-3NN"
DEFAULT_UPDATE_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"
DEFAULT_BLOCKED_EXTS = [".dll", ".sys", ".tmp", ".bak", ".lnk", ".msi", ".cab"]

# ==============================================================================
# TỪ ĐIỂN ĐA NGÔN NGỮ (MẶC ĐỊNH TIẾNG VIỆT)
# ==============================================================================
LANG_TEXT = {
    "VN": {
        "subtitle": "CÔNG CỤ SAO LƯU BỔ SUNG & ĐỒNG BỘ CẤU TRÚC THƯ MỤC",
        "btn_guide": "📖 Hướng dẫn",
        "btn_update": "🔄 Cập nhật",
        "btn_open_log": "📄 Mở File Log",
        "btn_open_err": "⚠️ Mở Log Lỗi",
        "btn_open_dest": "📂 Mở Thư Mục Đã Lưu",
        "lbl_src": "1. THƯ MỤC / Ổ ĐĨA NGUỒN (BẮT BUỘC CHỌN)",
        "lbl_dest": "2. THƯ MỤC ĐÍCH TRÊN Ổ DI ĐỘNG (BẮT BUỘC CHỌN)",
        "lbl_pc": "3. TÊN MÁY / NHÂN VIÊN",
        "btn_browse": "Chọn...",
        "dest_preview_empty": "📁 Lưu kèm tên máy: <Chưa chọn thư mục đích> \\ {pc}",
        "dest_preview_val": "📁 Lưu kèm tên máy: {path}",
        "lbl_blocked": "🚫 ĐUÔI FILE KHÔNG CHO PHÉP CHÉP (BẤM VÀO THẺ ĐỂ XÓA):",
        "btn_add_ext": "+ Thêm",
        "btn_save_ext": "💾 Lưu file",
        "btn_load_ext": "📂 Nạp file",
        "chk_overwrite": "Cho phép ghi đè file cũ (khi file nguồn có chỉnh sửa hoặc tăng/giảm dung lượng)",
        "safe_badge_no_ovw": "🛡️ CHẾ ĐỘ AN TOÀN: CHỈ GHI THÊM FILE MỚI — KHÔNG GHI ĐÈ FILE CŨ & KHÔNG XÓA FILE ĐÍCH",
        "safe_badge_ovw": "🛡️ CHẾ ĐỘ AN TOÀN: GHI THÊM & GHI ĐÈ FILE CŨ (KHI SỬA / ĐỔI DUNG LƯỢNG) — KHÔNG XÓA FILE ĐÍCH",
        "stat_scanned": "TỔNG FILE QUÉT",
        "stat_existing": "ĐÃ CÓ SẴN",
        "stat_blocked": "ĐUÔI CẤM BỎ QUA",
        "stat_copied": "ĐÃ CHÉP / CẦN CHÉP",
        "stat_size": "DUNG LƯỢNG (KB)",
        "stat_error": "FILE / THƯ MỤC LỖI",
        "btn_start": "▶  QUÉT & BACKUP BỔ SUNG NGAY",
        "btn_pause": "⏸  TẠM DỪNG",
        "btn_resume": "▶  TIẾP TỤC CHÉP",
        "btn_stop": "■  DỪNG KHẨN CẤP",
        "status_need_paths": "⚠️ Vui lòng bấm [Chọn...] để chọn đủ Thư mục Nguồn và Thư mục Đích trước khi bắt đầu...",
        "status_ready": "✅ Đã sẵn sàng! Bấm [QUÉT & BACKUP BỔ SUNG NGAY] để tiến hành sao lưu...",
        "status_scanning": "Đang quét cấu trúc thư mục, lọc đuôi cấm & tính dung lượng...",
        "status_copying": "Đang sao lưu ({pct}%): {copied}/{total} file ({size_done} / {size_total})",
        "status_paused": "⏸ ĐANG TẠM DỪNG ({pct}%) — Bấm 'TIẾP TỤC CHÉP' để sao lưu tiếp...",
        "status_done_ok": "✅ HOÀN TẤT THÀNH CÔNG 100% lúc {time} | Đã chép: {new}/{total} file ({size_done})",
        "status_done_err": "⚠️ HOÀN TẤT (CÓ {err} LỖI) lúc {time} | Chép thành công: {new} file | Bấm 'Mở Log Lỗi' để kiểm tra!",
        "status_stopped": "■ ĐÃ DỪNG KHẨN CẤP lúc {time} | Đã lưu an toàn {new} file trước khi ngắt.",
        "status_updating": "Đang tải bản cập nhật v{ver} từ GitHub, vui lòng chờ...",
        "col_file": "Tên File / Thư Mục (Đầy đủ đuôi mở rộng)",
        "col_size": "Dung lượng",
        "col_status": "Trạng thái",
        "col_time": "Ngày giờ xử lý",
        "tag_new": "Chép mới",
        "tag_overwrite": "Ghi đè (File mới hơn)",
        "tag_error": "Lỗi copy",
        "session_lbl": "Đợt backup:",
        "err_missing_title": "Chưa chọn đủ Nguồn và Đích",
        "err_missing_msg": "Bạn phải chọn đầy đủ cả [Thư mục / Ổ đĩa Nguồn] và [Thư mục Đích] trước khi bắt đầu sao lưu!",
        "err_no_src": "Thư mục hoặc ổ đĩa Nguồn không tồn tại. Vui lòng chọn lại!",
        "err_same_path": "Thư mục Đích không được trùng hoặc nằm bên trong Thư mục Nguồn!",
        "ext_saved_title": "Đã lưu danh sách đuôi cấm chép",
        "ext_saved_msg": "Đã lưu {count} đuôi mở rộng bị chặn vào file:\n{path}\n\nChép file này đặt cạnh file .exe trên ổ di động để tự động áp dụng cho mọi máy tính khác.",
        "no_err_title": "Không có lỗi phát sinh",
        "no_err_msg": "Đợt backup này đã hoàn tất THÀNH CÔNG 100%, không có file hay thư mục nào bị lỗi!",
        "update_latest_title": "Đã là bản mới nhất",
        "update_latest_msg": "Bạn đang sử dụng phiên bản mới nhất (v{ver}).",
        "update_avail_title": "Có bản cập nhật mới v{ver}",
        "update_avail_msg": "Phiên bản hiện tại: v{cur}  →  Mới: v{ver}\n\nNội dung cập nhật:\n{log}\n\nBấm 'Đồng ý' để tự tải bản mới, hoặc 'Hủy bỏ' để dùng tiếp bản hiện tại.",
        "update_err_title": "Không kiểm tra được cập nhật",
        "btn_ok": "Đồng ý",
        "btn_cancel": "Hủy bỏ",
        "btn_close": "Đóng",
        "guide_title": f"HƯỚNG DẪN SỬ DỤNG {APP_NAME}",
        "guide_content": (
            "I. QUY TRÌNH SAO LƯU AN TOÀN & KIỂM TRA FILE LOG\n"
            "1. Chọn Nguồn & Đích (Bắt buộc):\n"
            "   • Bấm [Chọn...] ở ô Nguồn (VD: D:\\) và ô Đích trên ổ cứng di động.\n"
            "   • Phần mềm tự gắn thêm Tên Máy Tính vào thư mục đích và hiển thị ngay dòng xem trước bên dưới để bạn dễ kiểm tra.\n"
            "2. Tùy chọn Ghi đè file cũ (Mặc định tắt):\n"
            "   • Khi KHÔNG tích: Phần mềm chỉ chép thêm file mới chưa có, không đụng tới file cũ trên ổ đích.\n"
            "   • Khi TÍCH chọn: Tự động ghi đè những file cũ mà bên nguồn có chỉnh sửa hoặc tăng/giảm dung lượng.\n"
            "3. Quản lý đuôi file không cho phép chép:\n"
            "   • Bấm trực tiếp vào thẻ đuôi bất kỳ (VD: .dll ✕) để xóa khỏi danh sách chặn.\n"
            "   • Gõ đuôi mới vào ô bên cạnh (VD: .exe hoặc iso) rồi bấm [+ Thêm] hoặc phím Enter.\n"
            "   • Bấm [Lưu file] để xuất ra 'blocked_extensions.json' dùng chung cho mọi máy tính.\n"
            "4. Đối chiếu dung lượng & Xem File Log:\n"
            "   • Ô Dung lượng hiển thị đơn vị KB để so sánh chính xác trước và sau khi chép; trỏ chuột vào ô này để xem quy đổi chi tiết sang Bytes, KB, MB và GB.\n"
            "   • Bấm [Mở File Log] để xem đường dẫn Nguồn -> Đích từng file (bấm Ctrl+F để tìm kiếm nhanh) và [Mở Thư Mục Đã Lưu] để kiểm tra dữ liệu.\n\n"
            "II. HƯỚNG DẪN CẬP NHẬT PHIÊN BẢN MỚI LÊN GITHUB\n"
            f"Kho lưu trữ: https://github.com/{GITHUB_REPO}\n"
            "• Bước 1: Sửa code và tăng số APP_VERSION ở đầu file (VD: \"2.4.0\" -> \"2.4.1\"), bấm Ctrl + S.\n"
            f"• Bước 2: Chạy Build_Portable.bat để xuất ra {APP_NAME}.exe và version.json trong Release_Portable.\n"
            "• Bước 3: Lên GitHub -> [Add file] -> [Upload files] -> kéo thả đè 2 file trên và bấm [Commit changes]."
        )
    },
    "EN": {
        "subtitle": "INCREMENTAL FOLDER STRUCTURE BACKUP UTILITY",
        "btn_guide": "📖 Guide",
        "btn_update": "🔄 Update",
        "btn_open_log": "📄 Open Full Log",
        "btn_open_err": "⚠️ Error Log",
        "btn_open_dest": "📂 Open Saved Folder",
        "lbl_src": "1. SOURCE DRIVE / FOLDER (REQUIRED)",
        "lbl_dest": "2. PORTABLE DESTINATION FOLDER (REQUIRED)",
        "lbl_pc": "3. COMPUTER / STAFF TAG",
        "btn_browse": "Browse...",
        "dest_preview_empty": "📁 Destination with PC tag: <Select destination> \\ {pc}",
        "dest_preview_val": "📁 Destination with PC tag: {path}",
        "lbl_blocked": "🚫 BLOCKED EXTENSIONS (CLICK TAG TO REMOVE):",
        "btn_add_ext": "+ Add",
        "btn_save_ext": "💾 Save File",
        "btn_load_ext": "📂 Load File",
        "chk_overwrite": "Allow overwriting existing files (when modified or size changed)",
        "safe_badge_no_ovw": "🛡️ SAFE MODE: APPEND NEW FILES ONLY — NEVER OVERWRITE OR DELETE DESTINATION FILES",
        "safe_badge_ovw": "🛡️ SAFE MODE: APPEND & OVERWRITE MODIFIED FILES — NEVER DELETE DESTINATION FILES",
        "stat_scanned": "TOTAL SCANNED",
        "stat_existing": "ALREADY EXISTS",
        "stat_blocked": "BLOCKED EXT",
        "stat_copied": "COPIED / TARGET",
        "stat_size": "SIZE (KB)",
        "stat_error": "FAILED ITEMS",
        "btn_start": "▶  SCAN & START INCREMENTAL BACKUP",
        "btn_pause": "⏸  PAUSE",
        "btn_resume": "▶  RESUME COPY",
        "btn_stop": "■  EMERGENCY STOP",
        "status_need_paths": "⚠️ Please select both Source and Destination folders before starting...",
        "status_ready": "✅ Ready! Click [SCAN & START INCREMENTAL BACKUP] to begin...",
        "status_scanning": "Scanning directory tree, filtering extensions & calculating size...",
        "status_copying": "Backing up ({pct}%): {copied}/{total} files ({size_done} / {size_total})",
        "status_paused": "⏸ PAUSED ({pct}%) — Click 'RESUME COPY' to continue...",
        "status_done_ok": "✅ COMPLETED 100% SUCCESS at {time} | Copied: {new}/{total} files ({size_done})",
        "status_done_err": "⚠️ COMPLETED WITH {err} ERRORS at {time} | Copied: {new} | Check 'Error Log'!",
        "status_stopped": "■ EMERGENCY STOPPED at {time} | Safely saved {new} files before aborting.",
        "status_updating": "Downloading update v{ver} from GitHub, please wait...",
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
        "ext_saved_title": "Blocked Extensions Saved",
        "ext_saved_msg": "Saved {count} blocked extensions to:\n{path}\n\nKeep this file beside the .exe to apply the same filter on any PC.",
        "no_err_title": "No Errors Recorded",
        "no_err_msg": "This backup session completed with 100% SUCCESS and zero errors!",
        "update_latest_title": "Up to Date",
        "update_latest_msg": "You are running the latest version (v{ver}).",
        "update_avail_title": "New Update Available v{ver}",
        "update_avail_msg": "Current: v{cur}  →  New: v{ver}\n\nChangelog:\n{log}\n\nClick 'Update Now' to install, or 'Cancel' to keep using current version.",
        "update_err_title": "Update Check Failed",
        "btn_ok": "Update Now",
        "btn_cancel": "Cancel",
        "btn_close": "Close",
        "guide_title": f"{APP_NAME} USER GUIDE",
        "guide_content": (
            "1. Select Source & Destination: Both are required. Destination automatically appends the Computer Tag.\n"
            "2. Overwrite Checkbox (Off by default): Enable only if you want modified or resized files to overwrite older backups.\n"
            "3. Size Comparison (KB + MB/GB Tooltip): Hover over the Size card to inspect exact Bytes, KB, MB, and GB totals."
        )
    }
}

# ==============================================================================
# BẢNG MÀU DARK MODE (TỐI) & LIGHT MODE (SÁNG)
# ==============================================================================
THEMES = {
    "DARK": {
        "bg": "#0b1120",
        "card": "#111827",
        "card_border": "#1f2937",
        "input_bg": "#0f172a",
        "fg": "#f8fafc",
        "fg_muted": "#94a3b8",
        "accent": "#06b6d4",
        "accent_fg": "#0b1120",
        "btn_neutral": "#1e293b",
        "btn_neutral_fg": "#e2e8f0",
        "chip_bg": "#1e293b",
        "chip_fg": "#fbbf24",
        "chip_hover": "#7f1d1d",
        "safe_bg": "#064e3b",
        "safe_fg": "#34d399",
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
        "card": "#ffffff",
        "card_border": "#cbd5e1",
        "input_bg": "#f8fafc",
        "fg": "#0f172a",
        "fg_muted": "#475569",
        "accent": "#0284c7",
        "accent_fg": "#ffffff",
        "btn_neutral": "#e2e8f0",
        "btn_neutral_fg": "#1e293b",
        "chip_bg": "#fef3c7",
        "chip_fg": "#b45309",
        "chip_hover": "#fecaca",
        "safe_bg": "#dcfce7",
        "safe_fg": "#15803d",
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
    """Hiển thị dung lượng bằng đơn vị KB (nhỏ hơn MB) để đối chiếu chi tiết từng file."""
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


# ==============================================================================
# TOOLTIP HIỂN THỊ MB / GB KHI TRỎ CHUỘT VÀO DUNG LƯỢNG KB
# ==============================================================================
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
            highlightbackground=self.theme["accent"], highlightthickness=1,
            padx=12, pady=8
        )
        frame.pack()

        lbl = tk.Label(
            frame, text=self.text_provider(), font=("Consolas", 9, "bold"),
            bg=self.theme["tooltip_bg"], fg=self.theme["tooltip_fg"], justify="left"
        )
        lbl.pack()
        self._move(event)

    def _move(self, event=None):
        if not self.tip_win or not event:
            return
        x = event.x_root + 14
        y = event.y_root + 18
        self.tip_win.wm_geometry(f"+{x}+{y}")

    def _hide(self, event=None):
        if self.tip_win:
            try:
                self.tip_win.destroy()
            except Exception:
                pass
            self.tip_win = None


# ==============================================================================
# VẼ ICON CỜ VECTOR SẮC NÉT BẰNG CANVAS
# ==============================================================================
def create_vn_flag_button(parent, active: bool, border_color: str, command) -> tk.Canvas:
    w, h = 38, 26
    cv = tk.Canvas(
        parent, width=w, height=h,
        bg=border_color if active else parent["bg"],
        highlightthickness=2 if active else 0,
        highlightbackground=border_color,
        cursor="hand2"
    )
    cv.create_rectangle(2, 2, w - 2, h - 2, fill="#da251d", outline="")
    cx, cy = w / 2.0, h / 2.0
    r_outer = 7.2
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
    w, h = 38, 26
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
    cv.create_line(x0, y0, x1, y1, fill="#ffffff", width=4.2)
    cv.create_line(x0, y1, x1, y0, fill="#ffffff", width=4.2)
    cv.create_line(x0, y0, x1, y1, fill="#c8102e", width=1.8)
    cv.create_line(x0, y1, x1, y0, fill="#c8102e", width=1.8)
    cv.create_rectangle(cx - 3.2, y0, cx + 3.2, y1, fill="#ffffff", outline="")
    cv.create_rectangle(x0, cy - 3.2, x1, cy + 3.2, fill="#ffffff", outline="")
    cv.create_rectangle(cx - 1.8, y0, cx + 1.8, y1, fill="#c8102e", outline="")
    cv.create_rectangle(x0, cy - 1.8, x1, cy + 1.8, fill="#c8102e", outline="")
    cv.bind("<Button-1>", lambda e: command())
    return cv


class CustomModal(tk.Toplevel):
    """Hộp thoại thông báo & hướng dẫn tự động đồng bộ Sáng / Tối."""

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
            # Banner thương hiệu chữ lớn, đẹp & sắc nét trong hộp thoại Hướng dẫn
            brand_box = tk.Frame(
                frame, bg=theme["input_bg"],
                highlightbackground=theme["accent"], highlightthickness=1,
                padx=18, pady=12
            )
            brand_box.pack(fill="x", pady=(0, 12))

            spaced_brand = "  ".join(hero_brand.split())
            tk.Label(
                brand_box, text=f"✦  {spaced_brand}  ✦",
                font=("Segoe UI", 19, "bold"),
                fg=theme["accent"], bg=theme["input_bg"]
            ).pack(anchor="center")

            tk.Label(
                brand_box, text=f"{APP_NAME}  •  v{APP_VERSION}",
                font=("Segoe UI", 9, "bold"),
                fg=theme["fg_muted"], bg=theme["input_bg"]
            ).pack(anchor="center", pady=(2, 0))
        else:
            tk.Label(
                frame, text=title, font=("Segoe UI", 12, "bold"),
                fg=theme["accent"], bg=theme["card"], anchor="w"
            ).pack(fill="x", pady=(0, 10))

        if large:
            txt_wrap = tk.Frame(frame, bg=theme["input_bg"], padx=2, pady=2)
            txt_wrap.pack(fill="both", expand=True, pady=(0, 16))
            sb = ttk.Scrollbar(txt_wrap)
            sb.pack(side="right", fill="y")
            txt = tk.Text(
                txt_wrap, font=("Segoe UI", 10), bg=theme["input_bg"], fg=theme["fg"],
                relief="flat", wrap="word", width=76, height=19, padx=14, pady=12,
                yscrollcommand=sb.set
            )
            txt.insert("1.0", message)
            txt.configure(state="disabled")
            txt.pack(side="left", fill="both", expand=True)
            sb.config(command=txt.yview)
        else:
            tk.Label(
                frame, text=message, font=("Segoe UI", 10),
                fg=theme["fg"], bg=theme["card"], justify="left", wraplength=460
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


class AutoBackupProApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.app_dir = get_app_dir()
        self.usb_root = os.path.splitdrive(self.app_dir)[0] or "E:"
        self.config_path = os.path.join(self.app_dir, "backup_config.json")
        self.blocked_ext_path = os.path.join(self.app_dir, "blocked_extensions.json")

        self.config = self._load_config()
        self.lang = self.config.get("language", "VN")
        self.theme_name = self.config.get("theme", "DARK")

        self.src_var = tk.StringVar(value="")
        self.dest_var = tk.StringVar(value="")
        self.pc_var = tk.StringVar(value=os.environ.get("COMPUTERNAME", "MAY-A"))
        self.new_ext_var = tk.StringVar(value="")

        # Tùy chọn ghi đè file cũ (Mặc định: KHÔNG tích = False)
        self.allow_overwrite_var = tk.BooleanVar(value=False)

        self.blocked_exts_list: list[str] = self._load_blocked_extensions()

        self.src_var.trace_add("write", lambda *_: self._on_inputs_changed())
        self.dest_var.trace_add("write", lambda *_: self._on_inputs_changed())
        self.pc_var.trace_add("write", lambda *_: self._on_inputs_changed())

        # Trạng thái vận hành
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
        self.status_key = "status_need_paths"
        self.status_kwargs = {}

        self.records: list[tuple[str, str, str, str, str]] = []
        self.session_info: dict[str, dict] = {}
        self.selected_session = tk.StringVar(value="")
        self.latest_saved_dir = ""

        self.root.geometry("1120x790")
        self.root.minsize(1000, 720)
        self._build_ui()

        if self.config.get("auto_check_update", True):
            self.root.after(1200, lambda: self.check_for_updates(silent=True))

    def _load_config(self) -> dict:
        cfg = {
            "language": "VN",
            "theme": "DARK",
            "update_manifest_url": DEFAULT_UPDATE_URL,
            "auto_check_update": True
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
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _load_blocked_extensions(self, custom_file: str = "") -> list[str]:
        target_file = custom_file or self.blocked_ext_path
        if os.path.exists(target_file):
            try:
                with open(target_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "blocked_extensions" in data:
                        return parse_extensions(", ".join(data["blocked_extensions"]))
                    elif isinstance(data, list):
                        return parse_extensions(", ".join(data))
            except Exception:
                pass
        self._write_blocked_extensions_file(DEFAULT_BLOCKED_EXTS, self.blocked_ext_path)
        return list(DEFAULT_BLOCKED_EXTS)

    def _write_blocked_extensions_file(self, ext_list: list[str], file_path: str):
        payload = {
            "app": f"{APP_NAME} {AUTHOR_TAG}",
            "updated_at": datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "description": "Danh sach duoi mo rong khong cho phep sao luu (dung chung cho moi may)",
            "blocked_extensions": ext_list
        }
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    # ==========================================================================
    # THÊM / XÓA THẺ ĐUÔI MỞ RỘNG CẤM CHÉP
    # ==========================================================================
    def _render_ext_chips(self):
        if not hasattr(self, "chips_container"):
            return
        for w in self.chips_container.winfo_children():
            w.destroy()

        th = self.th
        if not self.blocked_exts_list:
            tk.Label(
                self.chips_container,
                text="(Chưa chặn đuôi nào)" if self.lang == "VN" else "(No blocked extensions)",
                font=("Segoe UI", 8, "italic"), fg=th["fg_muted"], bg=th["card"]
            ).pack(side="left", pady=2)
            return

        per_row = 10
        for i in range(0, len(self.blocked_exts_list), per_row):
            row_f = tk.Frame(self.chips_container, bg=th["card"])
            row_f.pack(fill="x", pady=1)
            for ext in self.blocked_exts_list[i:i + per_row]:
                chip = tk.Label(
                    row_f, text=f" {ext}  ✕ ", font=("Consolas", 9, "bold"),
                    bg=th["chip_bg"], fg=th["chip_fg"], padx=5, pady=2, cursor="hand2"
                )
                chip.pack(side="left", padx=(0, 5), pady=1)
                chip.bind("<Button-1>", lambda e, x=ext: self._remove_ext_chip(x))
                chip.bind("<Enter>", lambda e, c=chip: c.config(bg=th["chip_hover"], fg="#ffffff"))
                chip.bind("<Leave>", lambda e, c=chip: c.config(bg=th["chip_bg"], fg=th["chip_fg"]))

    def _add_ext_chip(self):
        raw = self.new_ext_var.get().strip()
        if not raw:
            return
        added_any = False
        for token in re.split(r"[,;\s]+", raw):
            ext = normalize_single_ext(token)
            if ext and ext not in self.blocked_exts_list:
                self.blocked_exts_list.append(ext)
                added_any = True
        self.new_ext_var.set("")
        if added_any:
            self._write_blocked_extensions_file(self.blocked_exts_list, self.blocked_ext_path)
            self._render_ext_chips()

    def _remove_ext_chip(self, ext_to_remove: str):
        if ext_to_remove in self.blocked_exts_list:
            self.blocked_exts_list.remove(ext_to_remove)
            self._write_blocked_extensions_file(self.blocked_exts_list, self.blocked_ext_path)
            self._render_ext_chips()

    def _save_blocked_ext_ui(self):
        self._write_blocked_extensions_file(self.blocked_exts_list, self.blocked_ext_path)
        CustomModal(
            self.root, self.th,
            self.tr("ext_saved_title"),
            self.tr("ext_saved_msg").format(count=len(self.blocked_exts_list), path=self.blocked_ext_path),
            ok_text=self.tr("btn_close")
        )

    def _load_blocked_ext_ui(self):
        chosen = filedialog.askopenfilename(
            initialdir=self.app_dir,
            title="Chọn file cấu hình đuôi cấm chép (blocked_extensions.json)",
            filetypes=[("JSON Config", "*.json"), ("Text File", "*.txt"), ("All Files", "*.*")]
        )
        if not chosen:
            return
        try:
            if chosen.lower().endswith(".json"):
                exts = self._load_blocked_extensions(chosen)
            else:
                with open(chosen, "r", encoding="utf-8") as f:
                    exts = parse_extensions(f.read())
            self.blocked_exts_list = exts
            self._write_blocked_extensions_file(self.blocked_exts_list, self.blocked_ext_path)
            self._render_ext_chips()
            CustomModal(
                self.root, self.th,
                self.tr("ext_saved_title"),
                self.tr("ext_saved_msg").format(count=len(self.blocked_exts_list), path=self.blocked_ext_path),
                ok_text=self.tr("btn_close")
            )
        except Exception as e:
            CustomModal(self.root, self.th, "Lỗi nạp file", str(e), ok_text=self.tr("btn_close"))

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

    def _rebuild_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self._build_ui()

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
        if hasattr(self, "lbl_safe_banner"):
            key = "safe_badge_ovw" if self.allow_overwrite_var.get() else "safe_badge_no_ovw"
            self.lbl_safe_banner.config(text=self.tr(key))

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

    def _on_inputs_changed(self):
        if hasattr(self, "lbl_dest_preview"):
            self.lbl_dest_preview.config(text=self._get_dest_preview_text())

        if self.is_running:
            return
        ready = self._has_valid_inputs()
        if hasattr(self, "btn_start"):
            if ready:
                self.btn_start.config(bg=self.th["green"], fg="#ffffff")
                if self.status_key == "status_need_paths":
                    self.status_key = "status_ready"
                    self.lbl_status.config(text=self._format_status(), fg=self.th["accent"])
            else:
                self.btn_start.config(bg=self.th["btn_neutral"], fg=self.th["fg_muted"])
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

        # Gắn icon cho cả thanh tiêu đề lẫn Taskbar Windows bên dưới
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
            rowheight=25,
            font=("Segoe UI", 9)
        )
        style.configure(
            "Pro.Treeview.Heading",
            background=th["table_head"],
            foreground=th["fg"],
            relief="flat",
            font=("Segoe UI", 9, "bold")
        )
        style.map("Pro.Treeview", background=[("selected", th["accent"])], foreground=[("selected", th["accent_fg"])])

        # --- HEADER BAR (GỌN SẠCH, KHÔNG HIỆN CHỮ TÁC GIẢ BÊN NGOÀI) ---
        header = tk.Frame(self.root, bg=th["card"], height=60, padx=20, highlightbackground=th["card_border"], highlightthickness=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        left_head = tk.Frame(header, bg=th["card"])
        left_head.pack(side="left", pady=8)

        top_title = tk.Frame(left_head, bg=th["card"])
        top_title.pack(anchor="w")
        tk.Label(top_title, text=f"⚡ {APP_NAME}", font=("Segoe UI", 13, "bold"), fg=th["fg"], bg=th["card"]).pack(side="left")
        tk.Label(top_title, text=f" v{APP_VERSION} ", font=("Segoe UI", 8, "bold"), fg=th["accent_fg"], bg=th["accent"], padx=6).pack(side="left", padx=8)

        tk.Label(left_head, text=self.tr("subtitle"), font=("Segoe UI", 8), fg=th["fg_muted"], bg=th["card"]).pack(anchor="w")

        right_head = tk.Frame(header, bg=th["card"])
        right_head.pack(side="right", pady=12)

        tk.Button(
            right_head, text=self.tr("btn_update"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["accent"], relief="flat", padx=10, pady=4, cursor="hand2",
            command=lambda: self.check_for_updates(silent=False)
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            right_head, text=self.tr("btn_guide"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["fg"], relief="flat", padx=10, pady=4, cursor="hand2",
            command=self._show_guide
        ).pack(side="right", padx=(8, 0))

        theme_box = tk.Frame(right_head, bg=th["input_bg"], padx=2, pady=2)
        theme_box.pack(side="right", padx=(10, 0))
        for mode_code, mode_lbl in (("DARK", "🌙 Tối" if self.lang == "VN" else "🌙 Dark"),
                                    ("LIGHT", "☀️ Sáng" if self.lang == "VN" else "☀️ Light")):
            active = (self.theme_name == mode_code)
            tk.Button(
                theme_box, text=mode_lbl, font=("Segoe UI", 8, "bold"),
                bg=th["accent"] if active else th["input_bg"],
                fg=th["accent_fg"] if active else th["fg_muted"],
                relief="flat", padx=8, pady=3, cursor="hand2",
                command=lambda m=mode_code: self.switch_theme(m)
            ).pack(side="left")

        lang_box = tk.Frame(right_head, bg=th["input_bg"], padx=4, pady=3)
        lang_box.pack(side="right")
        create_vn_flag_button(lang_box, self.lang == "VN", th["accent"], lambda: self.switch_language("VN")).pack(side="left", padx=(0, 4))
        create_uk_flag_button(lang_box, self.lang == "EN", th["accent"], lambda: self.switch_language("EN")).pack(side="left")

        # --- MAIN CONTAINER ---
        body = tk.Frame(self.root, bg=th["bg"], padx=18, pady=8)
        body.pack(fill="both", expand=True)

        # ROW 1: CHỌN NGUỒN - CHỌN ĐÍCH (HIỆN KÈM TÊN MÁY) - TÊN MÁY
        cfg_grid = tk.Frame(body, bg=th["bg"])
        cfg_grid.pack(fill="x", pady=(0, 6))
        cfg_grid.columnconfigure(0, weight=4)
        cfg_grid.columnconfigure(1, weight=5)
        cfg_grid.columnconfigure(2, weight=2)

        c_src = self._card(cfg_grid, self.tr("lbl_src"))
        c_src.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        src_row = tk.Frame(c_src, bg=th["card"])
        src_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            src_row, textvariable=self.src_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            src_row, text=f"📂 {self.tr('btn_browse')}", font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._browse_source
        ).pack(side="right", padx=(6, 0))

        c_dst = self._card(cfg_grid, self.tr("lbl_dest"))
        c_dst.grid(row=0, column=1, sticky="nsew", padx=5)
        dst_row = tk.Frame(c_dst, bg=th["card"])
        dst_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            dst_row, textvariable=self.dest_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["accent"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            dst_row, text=f"📂 {self.tr('btn_browse')}", font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._browse_dest
        ).pack(side="right", padx=(6, 0))

        self.lbl_dest_preview = tk.Label(
            c_dst, text=self._get_dest_preview_text(), font=("Segoe UI", 8, "bold"),
            fg=th["green"], bg=th["card"], anchor="w"
        )
        self.lbl_dest_preview.pack(fill="x", pady=(3, 0))

        c_pc = self._card(cfg_grid, self.tr("lbl_pc"))
        c_pc.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        tk.Entry(
            c_pc, textvariable=self.pc_var, font=("Segoe UI", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        # ROW 2: BỘ LỌC ĐUÔI CẤM CHÉP KIỂU THẺ THÊM / XÓA
        ext_card = self._card(body, "")
        ext_card.pack(fill="x", pady=(0, 6))

        ext_top = tk.Frame(ext_card, bg=th["card"])
        ext_top.pack(fill="x")

        tk.Label(
            ext_top, text=self.tr("lbl_blocked"), font=("Segoe UI", 8, "bold"),
            fg=th["amber"], bg=th["card"]
        ).pack(side="left")

        tk.Button(
            ext_top, text=self.tr("btn_load_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["btn_neutral_fg"], relief="flat", padx=9, pady=3, cursor="hand2",
            command=self._load_blocked_ext_ui
        ).pack(side="right", padx=(5, 0))

        tk.Button(
            ext_top, text=self.tr("btn_save_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=10, pady=3, cursor="hand2",
            command=self._save_blocked_ext_ui
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            ext_top, text=self.tr("btn_add_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=10, pady=3, cursor="hand2",
            command=self._add_ext_chip
        ).pack(side="right", padx=(4, 0))

        ext_entry = tk.Entry(
            ext_top, textvariable=self.new_ext_var, font=("Consolas", 9, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=4, width=12
        )
        ext_entry.pack(side="right", padx=(8, 0))
        ext_entry.bind("<Return>", lambda e: self._add_ext_chip())

        self.chips_container = tk.Frame(ext_card, bg=th["card"])
        self.chips_container.pack(fill="x", pady=(4, 0))
        self._render_ext_chips()

        # ROW 3: THANH CHẾ ĐỘ AN TOÀN + NÚT TÍCH CHO PHÉP GHI ĐÈ FILE CŨ (MẶC ĐỊNH KHÔNG TÍCH)
        safe_bar = tk.Frame(body, bg=th["safe_bg"], padx=12, pady=5)
        safe_bar.pack(fill="x", pady=(0, 6))

        safe_key = "safe_badge_ovw" if self.allow_overwrite_var.get() else "safe_badge_no_ovw"
        self.lbl_safe_banner = tk.Label(
            safe_bar, text=self.tr(safe_key),
            font=("Segoe UI", 8, "bold"), fg=th["safe_fg"], bg=th["safe_bg"], anchor="w"
        )
        self.lbl_safe_banner.pack(side="left", fill="x", expand=True)

        chk_ovw = tk.Checkbutton(
            safe_bar,
            text=self.tr("chk_overwrite"),
            variable=self.allow_overwrite_var,
            command=self._on_overwrite_toggled,
            font=("Segoe UI", 8, "bold"),
            fg="#fbbf24" if self.theme_name == "DARK" else "#92400e",
            bg=th["safe_bg"],
            activebackground=th["safe_bg"],
            activeforeground="#fbbf24",
            selectcolor=th["input_bg"],
            cursor="hand2"
        )
        chk_ovw.pack(side="right")

        # ROW 4: 6 THẺ SỐ LIỆU TÁCH RỜI CO GIÃN + DUNG LƯỢNG KB (TRỎ CHUỘT HIỆN MB / GB)
        stats_grid = tk.Frame(body, bg=th["bg"])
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
            stats_grid, 4, self.tr("stat_size"), size_display, th["accent"], return_widgets=True
        )
        HoverSizeTooltip(size_box_widgets, self._get_size_tooltip_text, th)

        self.lbl_error = self._stat_card(stats_grid, 5, self.tr("stat_error"), f"{self.stat_error:,}", th["red"])

        # ROW 5: THANH TIẾN TRÌNH % + CỤM NÚT ĐIỀU KHIỂN + NÚT MỞ FILE LOG & THƯ MỤC ĐÃ LƯU
        prog_card = self._card(body, "")
        prog_card.pack(fill="x", pady=(0, 6))

        top_prog = tk.Frame(prog_card, bg=th["card"])
        top_prog.pack(fill="x", pady=(0, 5))

        init_status_color = th["amber"] if (self.is_paused or not self._has_valid_inputs()) else th["accent"]
        self.lbl_status = tk.Label(
            top_prog, text=self._format_status(), font=("Segoe UI", 9, "bold"),
            fg=init_status_color, bg=th["card"], anchor="w"
        )
        self.lbl_status.pack(side="left", fill="x", expand=True)

        self.lbl_pct = tk.Label(
            top_prog, text=f"{self.progress_pct:.1f}%", font=("Segoe UI", 11, "bold"),
            fg=th["green"], bg=th["card"]
        )
        self.lbl_pct.pack(side="right")

        self.progress = ttk.Progressbar(
            prog_card, style="Pro.Horizontal.TProgressbar",
            orient="horizontal", mode="determinate", maximum=100, value=self.progress_pct
        )
        self.progress.pack(fill="x", pady=(0, 7))

        # Hàng nút chạy / tạm dừng / dừng khẩn cấp
        btn_row = tk.Frame(prog_card, bg=th["card"])
        btn_row.pack(fill="x", pady=(0, 6))

        can_start_visual = (not self.is_running) and self._has_valid_inputs()
        self.btn_start = tk.Button(
            btn_row, text=self.tr("btn_start"), font=("Segoe UI", 10, "bold"),
            bg=th["green"] if can_start_visual else th["btn_neutral"],
            fg="#ffffff" if can_start_visual else th["fg_muted"],
            relief="flat", padx=18, pady=7, cursor="hand2",
            state="disabled" if self.is_running else "normal",
            command=self.start_backup
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        pause_text = self.tr("btn_resume") if self.is_paused else self.tr("btn_pause")
        pause_bg = th["accent"] if self.is_paused else (th["amber"] if self.is_running else th["btn_neutral"])
        pause_fg = th["accent_fg"] if self.is_paused else ("#ffffff" if self.is_running else th["fg_muted"])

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

        # Hàng nút truy cập nhanh: Chọn đợt backup + Mở File Log + Mở Log Lỗi + Mở Thư Mục Đã Lưu
        quick_bar = tk.Frame(prog_card, bg=th["input_bg"], padx=10, pady=5)
        quick_bar.pack(fill="x")

        tk.Label(quick_bar, text=self.tr("session_lbl"), font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["input_bg"]).pack(side="left")
        self.cb_sessions = ttk.Combobox(quick_bar, textvariable=self.selected_session, values=list(self.session_info.keys()), state="readonly", width=33)
        self.cb_sessions.pack(side="left", padx=8)

        tk.Button(
            quick_bar, text=self.tr("btn_open_dest"), font=("Segoe UI", 9, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._open_saved_folder
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            quick_bar, text=self.tr("btn_open_err"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["amber"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._open_selected_error_log
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            quick_bar, text=self.tr("btn_open_log"), font=("Segoe UI", 9, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._open_selected_full_log
        ).pack(side="right")

        # ROW 6: BẢNG DANH SÁCH FILE CHI TIẾT
        tbl_card = self._card(body, "")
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

        self.tree.column("file", width=460, anchor="w")
        self.tree.column("size", width=110, anchor="e")
        self.tree.column("status", width=210, anchor="w")
        self.tree.column("time", width=160, anchor="center")

        self.tree.tag_configure("new", foreground=th["green"])
        self.tree.tag_configure("overwrite", foreground=th["accent"])
        self.tree.tag_configure("error", background=th["row_err_bg"], foreground=th["red"])

        self.tree.pack(fill="both", expand=True)

        for rec in self.records[-500:]:
            self.tree.insert("", "end", values=rec[:4], tags=(rec[4],))
        if self.records:
            self.tree.yview_moveto(1.0)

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

    def _browse_dest(self):
        chosen = filedialog.askdirectory(initialdir=self.dest_var.get() or self.usb_root)
        if chosen:
            self.dest_var.set(os.path.normpath(chosen))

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
            dest_root = self.dest_var.get().strip()
            if dest_root:
                log_dir = os.path.join(dest_root, "_LOGS")
                os.makedirs(log_dir, exist_ok=True)
                os.startfile(log_dir)
            else:
                CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))

    def _open_selected_error_log(self):
        sess = self.selected_session.get()
        info = self.session_info.get(sess, {})
        err_file = info.get("err_log", "")
        if err_file and os.path.exists(err_file):
            os.startfile(err_file)
        elif sess in self.session_info and not info.get("has_err", False):
            CustomModal(self.root, self.th, self.tr("no_err_title"), self.tr("no_err_msg"), ok_text=self.tr("btn_close"))
        else:
            dest_root = self.dest_var.get().strip()
            if dest_root:
                log_dir = os.path.join(dest_root, "_LOGS")
                os.makedirs(log_dir, exist_ok=True)
                os.startfile(log_dir)
            else:
                CustomModal(self.root, self.th, self.tr("err_missing_title"), self.tr("err_missing_msg"), ok_text=self.tr("btn_close"))

    # ==========================================================================
    # TẠM DỪNG / TIẾP TỤC CHÉP & DỪNG KHẨN CẤP
    # ==========================================================================
    def toggle_pause(self):
        if not self.is_running:
            return
        if not self.is_paused:
            self.is_paused = True
            self.pause_event.clear()
            self.btn_pause.config(text=self.tr("btn_resume"), bg=self.th["accent"], fg=self.th["accent_fg"])
            self.lbl_status.config(fg=self.th["amber"])
            self._set_status("status_paused", pct=f"{self.progress_pct:.1f}")
        else:
            self.is_paused = False
            self.pause_event.set()
            self.btn_pause.config(text=self.tr("btn_pause"), bg=self.th["amber"], fg="#ffffff")
            self.lbl_status.config(fg=self.th["accent"])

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

        blocked_exts = set(self.blocked_exts_list)
        self._write_blocked_extensions_file(self.blocked_exts_list, self.blocked_ext_path)

        allow_overwrite = bool(self.allow_overwrite_var.get())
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
        self.lbl_status.config(fg=self.th["accent"])
        self._set_status("status_scanning")

        threading.Thread(
            target=self._backup_worker,
            args=(os.path.normpath(src_raw), final_dest, log_dir, pc_tag, session_dt, session_time_str, file_stamp, blocked_exts, allow_overwrite, 6),
            daemon=True
        ).start()

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.root.after(0, lambda: self.lbl_status.config(text=self._format_status()))

    def _refresh_counters(self):
        def _upd():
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
                       file_stamp: str, blocked_exts: set[str], allow_overwrite: bool, workers: int):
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
                                elif allow_overwrite:
                                    d_stat = os.stat(dst_lp)
                                    if s_stat.st_size != d_stat.st_size or abs(s_stat.st_mtime - d_stat.st_mtime) > 2.0:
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
            session_dropdown_lbl = f"{session_time_str} [DỪNG KHẨN CẤP]"
        elif self.stat_error > 0:
            result_slug = "CO-LOI"
            result_title = f"HOÀN TẤT NHƯNG CÓ {self.stat_error} FILE/THƯ MỤC LỖI"
            session_dropdown_lbl = f"{session_time_str} [CÓ {self.stat_error} LỖI]"
        else:
            result_slug = "THANH-CONG"
            result_title = "HOÀN TẤT THÀNH CÔNG 100% (KHÔNG CÓ LỖI)"
            session_dropdown_lbl = f"{session_time_str} [THÀNH CÔNG]"

        full_log_path = os.path.join(log_dir, f"LOG_{result_slug}_{pc_tag}_{file_stamp}.txt")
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
                f.write(f"  * Chế độ ghi đè file cũ  : {'CÓ CHO PHÉP GHI ĐÈ' if allow_overwrite else 'KHÔNG GHI ĐÈ (CHỈ CHÉP FILE MỚI)'}\n")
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

            self.session_info[session_dropdown_lbl] = {
                "full_log": full_log_path,
                "err_log": err_log_path,
                "dest_dir": dst_root,
                "has_err": bool(copy_errors)
            }
            self.selected_session.set(session_dropdown_lbl)
            self.cb_sessions["values"] = list(self.session_info.keys())

            can_start_now = self._has_valid_inputs()
            self.btn_start.config(
                state="normal",
                bg=self.th["green"] if can_start_now else self.th["btn_neutral"],
                fg="#ffffff" if can_start_now else self.th["fg_muted"]
            )
            self.btn_pause.config(state="disabled", text=self.tr("btn_pause"), bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")
            self.btn_stop.config(state="disabled", bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")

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
    # KIỂM TRA & CẬP NHẬT PORTABLE TỪ GITHUB (AnhBaoPC/AUTO-BACKUP-3NN)
    # ==========================================================================
    def check_for_updates(self, silent: bool = False):
        url = self.config.get("update_manifest_url", DEFAULT_UPDATE_URL).strip()
        if not url:
            return
        threading.Thread(target=self._update_worker, args=(url, silent), daemon=True).start()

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
                with urllib.request.urlopen(req, timeout=6) as resp:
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

            r_parts = [int(x) for x in remote_ver.split(".")]
            l_parts = [int(x) for x in APP_VERSION.split(".")]

            if r_parts > l_parts and exe_url:
                self.root.after(0, lambda: self._confirm_update(remote_ver, exe_url, changelog))
            elif not silent:
                self.root.after(0, lambda: CustomModal(
                    self.root, self.th,
                    self.tr("update_latest_title"),
                    self.tr("update_latest_msg").format(ver=APP_VERSION),
                    ok_text=self.tr("btn_close")
                ))
        except Exception as e:
            if not silent:
                self.root.after(0, lambda: CustomModal(
                    self.root, self.th, self.tr("update_err_title"), str(e), ok_text=self.tr("btn_close")
                ))

    def _confirm_update(self, remote_ver: str, exe_url: str, changelog: str):
        modal = CustomModal(
            self.root, self.th,
            self.tr("update_avail_title").format(ver=remote_ver),
            self.tr("update_avail_msg").format(cur=APP_VERSION, ver=remote_ver, log=changelog),
            ok_text=self.tr("btn_ok"),
            cancel_text=self.tr("btn_cancel"),
            confirm=True
        )
        if modal.result:
            if not getattr(sys, "frozen", False):
                CustomModal(
                    self.root, self.th, "Thông báo",
                    "Bạn đang chạy trực tiếp file .py. Hãy chạy Build_Portable.bat để xuất ra file .exe Portable trước khi dùng tính năng tự ghi đè!",
                    ok_text=self.tr("btn_close")
                )
                return
            self._set_status("status_updating", ver=remote_ver)
            threading.Thread(target=self._swap_exe, args=(exe_url,), daemon=True).start()

    def _swap_exe(self, exe_url: str):
        import urllib.request

        try:
            cur_exe = sys.executable
            new_exe = os.path.join(self.app_dir, f"{APP_NAME}_new.exe")
            bat_file = os.path.join(self.app_dir, "_update_portable.bat")

            if exe_url.startswith(("http://", "https://")):
                sep = "&" if "?" in exe_url else "?"
                target_uri = f"{exe_url}{sep}t={int(time.time())}"
            else:
                target_uri = Path(exe_url).as_uri()

            req = urllib.request.Request(target_uri, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp, open(new_exe, "wb") as out_f:
                shutil.copyfileobj(resp, out_f)

            with open(bat_file, "w", encoding="utf-8") as f:
                f.write(f'@echo off\ntimeout /t 2 /nobreak >nul\nmove /y "{new_exe}" "{cur_exe}" >nul\nstart "" "{cur_exe}"\ndel "%~f0"\n')

            subprocess.Popen(["cmd.exe", "/c", bat_file], creationflags=subprocess.CREATE_NO_WINDOW)
            self.root.after(0, self.root.destroy)
        except Exception as e:
            self.root.after(0, lambda: CustomModal(
                self.root, self.th, self.tr("update_err_title"), f"Lỗi tải bản cập nhật:\n{e}", ok_text=self.tr("btn_close")
            ))


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoBackupProApp(root)
    root.mainloop()