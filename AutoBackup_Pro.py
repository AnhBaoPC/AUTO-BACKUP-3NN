import concurrent.futures
import datetime
import json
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
import urllib.error
import urllib.request

# ==============================================================================
# CẤU HÌNH PHIÊN BẢN & LINK GITHUB CHÍNH THỨC
# (Mỗi lần sửa code, chỉ cần tăng số APP_VERSION lên VD: "2.0.1", "2.1.0")
# ==============================================================================
APP_NAME = "AUTO BACKUP PRO"
APP_VERSION = "2.0.0"
AUTHOR_TAG = "BY ANH BẢO PC"

GITHUB_REPO = "AnhBaoPC/AUTO-BACKUP-3NN"
DEFAULT_UPDATE_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

# ==============================================================================
# TỪ ĐIỂN ĐA NGÔN NGỮ (ƯU TIÊN TIẾNG VIỆT - VN)
# ==============================================================================
LANG_TEXT = {
    "VN": {
        "subtitle": "CÔNG CỤ SAO LƯU BỔ SUNG & ĐỒNG BỘ CẤU TRÚC THƯ MỤC",
        "btn_update": "🔄 Cập nhật",
        "btn_open_dest": "📂 Mở ổ Backup",
        "btn_open_err": "⚠️ Mở Log Lỗi",
        "lbl_src": "NGUỒN DỮ LIỆU (Ổ ĐĨA D:\\ HOẶC THƯ MỤC)",
        "btn_browse": "Chọn...",
        "lbl_dest": "THƯ MỤC ĐÍCH TRÊN Ổ DI ĐỘNG",
        "lbl_pc": "TÊN MÁY / NHÂN VIÊN",
        "lbl_threads": "LUỒNG COPY",
        "safe_badge": "🛡️ CHẾ ĐỘ AN TOÀN: CHỈ GHI THÊM & GHI ĐÈ — TUYỆT ĐỐI KHÔNG XÓA FILE ĐÍCH",
        "stat_scanned": "TỔNG FILE QUÉT",
        "stat_existing": "ĐÃ CÓ SẴN (BỎ QUA)",
        "stat_new": "CHÉP MỚI / GHI ĐÈ",
        "stat_size": "DUNG LƯỢNG CẦN CHÉP",
        "stat_error": "FILE / THƯ MỤC LỖI",
        "btn_start": "▶  QUÉT & BACKUP BỔ SUNG NGAY",
        "btn_stop": "■  DỪNG LẠI",
        "status_ready": "Sẵn sàng quét cấu trúc thư mục và đối chiếu dữ liệu...",
        "status_scanning": "Đang quét cấu trúc thư mục & tính dung lượng cần chép...",
        "status_copying": "Đang sao lưu bổ sung ({pct}%): {copied}/{total} ({size_done} / {size_total})",
        "status_done": "Hoàn tất đợt backup lúc {time} | Chép mới/Ghi đè: {new} file | Lỗi: {err} file",
        "status_stopped": "Đã dừng tiến trình theo yêu cầu lúc {time}.",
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
        "btn_close": "Đóng"
    },
    "EN": {
        "subtitle": "INCREMENTAL FOLDER STRUCTURE BACKUP UTILITY",
        "btn_update": "🔄 Update",
        "btn_open_dest": "📂 Open Backup",
        "btn_open_err": "⚠️ Error Log",
        "lbl_src": "SOURCE DRIVE (D:\\ OR SPECIFIC FOLDER)",
        "btn_browse": "Browse...",
        "lbl_dest": "PORTABLE DESTINATION ROOT",
        "lbl_pc": "COMPUTER / STAFF TAG",
        "lbl_threads": "THREADS",
        "safe_badge": "🛡️ SAFE MODE: APPEND & OVERWRITE ONLY — NEVER DELETE DESTINATION FILES",
        "stat_scanned": "TOTAL SCANNED",
        "stat_existing": "ALREADY EXISTS",
        "stat_new": "NEW / OVERWRITE",
        "stat_size": "SIZE TO COPY",
        "stat_error": "FAILED ITEMS",
        "btn_start": "▶  SCAN & START INCREMENTAL BACKUP",
        "btn_stop": "■  STOP",
        "status_ready": "Ready to scan directory structure and compare files...",
        "status_scanning": "Scanning directory tree & calculating size to copy...",
        "status_copying": "Backing up ({pct}%): {copied}/{total} ({size_done} / {size_total})",
        "status_done": "Backup finished at {time} | Copied/Overwritten: {new} | Failed: {err}",
        "status_stopped": "Process stopped by user at {time}.",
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
        "btn_close": "Close"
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
    """Hỗ trợ đường dẫn dài >260 ký tự, tiếng Việt có dấu và ký tự đặc biệt trên Windows."""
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


class CustomModal(tk.Toplevel):
    """Hộp thoại thông báo tự động đồng bộ theo giao diện Sáng / Tối."""

    def __init__(self, parent, theme: dict, title: str, message: str,
                 ok_text: str = "OK", cancel_text: str = "", confirm: bool = False):
        super().__init__(parent)
        self.result = False
        self.title(title)
        self.configure(bg=theme["card"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = tk.Frame(self, bg=theme["card"], padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame, text=title, font=("Segoe UI", 12, "bold"),
            fg=theme["accent"], bg=theme["card"], anchor="w"
        ).pack(fill="x", pady=(0, 8))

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
            relief="flat", padx=18, pady=6, cursor="hand2",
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
        self.threads_var = tk.StringVar(value=str(self.config.get("threads", "8")))

        self.is_running = False
        self.stop_flag = False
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
            "threads": "8",
            "update_manifest_url": DEFAULT_UPDATE_URL,
            "auto_check_update": True
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    cfg.update(loaded)
                # Tự cập nhật nếu file config cũ đang trỏ vào link mẫu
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
        self.config["threads"] = self.threads_var.get()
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
        header = tk.Frame(self.root, bg=th["card"], height=62, padx=20, highlightbackground=th["card_border"], highlightthickness=1)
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

        theme_box = tk.Frame(right_head, bg=th["input_bg"], padx=2, pady=2)
        theme_box.pack(side="right", padx=(8, 0))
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

        lang_box = tk.Frame(right_head, bg=th["input_bg"], padx=2, pady=2)
        lang_box.pack(side="right")
        for l_code, l_lbl in (("VN", "🇻🇳 VN"), ("EN", "🇬🇧 EN")):
            active = (self.lang == l_code)
            tk.Button(
                lang_box, text=l_lbl, font=("Segoe UI", 8, "bold"),
                bg=th["accent"] if active else th["input_bg"],
                fg=th["accent_fg"] if active else th["fg_muted"],
                relief="flat", padx=8, pady=3, cursor="hand2",
                command=lambda c=l_code: self.switch_language(c)
            ).pack(side="left")

        # --- MAIN CONTAINER ---
        body = tk.Frame(self.root, bg=th["bg"], padx=20, pady=12)
        body.pack(fill="both", expand=True)

        cfg_grid = tk.Frame(body, bg=th["bg"])
        cfg_grid.pack(fill="x", pady=(0, 8))
        cfg_grid.columnconfigure(0, weight=3)
        cfg_grid.columnconfigure(1, weight=3)
        cfg_grid.columnconfigure(2, weight=2)
        cfg_grid.columnconfigure(3, weight=1)

        c_src = self._card(cfg_grid, self.tr("lbl_src"))
        c_src.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        src_row = tk.Frame(c_src, bg=th["card"])
        src_row.pack(fill="x", pady=(4, 0))
        tk.Entry(
            src_row, textvariable=self.src_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            src_row, text=self.tr("btn_browse"), font=("Segoe UI", 8, "bold"),
            bg=th["accent"], fg=th["accent_fg"], relief="flat", padx=10, pady=5, cursor="hand2",
            command=self._browse_source
        ).pack(side="right", padx=(6, 0))

        c_dst = self._card(cfg_grid, self.tr("lbl_dest"))
        c_dst.grid(row=0, column=1, sticky="nsew", padx=6)
        tk.Entry(
            c_dst, textvariable=self.dest_var, font=("Consolas", 10, "bold"),
            bg=th["input_bg"], fg=th["accent"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        c_pc = self._card(cfg_grid, self.tr("lbl_pc"))
        c_pc.grid(row=0, column=2, sticky="nsew", padx=6)
        tk.Entry(
            c_pc, textvariable=self.pc_var, font=("Segoe UI", 10, "bold"),
            bg=th["input_bg"], fg=th["fg"], insertbackground=th["fg"], relief="flat", bd=5
        ).pack(fill="x", pady=(4, 0))

        c_thr = self._card(cfg_grid, self.tr("lbl_threads"))
        c_thr.grid(row=0, column=3, sticky="nsew", padx=(6, 0))
        thr_cb = ttk.Combobox(c_thr, textvariable=self.threads_var, values=["4", "8", "16"], state="readonly", width=6)
        thr_cb.pack(fill="x", pady=(5, 0))

        safe_bar = tk.Frame(body, bg=th["safe_bg"], padx=12, pady=6)
        safe_bar.pack(fill="x", pady=(0, 10))
        tk.Label(
            safe_bar, text=self.tr("safe_badge"),
            font=("Segoe UI", 9, "bold"), fg=th["safe_fg"], bg=th["safe_bg"], anchor="w"
        ).pack(side="left")

        stats_grid = tk.Frame(body, bg=th["bg"])
        stats_grid.pack(fill="x", pady=(0, 10))
        for i in range(5):
            stats_grid.columnconfigure(i, weight=1)

        self.lbl_scanned = self._stat_card(stats_grid, 0, self.tr("stat_scanned"), f"{self.stat_scanned:,}", th["fg"])
        self.lbl_existing = self._stat_card(stats_grid, 1, self.tr("stat_existing"), f"{self.stat_existing:,}", th["fg_muted"])
        self.lbl_new = self._stat_card(stats_grid, 2, self.tr("stat_new"), f"{self.stat_new:,}", th["green"])
        self.lbl_size = self._stat_card(stats_grid, 3, self.tr("stat_size"), format_bytes(self.bytes_to_copy), th["accent"])
        self.lbl_error = self._stat_card(stats_grid, 4, self.tr("stat_error"), f"{self.stat_error:,}", th["red"])

        prog_card = self._card(body, "")
        prog_card.pack(fill="x", pady=(0, 10))

        top_prog = tk.Frame(prog_card, bg=th["card"])
        top_prog.pack(fill="x", pady=(0, 6))

        self.lbl_status = tk.Label(
            top_prog, text=self._format_status(), font=("Segoe UI", 9, "bold"),
            fg=th["accent"], bg=th["card"], anchor="w"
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

        self.btn_start = tk.Button(
            btn_row, text=self.tr("btn_start"), font=("Segoe UI", 10, "bold"),
            bg=th["green"], fg="#ffffff", relief="flat", padx=20, pady=8, cursor="hand2",
            state="disabled" if self.is_running else "normal",
            command=self.start_backup
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.btn_stop = tk.Button(
            btn_row, text=self.tr("btn_stop"), font=("Segoe UI", 10, "bold"),
            bg=th["red"] if self.is_running else th["btn_neutral"],
            fg="#ffffff" if self.is_running else th["fg_muted"],
            relief="flat", padx=18, pady=8,
            state="normal" if self.is_running else "disabled",
            command=self.stop_backup
        )
        self.btn_stop.pack(side="right")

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
    # QUÉT CẤU TRÚC THƯ MỤC & SAO LƯU BỔ SUNG (CHỈ GHI THÊM / GHI ĐÈ, KHÔNG XÓA)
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
        self.stop_flag = False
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

        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal", bg=self.th["red"], fg="#ffffff")
        self._set_status("status_scanning")

        workers = int(self.threads_var.get())
        threading.Thread(
            target=self._backup_worker,
            args=(os.path.normpath(src_raw), final_dest, session_label, full_log_path, err_log_path, workers),
            daemon=True
        ).start()

    def stop_backup(self):
        if self.is_running:
            self.stop_flag = True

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
            if self.stop_flag:
                return
            ts_now = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            try:
                shutil.copy2(win_long_path(src_f), win_long_path(dst_f))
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
            self.btn_start.config(state="normal")
            self.btn_stop.config(state="disabled", bg=self.th["btn_neutral"], fg=self.th["fg_muted"])
            if self.stop_flag:
                self._set_status("status_stopped", time=end_ts)
            else:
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
            remote_ver = data.get("version", "2.0.0").strip()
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