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
# (Mỗi lần sửa code, tăng số APP_VERSION lên VD: "2.2.1", "2.3.0")
# ==============================================================================
APP_NAME = "AUTO BACKUP PRO"
APP_VERSION = "2.2.0"
AUTHOR_TAG = "BY ANH BẢO PC"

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
        "lbl_blocked": "🚫 ĐUÔI FILE KHÔNG CHO PHÉP CHÉP (LƯU FILE DÙNG CHUNG MỌI MÁY):",
        "btn_save_ext": "💾 Lưu bộ lọc",
        "btn_load_ext": "📂 Nạp file",
        "safe_badge": "🛡️ AN TOÀN TUYỆT ĐỐI: CHỈ GHI THÊM & GHI ĐÈ — KHÔNG XÓA FILE ĐÍCH — BỎ QUA CÁC ĐUÔI BỊ CHẶN",
        "stat_scanned": "TỔNG FILE QUÉT",
        "stat_existing": "BỎ QUA (ĐÃ CÓ / ĐUÔI CẤM)",
        "stat_new": "CHÉP MỚI / GHI ĐÈ",
        "stat_size": "DUNG LƯỢNG CẦN CHÉP",
        "stat_error": "FILE / THƯ MỤC LỖI",
        "btn_start": "▶  QUÉT & BACKUP BỔ SUNG NGAY",
        "btn_pause": "⏸  TẠM DỪNG",
        "btn_resume": "▶  TIẾP TỤC CHÉP",
        "btn_stop": "■  DỪNG KHẨN CẤP",
        "status_need_paths": "⚠️ Vui lòng bấm [Chọn...] để chọn đủ Thư mục Nguồn và Thư mục Đích trước khi bắt đầu...",
        "status_ready": "✅ Đã sẵn sàng! Bấm [QUÉT & BACKUP BỔ SUNG NGAY] để tiến hành sao lưu...",
        "status_scanning": "Đang quét cấu trúc thư mục, lọc đuôi cấm & tính dung lượng...",
        "status_copying": "Đang sao lưu bổ sung ({pct}%): {copied}/{total} file ({size_done} / {size_total})",
        "status_paused": "⏸ ĐANG TẠM DỪNG ({pct}%) — Bấm 'TIẾP TỤC CHÉP' để sao lưu tiếp...",
        "status_done_ok": "✅ HOÀN TẤT THÀNH CÔNG 100% lúc {time} | Đã chép: {new} file | Bỏ qua đuôi cấm: {blk} file",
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
        "ext_saved_msg": "Đã lưu {count} đuôi mở rộng bị chặn vào file:\n{path}\n\nBạn có thể chép file này sang bất kỳ máy tính nào (hoặc để cùng thư mục với file .exe trên ổ di động) để tự động áp dụng.",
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
        "guide_title": "HƯỚNG DẪN SỬ DỤNG & CẬP NHẬT GITHUB",
        "guide_content": (
            "I. QUY TRÌNH SAO LƯU AN TOÀN & KIỂM TRA FILE LOG\n"
            "1. Chọn Nguồn & Đích (Bắt buộc): Bấm nút [Chọn...] ở ô Nguồn (VD: D:\\) và ô Đích trên ổ cứng di động. Phần mềm chỉ cho phép chạy khi đã chọn đủ cả hai.\n"
            "2. Bộ lọc đuôi file không cho phép chép:\n"
            "   • Nhập các đuôi muốn chặn vào ô [Đuôi file không cho phép chép] (VD: .dll, .sys, .tmp, .exe), cách nhau bằng dấu phẩy.\n"
            "   • Bấm [Lưu bộ lọc] để lưu ra file 'blocked_extensions.json' nằm ngay cạnh file .exe trên ổ di động. Khi mang ổ di động sang máy khác, phần mềm tự động nạp file này.\n"
            "3. Xem File Log chi tiết & Thư mục đã lưu:\n"
            "   • Sau khi chạy xong, tên file log tự động gắn trạng thái (LOG_THANH-CONG_... hoặc LOG_CO-LOI_...) kèm ngày giờ chính xác.\n"
            "   • Bấm [Mở File Log] để xem báo cáo tổng hợp và danh sách từng file đã copy (kèm đường dẫn Nguồn -> Đích rõ ràng để dễ dàng Ctrl+F tìm kiếm).\n"
            "   • Bấm [Mở Log Lỗi] để kiểm tra riêng các file bị khóa/lỗi (nếu có).\n"
            "   • Bấm [Mở Thư Mục Đã Lưu] để mở thẳng thư mục chứa dữ liệu vừa sao lưu.\n\n"
            "II. HƯỚNG DẪN SỬA CODE & ĐẨY BẢN CẬP NHẬT LÊN GITHUB\n"
            f"Kho lưu trữ cấu hình sẵn: https://github.com/{GITHUB_REPO}\n"
            "• Bước 1: Sửa code trong AutoBackup_Pro.py và tăng số APP_VERSION (VD: \"2.2.0\" -> \"2.2.1\"), bấm Ctrl + S.\n"
            "• Bước 2: Chạy Build_Portable.bat để xuất ra 2 file mới trong Release_Portable (AutoBackup_Pro.exe và version.json).\n"
            "• Bước 3: Vào GitHub -> [Add file] -> [Upload files] -> kéo thả đè 2 file trên và bấm [Commit changes]."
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
        "lbl_blocked": "🚫 BLOCKED EXTENSIONS (SAVED TO PORTABLE CONFIG FILE):",
        "btn_save_ext": "💾 Save Filter",
        "btn_load_ext": "📂 Load File",
        "safe_badge": "🛡️ SAFE MODE: APPEND & OVERWRITE ONLY — NEVER DELETE DESTINATION — AUTO-SKIP BLOCKED EXTENSIONS",
        "stat_scanned": "TOTAL SCANNED",
        "stat_existing": "SKIPPED (EXISTS / BLOCKED)",
        "stat_new": "NEW / OVERWRITE",
        "stat_size": "SIZE TO COPY",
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
        "status_done_ok": "✅ COMPLETED 100% SUCCESS at {time} | Copied: {new} files | Blocked ext skipped: {blk}",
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
        "ext_saved_msg": "Saved {count} blocked extensions to:\n{path}\n\nCopy this file alongside the .exe to apply the same filter on any computer.",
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
        "guide_title": "USER MANUAL & GITHUB AUTO-UPDATE GUIDE",
        "guide_content": (
            "I. SAFE BACKUP & LOG INSPECTION WORKFLOW\n"
            "1. Select Source & Destination (Mandatory): Both fields must be chosen before starting.\n"
            "2. Extension Exclusion Filter: Enter unwanted extensions (e.g. .dll, .sys, .tmp) and click [Save Filter] to export 'blocked_extensions.json' for cross-PC reuse.\n"
            "3. Detailed Readable Logs: Every session generates a structured log file tagged with SUCCESS or ERRORS, listing every copied file with full Source -> Destination paths.\n\n"
            "II. GITHUB AUTO-UPDATE WORKFLOW\n"
            f"Repository: https://github.com/{GITHUB_REPO}\n"
            "• Increment APP_VERSION in AutoBackup_Pro.py -> Run Build_Portable.bat -> Upload AutoBackup_Pro.exe & version.json to GitHub."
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
        "safe_bg": "#064e3b",
        "safe_fg": "#34d399",
        "green": "#10b981",
        "amber": "#f59e0b",
        "red": "#ef4444",
        "row_err_bg": "#3f151b",
        "table_bg": "#0f172a",
        "table_head": "#1e293b"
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
        "safe_bg": "#dcfce7",
        "safe_fg": "#15803d",
        "green": "#059669",
        "amber": "#d97706",
        "red": "#dc2626",
        "row_err_bg": "#fee2e2",
        "table_bg": "#ffffff",
        "table_head": "#e2e8f0"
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


def format_bytes(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    for unit in ("KB", "MB", "GB", "TB"):
        size_bytes /= 1024.0
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
    return f"{size_bytes:.2f} PB"


def parse_extensions(raw_text: str) -> list[str]:
    tokens = re.split(r"[,;\s]+", raw_text.strip())
    cleaned = []
    seen = set()
    for t in tokens:
        t = t.strip().lower()
        if not t:
            continue
        if t.startswith("*."):
            t = t[1:]
        elif not t.startswith("."):
            t = "." + t
        if len(t) > 1 and t not in seen:
            seen.add(t)
            cleaned.append(t)
    return cleaned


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
                 large: bool = False):
        super().__init__(parent)
        self.result = False
        self.title(title)
        self.configure(bg=theme["card"])
        self.resizable(large, large)
        self.transient(parent)
        self.grab_set()

        frame = tk.Frame(self, bg=theme["card"], padx=24, pady=20)
        frame.pack(fill="both", expand=True)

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
                relief="flat", wrap="word", width=74, height=22, padx=14, pady=12,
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

        # Bắt buộc người dùng chọn Nguồn & Đích (để trống lúc mới mở)
        self.src_var = tk.StringVar(value="")
        self.dest_var = tk.StringVar(value="")
        self.pc_var = tk.StringVar(value=os.environ.get("COMPUTERNAME", "MAY-A"))

        # Nạp danh sách đuôi mở rộng cấm chép từ file blocked_extensions.json
        initial_exts = self._load_blocked_extensions()
        self.blocked_ext_var = tk.StringVar(value=", ".join(initial_exts))

        self.src_var.trace_add("write", lambda *_: self._on_paths_changed())
        self.dest_var.trace_add("write", lambda *_: self._on_paths_changed())

        # Trạng thái vận hành
        self.is_running = False
        self.is_paused = False
        self.stop_flag = False
        self.pause_event = threading.Event()
        self.pause_event.set()

        self.stat_scanned = 0
        self.stat_existing = 0
        self.stat_blocked = 0
        self.stat_new = 0
        self.stat_error = 0
        self.bytes_to_copy = 0
        self.bytes_copied = 0
        self.progress_pct = 0.0
        self.status_key = "status_need_paths"
        self.status_kwargs = {}

        self.records: list[tuple[str, str, str, str, str]] = []
        # Lưu thông tin từng đợt backup: {session_label: {"full_log": ..., "err_log": ..., "dest_dir": ..., "has_err": bool}}
        self.session_info: dict[str, dict] = {}
        self.selected_session = tk.StringVar(value="")
        self.latest_saved_dir = ""

        self.root.geometry("1080x760")
        self.root.minsize(980, 700)
        self._build_ui()

        if self.config.get("auto_check_update", True):
            self.root.after(1500, lambda: self.check_for_updates(silent=True))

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
        # Tự tạo file mặc định lần đầu để mang sang máy khác dùng ngay
        self._write_blocked_extensions_file(DEFAULT_BLOCKED_EXTS, self.blocked_ext_path)
        return list(DEFAULT_BLOCKED_EXTS)

    def _write_blocked_extensions_file(self, ext_list: list[str], file_path: str):
        payload = {
            "app": f"{APP_NAME} - {AUTHOR_TAG}",
            "updated_at": datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "description": "Danh sach duoi mo rong khong cho phep sao luu (dung chung cho moi may)",
            "blocked_extensions": ext_list
        }
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _save_blocked_ext_ui(self):
        exts = parse_extensions(self.blocked_ext_var.get())
        self.blocked_ext_var.set(", ".join(exts))
        self._write_blocked_extensions_file(exts, self.blocked_ext_path)
        CustomModal(
            self.root, self.th,
            self.tr("ext_saved_title"),
            self.tr("ext_saved_msg").format(count=len(exts), path=self.blocked_ext_path),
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
            self.blocked_ext_var.set(", ".join(exts))
            self._write_blocked_extensions_file(exts, self.blocked_ext_path)
            CustomModal(
                self.root, self.th,
                self.tr("ext_saved_title"),
                self.tr("ext_saved_msg").format(count=len(exts), path=self.blocked_ext_path),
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
            large=True
        )

    def _has_valid_inputs(self) -> bool:
        return bool(self.src_var.get().strip() and self.dest_var.get().strip())

    def _on_paths_changed(self):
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

    def _build_ui(self):
        th = self.th
        self.root.title(f"{APP_NAME} v{APP_VERSION} - {AUTHOR_TAG}")
        self.root.configure(bg=th["bg"])

        icon_path = get_resource_path("app_icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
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
            rowheight=26,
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

        # --- HEADER BAR ---
        header = tk.Frame(self.root, bg=th["card"], height=64, padx=20, highlightbackground=th["card_border"], highlightthickness=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        left_head = tk.Frame(header, bg=th["card"])
        left_head.pack(side="left", pady=10)

        top_title = tk.Frame(left_head, bg=th["card"])
        top_title.pack(anchor="w")
        tk.Label(top_title, text=f"⚡ {APP_NAME}", font=("Segoe UI", 13, "bold"), fg=th["fg"], bg=th["card"]).pack(side="left")
        tk.Label(top_title, text=f" v{APP_VERSION} ", font=("Segoe UI", 8, "bold"), fg=th["accent_fg"], bg=th["accent"], padx=6).pack(side="left", padx=8)
        tk.Label(top_title, text=AUTHOR_TAG, font=("Segoe UI", 9, "bold"), fg=th["fg_muted"], bg=th["card"]).pack(side="left")

        tk.Label(left_head, text=self.tr("subtitle"), font=("Segoe UI", 8), fg=th["fg_muted"], bg=th["card"]).pack(anchor="w")

        right_head = tk.Frame(header, bg=th["card"])
        right_head.pack(side="right", pady=14)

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
        body = tk.Frame(self.root, bg=th["bg"], padx=20, pady=10)
        body.pack(fill="both", expand=True)

        # ROW 1: CHỌN NGUỒN - CHỌN ĐÍCH - TÊN MÁY
        cfg_grid = tk.Frame(body, bg=th["bg"])
        cfg_grid.pack(fill="x", pady=(0, 8))
        cfg_grid.columnconfigure(0, weight=4)
        cfg_grid.columnconfigure(1, weight=4)
        cfg_grid.columnconfigure(2, weight=2)

        c_src = self._card(cfg_grid, self.tr("lbl_src"))
        c_src.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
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
        c_dst.grid(row=0, column=1, sticky="nsew", padx=6)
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

        c_pc = self._card(cfg_grid, self.tr("lbl_pc"))
        c_pc.grid(row=0, column=2, sticky="nsew", padx=(6, 0))
        tk.Entry(
            c_pc, textvariable=self.pc_var, font=("Segoe UI", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        # ROW 2: BỘ LỌC ĐUÔI MỞ RỘNG CẤM CHÉP (LƯU THÀNH FILE DÙNG CHUNG)
        ext_card = self._card(body, "")
        ext_card.pack(fill="x", pady=(0, 8))
        ext_row = tk.Frame(ext_card, bg=th["card"])
        ext_row.pack(fill="x")

        tk.Label(
            ext_row, text=self.tr("lbl_blocked"), font=("Segoe UI", 8, "bold"),
            fg=th["amber"], bg=th["card"]
        ).pack(side="left", padx=(0, 8))

        tk.Entry(
            ext_row, textvariable=self.blocked_ext_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=4
        ).pack(side="left", fill="x", expand=True)

        tk.Button(
            ext_row, text=self.tr("btn_load_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["btn_neutral"], fg=th["btn_neutral_fg"], relief="flat", padx=10, pady=4, cursor="hand2",
            command=self._load_blocked_ext_ui
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            ext_row, text=self.tr("btn_save_ext"), font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._save_blocked_ext_ui
        ).pack(side="right", padx=(8, 0))

        # SAFE MODE BANNER
        safe_bar = tk.Frame(body, bg=th["safe_bg"], padx=12, pady=5)
        safe_bar.pack(fill="x", pady=(0, 8))
        tk.Label(
            safe_bar, text=self.tr("safe_badge"),
            font=("Segoe UI", 9, "bold"), fg=th["safe_fg"], bg=th["safe_bg"], anchor="w"
        ).pack(side="left")

        # ROW 3: 5 THẺ THỐNG KÊ REAL-TIME
        stats_grid = tk.Frame(body, bg=th["bg"])
        stats_grid.pack(fill="x", pady=(0, 8))
        for i in range(5):
            stats_grid.columnconfigure(i, weight=1)

        skipped_total = self.stat_existing + self.stat_blocked
        self.lbl_scanned = self._stat_card(stats_grid, 0, self.tr("stat_scanned"), f"{self.stat_scanned:,}", th["fg"])
        self.lbl_existing = self._stat_card(stats_grid, 1, self.tr("stat_existing"), f"{skipped_total:,}", th["fg_muted"])
        self.lbl_new = self._stat_card(stats_grid, 2, self.tr("stat_new"), f"{self.stat_new:,}", th["green"])
        self.lbl_size = self._stat_card(stats_grid, 3, self.tr("stat_size"), format_bytes(self.bytes_to_copy), th["accent"])
        self.lbl_error = self._stat_card(stats_grid, 4, self.tr("stat_error"), f"{self.stat_error:,}", th["red"])

        # ROW 4: THANH TIẾN TRÌNH % + 3 NÚT ĐIỀU KHIỂN
        prog_card = self._card(body, "")
        prog_card.pack(fill="x", pady=(0, 8))

        top_prog = tk.Frame(prog_card, bg=th["card"])
        top_prog.pack(fill="x", pady=(0, 6))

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
        self.progress.pack(fill="x", pady=(0, 8))

        btn_row = tk.Frame(prog_card, bg=th["card"])
        btn_row.pack(fill="x")

        can_start_visual = (not self.is_running) and self._has_valid_inputs()
        self.btn_start = tk.Button(
            btn_row, text=self.tr("btn_start"), font=("Segoe UI", 10, "bold"),
            bg=th["green"] if can_start_visual else th["btn_neutral"],
            fg="#ffffff" if can_start_visual else th["fg_muted"],
            relief="flat", padx=20, pady=8, cursor="hand2",
            state="disabled" if self.is_running else "normal",
            command=self.start_backup
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        pause_text = self.tr("btn_resume") if self.is_paused else self.tr("btn_pause")
        pause_bg = th["accent"] if self.is_paused else (th["amber"] if self.is_running else th["btn_neutral"])
        pause_fg = th["accent_fg"] if self.is_paused else ("#ffffff" if self.is_running else th["fg_muted"])

        self.btn_pause = tk.Button(
            btn_row, text=pause_text, font=("Segoe UI", 10, "bold"),
            bg=pause_bg, fg=pause_fg, relief="flat", padx=18, pady=8,
            cursor="hand2" if self.is_running else "arrow",
            state="normal" if self.is_running else "disabled",
            command=self.toggle_pause
        )
        self.btn_pause.pack(side="left", padx=(0, 8))

        self.btn_stop = tk.Button(
            btn_row, text=self.tr("btn_stop"), font=("Segoe UI", 10, "bold"),
            bg=th["red"] if self.is_running else th["btn_neutral"],
            fg="#ffffff" if self.is_running else th["fg_muted"],
            relief="flat", padx=18, pady=8,
            cursor="hand2" if self.is_running else "arrow",
            state="normal" if self.is_running else "disabled",
            command=self.stop_backup
        )
        self.btn_stop.pack(side="right")

        # ROW 5: BẢNG DANH SÁCH FILE CHI TIẾT
        tbl_card = self._card(body, "")
        tbl_card.pack(fill="both", expand=True, pady=(0, 8))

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

        self.tree.column("file", width=450, anchor="w")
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

        # ROW 6: FOOTER — CHỌN ĐỢT BACKUP + MỞ FILE LOG + MỞ LOG LỖI + MỞ THƯ MỤC ĐÃ LƯU
        footer = tk.Frame(body, bg=th["bg"])
        footer.pack(fill="x")

        tk.Label(footer, text=self.tr("session_lbl"), font=("Segoe UI", 9, "bold"), fg=th["fg_muted"], bg=th["bg"]).pack(side="left")
        self.cb_sessions = ttk.Combobox(footer, textvariable=self.selected_session, values=list(self.session_info.keys()), state="readonly", width=34)
        self.cb_sessions.pack(side="left", padx=8)

        tk.Button(
            footer, text=self.tr("btn_open_dest"), font=("Segoe UI", 9, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._open_saved_folder
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            footer, text=self.tr("btn_open_err"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["amber"], relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._open_selected_error_log
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            footer, text=self.tr("btn_open_log"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["green"], relief="flat", padx=12, pady=5, cursor="hand2",
            command=self._open_selected_full_log
        ).pack(side="right")

    def _card(self, parent, title: str) -> tk.Frame:
        th = self.th
        c = tk.Frame(parent, bg=th["card"], padx=12, pady=7, highlightbackground=th["card_border"], highlightthickness=1)
        if title:
            tk.Label(c, text=title, font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["card"], anchor="w").pack(fill="x")
        return c

    def _stat_card(self, parent, col: int, title: str, val: str, color: str) -> tk.Label:
        th = self.th
        box = tk.Frame(parent, bg=th["card"], padx=12, pady=7, highlightbackground=th["card_border"], highlightthickness=1)
        box.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 4, 0 if col == 4 else 4))
        tk.Label(box, text=title, font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["card"], anchor="w").pack(fill="x")
        lbl = tk.Label(box, text=val, font=("Segoe UI", 13, "bold"), fg=color, bg=th["card"], anchor="w")
        lbl.pack(fill="x", pady=(2, 0))
        return lbl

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
        target = info.get("dest_dir") or self.latest_saved_dir or self.dest_var.get().strip()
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

        # 1. Bắt buộc chọn đủ Nguồn và Đích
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

        # Tự lưu danh sách đuôi cấm chép mới nhất trước khi chạy
        blocked_exts = set(parse_extensions(self.blocked_ext_var.get()))
        self.blocked_ext_var.set(", ".join(sorted(blocked_exts)))
        self._write_blocked_extensions_file(sorted(blocked_exts), self.blocked_ext_path)

        pc_tag = re.sub(r'[\\/*?:"<>|]', "_", self.pc_var.get().strip() or "MAY-A")

        drive, tail = os.path.splitdrive(os.path.normpath(src_raw))
        if tail in ("", "\\"):
            sub_folder_name = f"O_Dia_{drive.replace(':', '')}"
        else:
            sub_folder_name = os.path.basename(os.path.normpath(src_raw))

        final_dest = os.path.join(dest_root, pc_tag, sub_folder_name)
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
            args=(os.path.normpath(src_raw), final_dest, log_dir, pc_tag, session_dt, session_time_str, file_stamp, blocked_exts, 6),
            daemon=True
        ).start()

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.root.after(0, lambda: self.lbl_status.config(text=self._format_status()))

    def _refresh_counters(self):
        def _upd():
            skipped_total = self.stat_existing + self.stat_blocked
            self.lbl_scanned.config(text=f"{self.stat_scanned:,}")
            self.lbl_existing.config(text=f"{skipped_total:,}")
            self.lbl_new.config(text=f"{self.stat_new:,}")
            self.lbl_size.config(text=format_bytes(self.bytes_to_copy))
            self.lbl_error.config(text=f"{self.stat_error:,}")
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
                       file_stamp: str, blocked_exts: set[str], workers: int):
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
                                else:
                                    d_stat = os.stat(dst_lp)
                                    if s_stat.st_size != d_stat.st_size or (s_stat.st_mtime - d_stat.st_mtime) > 2.0:
                                        need_copy = True
                                        is_overwrite = True

                                if need_copy:
                                    rel_display = entry.name if rel_dir == "." else os.path.join(rel_dir, entry.name)
                                    tasks.append((raw_entry_path, dst_file, rel_display, s_stat.st_size, is_overwrite))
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
        # Lưu tuple (ts_now, status_lbl, src_f, dst_f, f_size) để xuất log rõ ràng từng dòng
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
                            "size_done": format_bytes(self.bytes_copied),
                            "size_total": format_bytes(self.bytes_to_copy)
                        }
                    self._push_table_row(rel_disp, format_bytes(f_size), status_lbl, ts_now, tag_code)
                    self._refresh_counters()
            except InterruptedError:
                return
            except Exception as exc:
                with lock:
                    self.stat_error += 1
                    copy_errors.append((src_f, str(exc), ts_now))
                    self._push_table_row(rel_disp, format_bytes(f_size), f"{self.tr('tag_error')}: {exc}", ts_now, "error")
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

        # Xác định trạng thái kết quả rõ ràng để gắn vào tên file log & báo cáo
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

        # ======================================================================
        # XUẤT FILE LOG DỄ ĐỌC, TÁCH KHỐI RÕ RÀNG ĐỂ DỄ DÒ & TÌM KIẾM (CTRL + F)
        # ======================================================================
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
                f.write(f"  * Đuôi file cấm chép     : {', '.join(sorted(blocked_exts)) or '(Không có)'}\n")
                f.write("----------------------------------------------------------------------------------------------------\n")
                f.write(f"  * Tổng file đã quét      : {self.stat_scanned:,} file\n")
                f.write(f"  * Đã có sẵn (Bỏ qua)     : {self.stat_existing:,} file\n")
                f.write(f"  * Bỏ qua do đuôi cấm     : {self.stat_blocked:,} file\n")
                f.write(f"  * Chép mới / Ghi đè      : {self.stat_new:,} file (Tổng dung lượng: {format_bytes(self.bytes_copied)})\n")
                f.write(f"  * File / Thư mục bị lỗi  : {self.stat_error:,} mục\n")
                f.write("====================================================================================================\n\n")

                f.write(f"II. CHI TIẾT CÁC FILE ĐÃ SAO LƯU THÀNH CÔNG ({len(copied_records):,} FILE)\n")
                f.write("    (Mẹo: Bấm Ctrl + F và gõ tên file hoặc tên thư mục để tìm nhanh vị trí đã lưu)\n")
                f.write("====================================================================================================\n")
                if not copied_records:
                    f.write("  (Không có file mới hay file thay đổi nào cần sao lưu trong đợt này)\n")
                else:
                    for idx, (t_item, st_lbl, s_path, d_path, sz_bytes) in enumerate(copied_records, start=1):
                        f.write(f"[STT: {idx:04d}] | Ngày giờ: {t_item} | Trạng thái: {st_lbl} | Dung lượng: {format_bytes(sz_bytes)}\n")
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
                self._set_status("status_done_ok", time=end_ts, new=f"{self.stat_new:,}", blk=f"{self.stat_blocked:,}")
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
        try:
            cur_exe = sys.executable
            new_exe = os.path.join(self.app_dir, "AutoBackup_Pro_new.exe")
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