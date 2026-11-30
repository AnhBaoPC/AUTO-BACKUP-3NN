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
            "1. Select Source: Click [Browse...] on Source to pick an entire drive (e.g. D:\\) or any specific folder.\n"
            "2. Select Destination: Click [Browse...] on Destination to choose where backups are stored on your portable drive.\n"
            "3. Computer Tag: Automatically detects PC name and mirrors the exact source directory tree inside it.\n"
            "4. Non-Destructive Guarantee:\n"
            "   • Only copies NEW files and OVERWRITES modified/newer files.\n"
            "   • NEVER deletes any existing files or folders on your portable drive.\n"
            "   • Full support for Vietnamese diacritics, special characters, and Windows long paths (>260 chars).\n"
            "5. Playback Controls:\n"
            "   • [Pause / Resume Copy]: Freeze active transfers anytime and resume seamlessly without rescanning.\n"
            "   • [Emergency Stop]: Abort immediately, clean up incomplete partial files, and write session logs.\n\n"
            "II. HOW TO PUBLISH UPDATES TO GITHUB\n"
            f"Configured Repository: https://github.com/{GITHUB_REPO}\n"
            "• Step 1: Edit AutoBackup_Pro.py and increment APP_VERSION (e.g. \"2.1.0\" → \"2.1.1\"), then save.\n"
            "• Step 2: Run Build_Portable.bat to generate AutoBackup_Pro.exe and version.json inside Release_Portable.\n"
            "• Step 3: On GitHub, click [Add file] → [Upload files], drag both files in, and click [Commit changes].\n"
            "• Step 4: When launched on an online PC, the portable .exe automatically detects the new version."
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


# ==============================================================================
# VẼ ICON VECTOR SẮC NÉT BẰNG CANVAS (KHÔNG DÙNG CHỮ NHỎ HAY EMOJI LỖI FONT)
# ==============================================================================
def create_vn_flag_button(parent, active: bool, border_color: str, command) -> tk.Canvas:
    """Vẽ cờ đỏ sao vàng Việt Nam sắc nét bằng đồ họa vector."""
    w, h = 38, 26
    cv = tk.Canvas(
        parent, width=w, height=h,
        bg=border_color if active else parent["bg"],
        highlightthickness=2 if active else 0,
        highlightbackground=border_color,
        cursor="hand2"
    )
    # Nền cờ đỏ
    cv.create_rectangle(2, 2, w - 2, h - 2, fill="#da251d", outline="")
    # Tọa độ ngôi sao vàng 5 cánh ở tâm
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
    """Vẽ cờ Vương quốc Anh (Union Jack) sắc nét bằng đồ họa vector."""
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
    # Nền xanh dương đậm
    cv.create_rectangle(x0, y0, x1, y1, fill="#012169", outline="")
    # Chéo trắng
    cv.create_line(x0, y0, x1, y1, fill="#ffffff", width=4.2)
    cv.create_line(x0, y1, x1, y0, fill="#ffffff", width=4.2)
    # Chéo đỏ
    cv.create_line(x0, y0, x1, y1, fill="#c8102e", width=1.8)
    cv.create_line(x0, y1, x1, y0, fill="#c8102e", width=1.8)
    # Chữ thập trắng
    cv.create_rectangle(cx - 3.2, y0, cx + 3.2, y1, fill="#ffffff", outline="")
    cv.create_rectangle(x0, cy - 3.2, x1, cy + 3.2, fill="#ffffff", outline="")
    # Chữ thập đỏ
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
                relief="flat", wrap="word", width=72, height=22, padx=14, pady=12,
                yscrollcommand=sb.set
            )
            txt.insert("1.0", message)
            txt.configure(state="disabled")
            txt.pack(side="left", fill="both", expand=True)
            sb.config(command=txt.yview)
        else:
            tk.Label(
                frame, text=message, font=("Segoe UI", 10),
                fg=theme["fg"], bg=theme["card"], justify="left", wraplength=440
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
        self.config = self._load_config()

        self.lang = self.config.get("language", "VN")
        self.theme_name = self.config.get("theme", "DARK")

        default_src = "D:\\" if os.path.exists("D:\\") else os.environ.get("USERPROFILE", "C:\\")
        self.src_var = tk.StringVar(value=default_src)
        self.dest_var = tk.StringVar(value=f"{self.usb_root}\\BACKUP_DATA")
        self.pc_var = tk.StringVar(value=os.environ.get("COMPUTERNAME", "MAY-A"))

        # Trạng thái vận hành (Hỗ trợ Tạm dừng / Tiếp tục & Dừng khẩn cấp)
        self.is_running = False
        self.is_paused = False
        self.stop_flag = False
        self.pause_event = threading.Event()
        self.pause_event.set()  # Mặc định cho phép chạy

        self.stat_scanned = 0
        self.stat_existing = 0
        self.stat_new = 0
        self.stat_error = 0
        self.bytes_to_copy = 0
        self.bytes_copied = 0
        self.progress_pct = 0.0
        self.status_key = "status_ready"
        self.status_kwargs = {}

        self.records: list[tuple[str, str, str, str, str]] = []
        self.session_logs: dict[str, str] = {}
        self.selected_session = tk.StringVar(value="")
        self.latest_error_log = ""

        self.root.geometry("1040x720")
        self.root.minsize(960, 660)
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

    def _build_ui(self):
        th = self.th
        self.root.title(f"{APP_NAME} v{APP_VERSION} - {AUTHOR_TAG}")
        self.root.configure(bg=th["bg"])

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

        # Controls bên phải Header
        right_head = tk.Frame(header, bg=th["card"])
        right_head.pack(side="right", pady=14)

        # Nút Cập nhật
        tk.Button(
            right_head, text=self.tr("btn_update"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["accent"], relief="flat", padx=10, pady=4, cursor="hand2",
            command=lambda: self.check_for_updates(silent=False)
        ).pack(side="right", padx=(8, 0))

        # Nút Hướng dẫn
        tk.Button(
            right_head, text=self.tr("btn_guide"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["fg"], relief="flat", padx=10, pady=4, cursor="hand2",
            command=self._show_guide
        ).pack(side="right", padx=(8, 0))

        # Chuyển giao diện Tối / Sáng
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

        # Icon cờ Việt Nam & Anh vẽ vector sắc nét (Chỉ icon, không chữ)
        lang_box = tk.Frame(right_head, bg=th["input_bg"], padx=4, pady=3)
        lang_box.pack(side="right")

        vn_btn = create_vn_flag_button(lang_box, self.lang == "VN", th["accent"], lambda: self.switch_language("VN"))
        vn_btn.pack(side="left", padx=(0, 4))

        uk_btn = create_uk_flag_button(lang_box, self.lang == "EN", th["accent"], lambda: self.switch_language("EN"))
        uk_btn.pack(side="left")

        # --- MAIN CONTAINER ---
        body = tk.Frame(self.root, bg=th["bg"], padx=20, pady=12)
        body.pack(fill="both", expand=True)

        # ROW 1: 3 THẺ CẤU HÌNH CÂN ĐỐI (NGUỒN CÓ NÚT CHỌN - ĐÍCH CÓ NÚT CHỌN - TÊN MÁY)
        cfg_grid = tk.Frame(body, bg=th["bg"])
        cfg_grid.pack(fill="x", pady=(0, 8))
        cfg_grid.columnconfigure(0, weight=4)
        cfg_grid.columnconfigure(1, weight=4)
        cfg_grid.columnconfigure(2, weight=2)

        # Card 1: Nguồn + Nút Chọn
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

        # Card 2: Đích + Nút Chọn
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

        # Card 3: Tên máy / Nhân viên
        c_pc = self._card(cfg_grid, self.tr("lbl_pc"))
        c_pc.grid(row=0, column=2, sticky="nsew", padx=(6, 0))
        tk.Entry(
            c_pc, textvariable=self.pc_var, font=("Segoe UI", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        # SAFE MODE BANNER
        safe_bar = tk.Frame(body, bg=th["safe_bg"], padx=12, pady=6)
        safe_bar.pack(fill="x", pady=(0, 10))
        tk.Label(
            safe_bar, text=self.tr("safe_badge"),
            font=("Segoe UI", 9, "bold"), fg=th["safe_fg"], bg=th["safe_bg"], anchor="w"
        ).pack(side="left")

        # ROW 2: 5 THẺ THỐNG KÊ REAL-TIME
        stats_grid = tk.Frame(body, bg=th["bg"])
        stats_grid.pack(fill="x", pady=(0, 10))
        for i in range(5):
            stats_grid.columnconfigure(i, weight=1)

        self.lbl_scanned = self._stat_card(stats_grid, 0, self.tr("stat_scanned"), f"{self.stat_scanned:,}", th["fg"])
        self.lbl_existing = self._stat_card(stats_grid, 1, self.tr("stat_existing"), f"{self.stat_existing:,}", th["fg_muted"])
        self.lbl_new = self._stat_card(stats_grid, 2, self.tr("stat_new"), f"{self.stat_new:,}", th["green"])
        self.lbl_size = self._stat_card(stats_grid, 3, self.tr("stat_size"), format_bytes(self.bytes_to_copy), th["accent"])
        self.lbl_error = self._stat_card(stats_grid, 4, self.tr("stat_error"), f"{self.stat_error:,}", th["red"])

        # ROW 3: THANH TIẾN TRÌNH % + 3 NÚT ĐIỀU KHIỂN (BẮT ĐẦU | TẠM DỪNG/TIẾP TỤC | DỪNG KHẨN CẤP)
        prog_card = self._card(body, "")
        prog_card.pack(fill="x", pady=(0, 10))

        top_prog = tk.Frame(prog_card, bg=th["card"])
        top_prog.pack(fill="x", pady=(0, 6))

        self.lbl_status = tk.Label(
            top_prog, text=self._format_status(), font=("Segoe UI", 9, "bold"),
            fg=th["amber"] if self.is_paused else th["accent"], bg=th["card"], anchor="w"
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

        # Nút 1: Bắt đầu
        self.btn_start = tk.Button(
            btn_row, text=self.tr("btn_start"), font=("Segoe UI", 10, "bold"),
            bg=th["green"] if not self.is_running else th["btn_neutral"],
            fg="#ffffff" if not self.is_running else th["fg_muted"],
            relief="flat", padx=20, pady=8, cursor="hand2",
            state="disabled" if self.is_running else "normal",
            command=self.start_backup
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Nút 2: Tạm dừng / Tiếp tục chép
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

        # Nút 3: Dừng khẩn cấp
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

        # ROW 4: BẢNG DANH SÁCH FILE CHI TIẾT (CÓ ĐUÔI MỞ RỘNG, DUNG LƯỢNG, NGÀY GIỜ)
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

        self.tree.column("file", width=440, anchor="w")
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

        # ROW 5: LỊCH SỬ ĐỢT BACKUP & MỞ LOG LỖI
        footer = tk.Frame(body, bg=th["bg"])
        footer.pack(fill="x")

        tk.Label(footer, text=self.tr("session_lbl"), font=("Segoe UI", 9, "bold"), fg=th["fg_muted"], bg=th["bg"]).pack(side="left")
        self.cb_sessions = ttk.Combobox(footer, textvariable=self.selected_session, values=list(self.session_logs.keys()), state="readonly", width=24)
        self.cb_sessions.pack(side="left", padx=8)

        tk.Button(
            footer, text=self.tr("btn_open_err"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["amber"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._open_selected_error_log
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            footer, text=self.tr("btn_open_dest"), font=("Segoe UI", 9, "bold"),
            bg=th["btn_neutral"], fg=th["btn_neutral_fg"], relief="flat", padx=12, pady=4, cursor="hand2",
            command=self._open_dest_folder
        ).pack(side="right")

    def _card(self, parent, title: str) -> tk.Frame:
        th = self.th
        c = tk.Frame(parent, bg=th["card"], padx=12, pady=8, highlightbackground=th["card_border"], highlightthickness=1)
        if title:
            tk.Label(c, text=title, font=("Segoe UI", 8, "bold"), fg=th["fg_muted"], bg=th["card"], anchor="w").pack(fill="x")
        return c

    def _stat_card(self, parent, col: int, title: str, val: str, color: str) -> tk.Label:
        th = self.th
        box = tk.Frame(parent, bg=th["card"], padx=12, pady=8, highlightbackground=th["card_border"], highlightthickness=1)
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

    def _open_dest_folder(self):
        target = self.dest_var.get().strip()
        os.makedirs(target, exist_ok=True)
        os.startfile(target)

    def _open_selected_error_log(self):
        sess = self.selected_session.get()
        log_file = self.session_logs.get(sess, self.latest_error_log)
        if log_file and os.path.exists(log_file):
            os.startfile(log_file)
        else:
            log_dir = os.path.join(self.dest_var.get().strip(), "_LOGS")
            os.makedirs(log_dir, exist_ok=True)
            os.startfile(log_dir)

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
            self.pause_event.set()  # Mở khóa ngay nếu đang tạm dừng để thoát sạch

    # ==========================================================================
    # QUÉT CẤU TRÚC THƯ MỤC & SAO LƯU BỔ SUNG ĐA LUỒNG TỐI ƯU (6 LUỒNG + 4MB BUFFER)
    # ==========================================================================
    def start_backup(self):
        if self.is_running:
            return

        src_raw = self.src_var.get().strip()
        if not src_raw or not os.path.exists(win_long_path(src_raw)):
            CustomModal(self.root, self.th, "Lỗi nguồn dữ liệu", self.tr("err_no_src"), ok_text=self.tr("btn_close"))
            return

        pc_tag = re.sub(r'[\\/*?:"<>|]', "_", self.pc_var.get().strip() or "MAY-A")
        dest_root = self.dest_var.get().strip()

        drive, tail = os.path.splitdrive(os.path.normpath(src_raw))
        if tail in ("", "\\"):
            sub_folder_name = f"O_Dia_{drive.replace(':', '')}"
        else:
            sub_folder_name = os.path.basename(os.path.normpath(src_raw))

        final_dest = os.path.join(dest_root, pc_tag, sub_folder_name)
        log_dir = os.path.join(dest_root, "_LOGS")
        os.makedirs(win_long_path(final_dest), exist_ok=True)
        os.makedirs(win_long_path(log_dir), exist_ok=True)

        session_dt = datetime.datetime.now()
        session_label = session_dt.strftime("%d/%m/%Y %H:%M:%S")
        file_stamp = session_dt.strftime("%Y-%m-%d_%H%M%S")

        err_log_path = os.path.join(log_dir, f"ERROR_LOG_{pc_tag}_{file_stamp}.txt")
        full_log_path = os.path.join(log_dir, f"BACKUP_LOG_{pc_tag}_{file_stamp}.txt")

        self.latest_error_log = err_log_path
        self.session_logs[session_label] = err_log_path
        self.selected_session.set(session_label)
        self.cb_sessions["values"] = list(self.session_logs.keys())

        self.is_running = True
        self.is_paused = False
        self.stop_flag = False
        self.pause_event.set()

        self.stat_scanned = 0
        self.stat_existing = 0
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

        # 6 luồng tối ưu cân bằng giữa SSD/NVMe tốc độ cao và HDD không bị nghẽn đầu đọc
        threading.Thread(
            target=self._backup_worker,
            args=(os.path.normpath(src_raw), final_dest, session_label, full_log_path, err_log_path, 6),
            daemon=True
        ).start()

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.root.after(0, lambda: self.lbl_status.config(text=self._format_status()))

    def _refresh_counters(self):
        def _upd():
            self.lbl_scanned.config(text=f"{self.stat_scanned:,}")
            self.lbl_existing.config(text=f"{self.stat_existing:,}")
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
        """Copy theo khối đệm 4MB: đạt tốc độ tối đa và phản hồi Tạm dừng / Dừng khẩn cấp tức thì."""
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
            # Nếu dừng khẩn cấp giữa chừng, xóa file đang chép dở để tránh hỏng dữ liệu đích
            if not completed and self.stop_flag and os.path.exists(dst_lp):
                try:
                    os.remove(dst_lp)
                except Exception:
                    pass

    def _backup_worker(self, src_root: str, dst_root: str, session_label: str,
                       full_log_path: str, err_log_path: str, workers: int):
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
        copied_files_log = []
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
                    copied_files_log.append(f"[{ts_now}] [{status_lbl}] {rel_disp} ({format_bytes(f_size)})")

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

        end_ts = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        try:
            with open(full_log_path, "w", encoding="utf-8") as f:
                f.write(f"=== {APP_NAME} v{APP_VERSION} - {AUTHOR_TAG} ===\n")
                f.write(f"Trang thai        : {'DUNG KHAN CAP' if self.stop_flag else 'HOAN TAT'}\n")
                f.write(f"Thoi gian bat dau : {session_label}\n")
                f.write(f"Thoi gian ket thuc: {end_ts}\n")
                f.write(f"Nguon             : {src_root}\n")
                f.write(f"Dich              : {dst_root}\n")
                f.write(f"Tong file quet    : {self.stat_scanned}\n")
                f.write(f"Da co san (Bo qua): {self.stat_existing}\n")
                f.write(f"Chep moi / Ghi de : {self.stat_new} ({format_bytes(self.bytes_copied)})\n")
                f.write(f"File / Thu muc loi: {self.stat_error}\n")
                f.write("=" * 60 + "\n\n")
                for line in copied_files_log:
                    f.write(line + "\n")

            if copy_errors:
                with open(err_log_path, "w", encoding="utf-8") as ef:
                    ef.write(f"=== NHAT KY LOI BACKUP ({session_label} -> {end_ts}) ===\n")
                    ef.write(f"Nguon: {src_root}  -->  Dich: {dst_root}\n")
                    ef.write("=" * 60 + "\n")
                    for path_err, reason, t_err in copy_errors:
                        ef.write(f"[{t_err}] {path_err}\n    -> Ly do: {reason}\n")
        except Exception:
            pass

        def _finish_ui():
            self.is_running = False
            self.is_paused = False
            self.btn_start.config(state="normal", bg=self.th["green"], fg="#ffffff")
            self.btn_pause.config(state="disabled", text=self.tr("btn_pause"), bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")
            self.btn_stop.config(state="disabled", bg=self.th["btn_neutral"], fg=self.th["fg_muted"], cursor="arrow")
            if self.stop_flag:
                self.lbl_status.config(fg=self.th["red"])
                self._set_status("status_stopped", time=end_ts, new=f"{self.stat_new:,}")
            else:
                self.lbl_status.config(fg=self.th["green"])
                self._set_status("status_done", time=end_ts, new=f"{self.stat_new:,}", err=f"{self.stat_error:,}")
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
