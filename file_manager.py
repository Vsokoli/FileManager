import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import subprocess
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
import sys
import tempfile
from pynput import keyboard
import re
import pyperclip
from threading import Thread
import xml.etree.ElementTree as ET
import ctypes
from pathlib import Path
from urllib.parse import urlencode
from datetime import datetime, timedelta, timezone
import requests
import logging
from playwright.sync_api import sync_playwright
import webbrowser


# Force Windows to use our app identity (taskbar + titlebar)
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("File.Manager.app")
except Exception:
    pass

# -------------------- GLOBAL CONSTANTS -------------------- #

PTKDB_BASE_URL   = "https://printtalk.archiv.faip.io/api/rest/production"
DEFAULT_API_KEY  = "ChM1JDVu47cKTvG3j90OSP658qPLV2"
SYMLIVE_BASE_URL = "http://sv-digitaldruck:10005/SymLive"


def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)


def set_app_icon(root):
    ico = resource_path("myicon.ico")
    if not os.path.isfile(ico):
        return
    try:
        root.iconbitmap(ico)
        root.update_idletasks()
    except Exception:
        # iconbitmap can fail depending on environment; ignore safely
        pass


# -------------------- THEMES -------------------- #
THEMES = {
    "Clasic Light": dict(
        UI_BG="#f5f6f8", UI_PANEL="#ffffff", UI_PANEL2="#eef1f5",
        UI_TEXT="#1f2937", UI_MUTED="#6b7280", UI_BORDER="#d1d5db",
        UI_ACCENT="#2563eb", UI_RED="#dc2626"
    ),

    "Clasic Graphite": dict(
        UI_BG="#1f2328", UI_PANEL="#2a2f36", UI_PANEL2="#343a43",
        UI_TEXT="#e5e7eb", UI_MUTED="#9ca3af", UI_BORDER="#4b5563",
        UI_ACCENT="#3b82f6", UI_RED="#ef4444"
    ),

    "Clasic Office Blue": dict(
        UI_BG="#0f172a", UI_PANEL="#16203a", UI_PANEL2="#1e2a4a",
        UI_TEXT="#e5e7eb", UI_MUTED="#94a3b8", UI_BORDER="#334155",
        UI_ACCENT="#2563eb", UI_RED="#ef4444"
    ),

    "Tokyo Night": dict(
        UI_BG="#1a1b26", UI_PANEL="#24283b", UI_PANEL2="#2f3549",
        UI_TEXT="#c0caf5", UI_MUTED="#9aa5ce", UI_BORDER="#414868",
        UI_ACCENT="#7aa2f7", UI_RED="#f7768e"
    ),
    "Nord Frost": dict(
        UI_BG="#2e3440", UI_PANEL="#3b4252", UI_PANEL2="#434c5e",
        UI_TEXT="#eceff4", UI_MUTED="#d8dee9", UI_BORDER="#4c566a",
        UI_ACCENT="#88c0d0", UI_RED="#bf616a"
    ),
    "Solarized Dark": dict(
        UI_BG="#002b36", UI_PANEL="#073642", UI_PANEL2="#0b4a57",
        UI_TEXT="#eee8d5", UI_MUTED="#93a1a1", UI_BORDER="#586e75",
        UI_ACCENT="#b58900", UI_RED="#dc322f"
    ),
    "Espresso": dict(
        UI_BG="#14110f", UI_PANEL="#1b1613", UI_PANEL2="#241c17",
        UI_TEXT="#f3ece7", UI_MUTED="#c7b6ac", UI_BORDER="#3a2a23",
        UI_ACCENT="#f59e0b", UI_RED="#ef4444"
    ),
    "Forest Olive": dict(
        UI_BG="#0b1411", UI_PANEL="#0f1f17", UI_PANEL2="#142a1f",
        UI_TEXT="#e7f3ed", UI_MUTED="#a7c0b5", UI_BORDER="#244336",
        UI_ACCENT="#84cc16", UI_RED="#ff5a5f"
    ),
    "Bubblegum Pink": dict(
        UI_BG="#0f0610", UI_PANEL="#1a0b1c", UI_PANEL2="#2a1030",
        UI_TEXT="#ffe9f6", UI_MUTED="#f3b2d9", UI_BORDER="#4a1d52",
        UI_ACCENT="#ff4db8", UI_RED="#ff3b5c"
    ),
    "AMOLED Purple": dict(
        UI_BG="#05060a", UI_PANEL="#0b0c14", UI_PANEL2="#12142a",
        UI_TEXT="#f4f4ff", UI_MUTED="#b6b6d6", UI_BORDER="#2a2b55",
        UI_ACCENT="#a855f7", UI_RED="#ff4d6d"
    ),
    "Cyber Red": dict(
        UI_BG="#070708", UI_PANEL="#0f0f12", UI_PANEL2="#17171c",
        UI_TEXT="#f2f2f2", UI_MUTED="#a3a3a3", UI_BORDER="#2a2a33",
        UI_ACCENT="#ff2d2d", UI_RED="#ff2d2d"
    ),
    "Retro Terminal": dict(
        UI_BG="#020403", UI_PANEL="#05110a", UI_PANEL2="#0b1c12",
        UI_TEXT="#9ef5c3", UI_MUTED="#5fbf90", UI_BORDER="#1e3d2b",
        UI_ACCENT="#22c55e", UI_RED="#ef4444"
    ),
    "Sunset Magenta": dict(
        UI_BG="#120a1f", UI_PANEL="#1c1033", UI_PANEL2="#2a1650",
        UI_TEXT="#f5e9ff", UI_MUTED="#d4b5ff", UI_BORDER="#3a2270",
        UI_ACCENT="#ec4899", UI_RED="#fb7185"
    ),
    "Graphite Teal": dict(
        UI_BG="#101418", UI_PANEL="#161b21", UI_PANEL2="#1b2230",
        UI_TEXT="#e8eaed", UI_MUTED="#a1a7b3", UI_BORDER="#2a3140",
        UI_ACCENT="#14b8a6", UI_RED="#f87171"
    ),
    "Indigo Slate": dict(
        UI_BG="#0f1115", UI_PANEL="#151922", UI_PANEL2="#1a1f2b",
        UI_TEXT="#e5e7eb", UI_MUTED="#8b93a6", UI_BORDER="#262c3a",
        UI_ACCENT="#6366f1", UI_RED="#ef4444"
    ),
    "Copper": dict(
        UI_BG="#0f0c0a", UI_PANEL="#19120f", UI_PANEL2="#241a14",
        UI_TEXT="#fff1e6", UI_MUTED="#d4b8a5", UI_BORDER="#3b2a1f",
        UI_ACCENT="#fb923c", UI_RED="#f43f5e"
    ),
    "Void Black": dict(
        UI_BG="#000000", UI_PANEL="#050505", UI_PANEL2="#0a0a0a",
        UI_TEXT="#f5f5f5", UI_MUTED="#777777", UI_BORDER="#1a1a1a",
        UI_ACCENT="#ffffff", UI_RED="#ff0000"
    ),

    "Blood Ritual": dict(
        UI_BG="#0a0000", UI_PANEL="#140000", UI_PANEL2="#1f0000",
        UI_TEXT="#ffecec", UI_MUTED="#c98a8a", UI_BORDER="#3a0000",
        UI_ACCENT="#b30000", UI_RED="#ff0000"
    ),

    "Toxic Waste": dict(
        UI_BG="#050a00", UI_PANEL="#0b1400", UI_PANEL2="#122000",
        UI_TEXT="#e6ff8f", UI_MUTED="#a3cc4a", UI_BORDER="#2b3f00",
        UI_ACCENT="#b6ff00", UI_RED="#ff3b30"
    ),

    "Ice Reactor": dict(
        UI_BG="#020b12", UI_PANEL="#05141f", UI_PANEL2="#0a2133",
        UI_TEXT="#e6f7ff", UI_MUTED="#8fbfd9", UI_BORDER="#1c3a4d",
        UI_ACCENT="#38bdf8", UI_RED="#ff4d4d"
    ),

    "Neon Abyss": dict(
        UI_BG="#050014", UI_PANEL="#0b0026", UI_PANEL2="#14003f",
        UI_TEXT="#f5e9ff", UI_MUTED="#c7a6ff", UI_BORDER="#2a0a6f",
        UI_ACCENT="#8b5cf6", UI_RED="#ff2d55"
    ),

    "Radioactive Noir": dict(
        UI_BG="#020202", UI_PANEL="#0a0a0a", UI_PANEL2="#121212",
        UI_TEXT="#d9ff00", UI_MUTED="#99b300", UI_BORDER="#1f1f1f",
        UI_ACCENT="#ccff00", UI_RED="#ff1744"
    ),

    "Desert Heat": dict(
        UI_BG="#140a05", UI_PANEL="#1f1208", UI_PANEL2="#2b1a0c",
        UI_TEXT="#fff3e0", UI_MUTED="#e0b089", UI_BORDER="#4a2a12",
        UI_ACCENT="#fb923c", UI_RED="#ef4444"
    ),

    "Ocean Trench": dict(
        UI_BG="#01070a", UI_PANEL="#031218", UI_PANEL2="#041f29",
        UI_TEXT="#dff9ff", UI_MUTED="#8ac6d1", UI_BORDER="#0b3c47",
        UI_ACCENT="#22d3ee", UI_RED="#ff6b6b"
    ),

    "Inferno Core": dict(
        UI_BG="#0c0400", UI_PANEL="#1a0700", UI_PANEL2="#260b00",
        UI_TEXT="#fff1e6", UI_MUTED="#ffb38a", UI_BORDER="#4a1300",
        UI_ACCENT="#ff6a00", UI_RED="#ff0000"
    ),

    "Synthetic Dream": dict(
        UI_BG="#080510", UI_PANEL="#120b22", UI_PANEL2="#1b1238",
        UI_TEXT="#fdf4ff", UI_MUTED="#d4b5ff", UI_BORDER="#3b2a5f",
        UI_ACCENT="#e879f9", UI_RED="#fb7185"
    ),
    "Jana Pink": dict(
        UI_BG="#E966E2", UI_PANEL="#eb4bae", UI_PANEL2="#E966E2",
        UI_TEXT="#fdf4ff", UI_MUTED="#d4b5ff", UI_BORDER="#E966E2",
        UI_ACCENT="#E966E2", UI_RED="#7e0315"
    ),

    "Pride András": dict(
        UI_BG="#e06dd7",
        UI_PANEL="#5DD481",
        UI_PANEL2="#86b7fc",
        UI_TEXT="#e6edf3",
        UI_MUTED="#051d61",
        UI_BORDER="#81004b",
        UI_ACCENT="#f5a022",
        UI_RED="#ef4444"
    ),
}
DEFAULT_THEME = "Clasic Light"

# defaults overwritten by apply_theme_globals
UI_BG = "#1a1b26"
UI_PANEL = "#24283b"
UI_PANEL2 = "#2f3549"
UI_TEXT = "#c0caf5"
UI_MUTED = "#9aa5ce"
UI_BORDER = "#414868"
UI_ACCENT = "#7aa2f7"
UI_RED = "#f7768e"


def apply_theme_globals(theme_name: str):
    theme = THEMES.get(theme_name) or THEMES.get(DEFAULT_THEME)
    globals().update(theme)


def apply_ttk_theme(root: tk.Tk):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=UI_BG)
    style.configure("TLabel", background=UI_PANEL, foreground=UI_TEXT, font=("Segoe UI", 10))
    style.configure("Muted.TLabel", background=UI_PANEL, foreground=UI_MUTED, font=("Segoe UI", 9))

    style.configure(
        "Custom.TCombobox",
        fieldbackground=UI_PANEL2,
        background=UI_PANEL2,
        foreground=UI_TEXT,
        arrowcolor=UI_TEXT,
        bordercolor=UI_BORDER,
        lightcolor=UI_BORDER,
        darkcolor=UI_BORDER
    )
    style.map(
        "Custom.TCombobox",
        fieldbackground=[("readonly", UI_PANEL2)],
        foreground=[("readonly", UI_TEXT)],
        background=[("readonly", UI_PANEL2)],
    )

    style.configure(
        "Primary.TButton",
        padding=(12, 8),
        background=UI_ACCENT,
        foreground="white",
        bordercolor=UI_ACCENT,
        focusthickness=0,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
    )
    style.map("Primary.TButton", background=[("active", UI_ACCENT), ("pressed", UI_ACCENT)])

    style.configure(
        "Ghost.TButton",
        padding=(12, 8),
        background=UI_PANEL2,
        foreground=UI_TEXT,
        bordercolor=UI_BORDER,
        focusthickness=0,
        font=("Segoe UI", 10),
        relief="flat",
    )
    style.map("Ghost.TButton", background=[("active", UI_PANEL2), ("pressed", UI_PANEL2)])

    style.configure(
        "Danger.TButton",
        padding=(12, 8),
        background=UI_RED,
        foreground="white",
        bordercolor=UI_RED,
        focusthickness=0,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
    )
    style.map("Danger.TButton", background=[("active", UI_RED), ("pressed", UI_RED)])

    return style


def style_entry(ent: tk.Entry):
    ent.configure(
        bg=UI_PANEL2,
        fg=UI_TEXT,
        insertbackground=UI_TEXT,
        relief="flat",
        highlightthickness=1,
        highlightbackground=UI_BORDER,
        highlightcolor=UI_ACCENT,
        bd=0
    )


def style_listbox(lb: tk.Listbox):
    lb.configure(
        bg=UI_PANEL2,
        fg=UI_TEXT,
        selectbackground=UI_ACCENT,
        selectforeground="white",
        relief="flat",
        highlightthickness=1,
        highlightbackground=UI_BORDER,
        highlightcolor=UI_ACCENT,
        activestyle="none",
        bd=0
    )


# ----------- NEW SWITCH LOGS (token capture + API helpers) ------------
BASE_DIR = Path(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))))
SWITCH_TOKEN_CACHE = BASE_DIR / "token_cache.json"

SWITCH_SERVER_CONFIG = {
    "Datenpool-KE":  {"ip": "10.50.4.42",   "api_port": 51088, "ui_port": 51089},
    "Datenpool-DB":  {"ip": "10.51.40.60",  "api_port": 51088, "ui_port": 51089},
    "Datenpool-MAR": {"ip": "10.10.3.46",   "api_port": 51088, "ui_port": 51089},
    "Datenpool-KL":  {"ip": "10.31.40.60",  "api_port": 51088, "ui_port": 51089},
}

JWT_RE = re.compile(r"^[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+$")
HEX_RE = re.compile(r"^[a-fA-F0-9]{32,128}$")

log_switch = logging.getLogger("switch_logs")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")


def _switch_api_base(server_key: str) -> str:
    cfg = SWITCH_SERVER_CONFIG[server_key]
    return f"http://{cfg['ip']}:{cfg['api_port']}"


def _switch_ui_login(server_key: str) -> str:
    cfg = SWITCH_SERVER_CONFIG[server_key]
    return f"http://{cfg['ip']}:{cfg['ui_port']}/#/user/login"


def _switch_target_host(server_key: str) -> str:
    cfg = SWITCH_SERVER_CONFIG[server_key]
    return f"{cfg['ip']}:{cfg['api_port']}"


def is_good_token(tok: str) -> bool:
    if not tok:
        return False
    t = tok.strip()
    if t.lower() in ("null", "none", "undefined"):
        return False
    return bool(JWT_RE.match(t) or HEX_RE.match(t) or len(t) >= 32)


def mask_token(token: str) -> str:
    if not token:
        return "***"
    return token[:6] + "..." + token[-4:] if len(token) > 10 else "***"


def _load_token_file() -> dict:
    if not SWITCH_TOKEN_CACHE.exists():
        return {"tokens": {}}
    try:
        data = json.loads(SWITCH_TOKEN_CACHE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {"tokens": {}}
        if "tokens" not in data or not isinstance(data["tokens"], dict):
            legacy = data.get("token")
            return {"tokens": {"_legacy": legacy} if isinstance(legacy, str) else {}}
        return data
    except Exception:
        return {"tokens": {}}


def load_cached_switch_token(server_key: str):
    data = _load_token_file()
    tok = data.get("tokens", {}).get(server_key)
    return tok if isinstance(tok, str) and is_good_token(tok) else None


def save_switch_token(server_key: str, token: str):
    data = _load_token_file()
    data.setdefault("tokens", {})
    data["tokens"][server_key] = token
    SWITCH_TOKEN_CACHE.parent.mkdir(parents=True, exist_ok=True)
    SWITCH_TOKEN_CACHE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def timestamp_days_ago(days: int) -> str:
    dt_local = datetime.now().astimezone() - timedelta(days=days)
    dt_utc = dt_local.astimezone(timezone.utc)
    return dt_utc.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def build_messages_url(api_base: str, any_value: str, timestamp_iso_z: str, types: list[str], limit: int = 40000) -> str:
    params = [
        ("sort", "-id"),
        ("any", any_value),
        ("timestamp", f"{timestamp_iso_z},"),
        ("limit", str(limit)),
        ("lang", "en_US"),
    ]
    for t in types:
        params.append(("type", t))
    return f"{api_base}/api/v1/messages?{urlencode(params, doseq=True)}"


def api_get(url: str, token: str) -> requests.Response:
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Authorization": f"Bearer {token}",
    }
    return requests.get(url, headers=headers, timeout=45)


def capture_token_via_browser(server_key: str, status_cb=None, timeout_ms: int = 120_000) -> str:
    api_login_url = _switch_ui_login(server_key)
    target_host = _switch_target_host(server_key)

    def set_status(msg: str):
        if status_cb:
            status_cb(msg)

    set_status("Opening browser… please login (token capture running).")
    found = {"token": None}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        def on_request(req):
            if target_host not in req.url:
                return
            auth = req.headers.get("authorization") or req.headers.get("Authorization")
            if not auth or not auth.lower().startswith("bearer "):
                return
            token = auth.split(" ", 1)[1].strip()
            if not is_good_token(token):
                return
            if not found["token"]:
                found["token"] = token
                set_status(f"Captured token: {mask_token(token)} (closing browser)")

        page.on("request", on_request)
        page.goto(api_login_url)

        waited = 0
        step = 250
        while waited < timeout_ms and not found["token"]:
            page.wait_for_timeout(step)
            waited += step

        browser.close()

    if not found["token"]:
        raise RuntimeError("No token captured. Login may not have triggered API calls.")
    save_switch_token(server_key, found["token"])
    return found["token"]
# ----------- NEW SWITCH LOGS ------------


# -------------------- Hotkey Listener -------------------- #
class HotkeyListener(Thread):
    JOB_ID_REGEX = r"[A-Z]{2}\d{2}\d{4,}X\d{2}"
    JOB_ID_REGEX2 = r"^\d+$"
    JOB_ID_REGEX3 = r"/^[A-Z]{3}\d+/"

    def __init__(self, app):
        super().__init__(daemon=True)
        self.app = app
        self.listener = None
        self.ctrl_pressed = False
        

    def run(self):
        def on_press(key):
            try:
                if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                    self.ctrl_pressed = True
                elif key == keyboard.Key.f1 and self.ctrl_pressed:
                    self.handle_ctrl_f1()
            except Exception as e:
                print(f"Error handling key press: {e}")

        def on_release(key):
            if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                self.ctrl_pressed = False

        self.listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        self.listener.start()
        self.listener.join()

    def handle_ctrl_f1(self):
        clipboard_content = pyperclip.paste().strip()
        job_id = self.validate_job_id(clipboard_content)
        bogen_id = self.validate_bogen_id(clipboard_content)
        SYM_id = self.validate_SYM_id(clipboard_content)

        if job_id:
            self.app.restore_window(job_id)
            self.app.search_base_path = self.app.server_paths[self.app.server_dropdown.get()]
        elif bogen_id:
            self.app.restore_window(bogen_id)
            self.app.search_base_path = self.app.server_paths2[self.app.server_dropdown.get()]
        elif SYM_id:
            self.app.restore_window(SYM_id)
            self.app.search_base_path = self.app.server_paths[self.app.server_dropdown.get()]
        else:
            self.app.restore_window()

    def validate_job_id(self, text):
        match = re.search(self.JOB_ID_REGEX, text)
        return match.group(0) if match else None

    def validate_bogen_id(self, text):
        match = re.match(self.JOB_ID_REGEX2, text)
        return match.group(0) if match else None

    def validate_SYM_id(self, text):
        match = re.match(self.JOB_ID_REGEX3, text)
        return match.group(0) if match else None


# -------------------- Watchdog handler-------------------- #
class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, refresh_callback):
        self.refresh_callback = refresh_callback

    def on_any_event(self, event):
        self.refresh_callback()


class FileManagerApp:
    CONFIG_FILE = "config.json"

    def __init__(self, root, job_id=None):
        self.root = root

        # --- read config early to load theme ---
        cfg = self._read_config_dict()
        saved_theme = cfg.get("ui_theme", DEFAULT_THEME)
        apply_theme_globals(saved_theme)

        # Window
        self.root.title("File Manager")
        self.root.geometry("980x650")
        self.root.minsize(860, 600)
        self.root.configure(bg=UI_BG)
        apply_ttk_theme(self.root)

        # icon
        set_app_icon(self.root)

        self.job_id = job_id
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        # Variables
        self.target_folder = None
        self.previous_folders = []
        self.current_folder = None
        self.target_folders = self.load_config()

        # Watchdog observer
        self.observer = Observer()

        # -------------------- Top bar (small) -------------------- #
        self.header = tk.Frame(self.root, bg=UI_BG)
        self.header.pack(fill=tk.X, padx=12, pady=(10, 6))
        tk.Label(self.header, text="File Manager", bg=UI_BG, fg=UI_TEXT, font=("Segoe UI", 16, "bold")).pack(anchor="w")

        # -------------------- Main content split -------------------- #
        self.content = tk.Frame(self.root, bg=UI_BG)
        self.content.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self.left_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.right_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y)

        # -------------------- ROW 1 (server row) -------------------- #
        self.server_frame = tk.Frame(self.left_frame, bg=UI_PANEL)
        self.server_frame.pack(fill=tk.X, padx=12, pady=(12, 8))

        ttk.Label(self.server_frame, text="Server", style="TLabel").pack(side=tk.LEFT)

        self.server_dropdown = ttk.Combobox(self.server_frame, state="readonly", width=16)
        self.server_dropdown["values"] = ["Datenpool-KE", "Datenpool-DB", "Datenpool-MAR", "Datenpool-KL", "KundenDaten"]
        self.server_dropdown.current(0)
        self.server_dropdown.pack(side=tk.LEFT, padx=(8, 10))

        self.bulk_jobs_button = ttk.Button(self.server_frame, text="Bulk Jobs", command=self.open_bulk_jobs, style="Ghost.TButton")
        self.bulk_jobs_button.pack(side=tk.LEFT, padx=(0, 12))

        # ----------- Switch Logs (OPEN BROWSER) ------------
        self.switch_logs_button = ttk.Button(
            self.server_frame,
            text="Switch Logs",
            command=self.open_switch_logs_browser,
            style="Ghost.TButton"
        )
        self.switch_logs_button.pack(side=tk.LEFT, padx=(0, 12))

        # Theme dropdown
        ttk.Label(self.server_frame, text="Theme", style="TLabel").pack(side=tk.LEFT, padx=(0, 6))
        self.theme_var = tk.StringVar(value=saved_theme)
        self.theme_dropdown = ttk.Combobox(
            self.server_frame,
            state="readonly",
            width=18,
            textvariable=self.theme_var,
            values=list(THEMES.keys())
        )
        self.theme_dropdown.pack(side=tk.LEFT)
        self.theme_dropdown.bind("<<ComboboxSelected>>", lambda e: self.apply_theme(self.theme_var.get()))

        # Paths
        self.server_paths = {
            "Datenpool-KE": r"\\datenpool-ke.druckhaus.local\FSH-JOBS-KE",
            "Datenpool-DB": r"\\datenpool-db.druckhaus.local\FSH-Jobs-DB",
            "Datenpool-MAR": r"\\datenpool-mar.druckhaus.local\FSH-JOBS-MAR",
            "Datenpool-KL": r"\\datenpool-kh.druckhaus.local\FSH-JOBS-KH",
            "KundenDaten": r"\\druckpool.towergroup.local\data",
        }
        self.server_paths2 = {
            "Datenpool-KE": r"\\datenpool-ke.druckhaus.local\FSH-DRUCKBOGEN-KE",
            "Datenpool-DB": r"\\datenpool-db.druckhaus.local\FSH-DRUCKBOGEN-DB",
            "Datenpool-MAR": r"\\datenpool-mar.druckhaus.local\FSH-DRUCKBOGEN-MAR",
            "Datenpool-KL": r"\\datenpool-kh.druckhaus.local\FSH-DRUCKBOGEN-KH",
            "KundenDaten": r"\\druckpool.towergroup.local\data",
        }

        # -------------------- ROW 2 (Back + Searchbar + Search button) -------------------- #
        self.search_frame = tk.Frame(self.left_frame, bg=UI_PANEL)
        self.search_frame.pack(fill=tk.X, padx=12, pady=(0, 10))

        self.back_button = ttk.Button(self.search_frame, text="Back", command=self.go_back, style="Ghost.TButton")
        self.back_button.pack(side=tk.LEFT)
        # --- Status row (PTKDB / SYM Live) ---
        self.status_frame = tk.Frame(self.left_frame, bg=UI_PANEL)
        self.status_frame.pack(fill=tk.X, padx=12, pady=(0, 10))

        self.ptkdb_label = tk.Label(
            self.status_frame, text="PTKDB: -",
            bg=UI_PANEL2, fg=UI_TEXT, font=("Segoe UI", 10, "bold"),
            padx=10, pady=8
        )
        self.ptkdb_label.pack(side=tk.LEFT, padx=(0, 10))

        self.symlive_label = tk.Label(
            self.status_frame, text="SYM Live: -",
            bg=UI_PANEL2, fg=UI_TEXT, font=("Segoe UI", 10, "bold"),
            padx=10, pady=8
        )
        self.symlive_label.pack(side=tk.LEFT)
        self.product_label = tk.Label(
        self.status_frame, text="Product: -",
        bg=UI_PANEL2, fg=UI_TEXT, font=("Segoe UI", 10, "bold"),
        padx=10, pady=8
        )
        self.product_label.pack(side=tk.LEFT, padx=(10, 10))

        self.machine_label = tk.Label(
            self.status_frame, text="Machine: -",
            bg=UI_PANEL2, fg=UI_TEXT, font=("Segoe UI", 10, "bold"),
            padx=10, pady=8
        )
        self.machine_label.pack(side=tk.LEFT)





        self.search_entry = tk.Entry(self.search_frame)
        style_entry(self.search_entry)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10), ipady=6)
        self.search_entry.bind("<Return>", lambda event: self.search_folder())

        self.search_button = ttk.Button(self.search_frame, text="Search", command=self.search_folder, style="Primary.TButton")
        self.search_button.pack(side=tk.LEFT)

        # -------------------- Files list section -------------------- #
        self.file_label = ttk.Label(self.left_frame, text="Files and Folders in Current Folder", style="TLabel", anchor="w")
        self.file_label.pack(fill=tk.X, padx=12, pady=(0, 6))

        self.file_list = tk.Listbox(self.left_frame, selectmode=tk.EXTENDED)
        style_listbox(self.file_list)
        self.file_list.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))
        self.file_list.bind("<Double-1>", self.navigate_folder)
        self.file_list.bind("<Delete>", self.delete_file)

        self.current_folder_label = ttk.Label(self.left_frame, text="Current Folder: None", style="Muted.TLabel", anchor="w")
        self.current_folder_label.pack(fill=tk.X, padx=12, pady=(0, 12))

        # -------------------- Right panel: targets / actions -------------------- #
        self.right_inner = tk.Frame(self.right_frame, bg=UI_PANEL)
        self.right_inner.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        # Top buttons row (stays at top)
        self.button_frame = tk.Frame(self.right_inner, bg=UI_PANEL)
        self.button_frame.pack(fill=tk.X, pady=(0, 10))

        self.add_folder_button = ttk.Button(
            self.button_frame, text="Add Hotfolder",
            command=self.add_folder, style="Primary.TButton"
        )
        self.add_folder_button.pack(side=tk.LEFT)

        self.remove_folder_button = ttk.Button(
            self.button_frame, text="Remove Hotfolder",
            command=self.remove_folder, style="Ghost.TButton"
        )
        self.remove_folder_button.pack(side=tk.LEFT, padx=(8, 0))

        # -------- LISTS AREA (takes all remaining height) --------
        self.lists_frame = tk.Frame(self.right_inner, bg=UI_PANEL)
        self.lists_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(self.lists_frame, text="Target Folders", style="TLabel", anchor="w").pack(fill=tk.X, pady=(0, 6))

        self.target_folder_list = tk.Listbox(self.lists_frame, selectmode=tk.SINGLE, height=8)
        style_listbox(self.target_folder_list)
        self.target_folder_list.pack(fill=tk.BOTH, expand=False, pady=(0, 10))
        self.target_folder_list.bind("<<ListboxSelect>>", self.display_folder_contents)

        self.folder_contents_label = ttk.Label(self.lists_frame, text="Folder Contents", style="TLabel", anchor="w")
        self.folder_contents_label.pack(fill=tk.X, pady=(0, 6))

        self.folder_contents_list = tk.Listbox(self.lists_frame, selectmode=tk.EXTENDED, height=8)
        style_listbox(self.folder_contents_list)
        self.folder_contents_list.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # -------- ACTIONS AREA --------
        self.actions_frame = tk.Frame(self.right_inner, bg=UI_PANEL)
        self.actions_frame.pack(fill=tk.X)

        self.actions_grid = tk.Frame(self.actions_frame, bg=UI_PANEL)
        self.actions_grid.pack(fill=tk.X)

        # 2 equal columns
        self.actions_grid.grid_columnconfigure(0, weight=1)
        self.actions_grid.grid_columnconfigure(1, weight=1)

        self.copy_button = ttk.Button(
            self.actions_grid, text="Copy to Target",
            style="Primary.TButton", command=self.copy_selected_files
        )
        self.copy_button.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

        self.open_target_button = ttk.Button(
            self.actions_grid, text="Open Target",
            style="Primary.TButton", command=self.open_target_folder
        )
        self.open_target_button.grid(row=0, column=1, sticky="ew", pady=(0, 8))

        self.fileprep_button = ttk.Button(
            self.actions_grid, text="FilePrep",
            command=self.file_prep, style="Danger.TButton"
        )
        self.fileprep_button.grid(row=1, column=0, sticky="ew", padx=(0, 8))

        self.nas_folder_button = ttk.Button(
            self.actions_grid, text="Datenpool Folder",
            command=self.open_nas_folder, style="Primary.TButton"
        )
        self.nas_folder_button.grid(row=1, column=1, sticky="ew")

        # initial load of targets
        self.load_target_folders()

    def apply_theme(self, theme_name: str):
        apply_theme_globals(theme_name)

        self.root.configure(bg=UI_BG)
        apply_ttk_theme(self.root)

        for frame_attr, bg in [
            ("header", UI_BG),
            ("content", UI_BG),
            ("left_frame", UI_PANEL),
            ("right_frame", UI_PANEL),
            ("server_frame", UI_PANEL),
            ("search_frame", UI_PANEL),
            ("right_inner", UI_PANEL),
            ("button_frame", UI_PANEL),
            ("lists_frame", UI_PANEL),
            ("actions_frame", UI_PANEL),
            ("actions_grid", UI_PANEL),
        ]:
            if hasattr(self, frame_attr):
                getattr(self, frame_attr).configure(bg=bg)

        if hasattr(self, "left_frame"):
            self.left_frame.configure(highlightbackground=UI_BORDER)
        if hasattr(self, "right_frame"):
            self.right_frame.configure(highlightbackground=UI_BORDER)
        if hasattr(self, "status_frame"):
            self.status_frame.configure(bg=UI_PANEL)

        if hasattr(self, "status_frame"):
            self.status_frame.configure(bg=UI_PANEL)

        for name in ("product_label", "machine_label"):
            if hasattr(self, name):
                getattr(self, name).configure(bg=UI_PANEL2, fg=UI_TEXT)



        if hasattr(self, "header"):
            for child in self.header.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(bg=UI_BG, fg=UI_TEXT)

        if hasattr(self, "search_entry"):
            style_entry(self.search_entry)

        for lb_name in ("file_list", "target_folder_list", "folder_contents_list"):
            if hasattr(self, lb_name):
                style_listbox(getattr(self, lb_name))

        self.root.update_idletasks()

        cfg = self._read_config_dict()
        cfg["ui_theme"] = theme_name
        self._write_config_dict(cfg)

    # -------------------- Config helpers  -------------------- #
    def _read_config_dict(self) -> dict:
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f) or {}
            except Exception:
                return {}
        return {}

    def _write_config_dict(self, data: dict) -> None:
        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception:
            pass

    def load_config(self):
        cfg = self._read_config_dict()
        return cfg.get("target_folders", [])

    def save_config(self):
        cfg = self._read_config_dict()
        cfg["target_folders"] = self.target_folders
        if hasattr(self, "theme_var"):
            cfg["ui_theme"] = self.theme_var.get()
        self._write_config_dict(cfg)

    # -------------------- Basic actions -------------------- #
    def open_nas_folder(self):
        current_folder = self.current_folder_label.cget("text").replace("Current Folder: ", "").strip()
        if not current_folder or current_folder == "None":
            messagebox.showerror("Error", "No folder is currently displayed to open.")
            return
        try:
            os.startfile(current_folder)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open Datenpool folder: {e}")

    def open_target_folder(self):
        if not self.target_folder:
            messagebox.showerror("Error", "No target folder selected.")
            return
        try:
            if os.name == 'nt':
                os.startfile(self.target_folder)
            elif os.name == 'posix':
                subprocess.call(['open', self.target_folder] if sys.platform == 'darwin' else ['xdg-open', self.target_folder])
            else:
                messagebox.showerror("Error", "Unsupported operating system.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not open target folder: {e}")

    def open_bulk_jobs(self):
        try:
            base_dir = getattr(sys, '_MEIPASS', os.path.abspath("."))
            bulk_jobs_path = os.path.join(base_dir, "bulk_jobs_manager.exe")
            if os.path.exists(bulk_jobs_path):
                subprocess.Popen([bulk_jobs_path], shell=True)
            else:
                messagebox.showerror("Error", f"Failed to open Bulk Jobs Manager: {bulk_jobs_path} not found.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    def hide_window(self):
        print("Window minimized to background. Press Ctrl+F1 to reopen.")
        self.root.withdraw()

    def restore_window(self, job_id=None):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        if job_id:
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, job_id)
            self.update_job_status_boxes(job_id)
            self.search_folder()

    # -------------------- Search logic -------------------- #
    def search_folder(self):
        folder_id = self.search_entry.get().strip()
        if not folder_id:
            messagebox.showerror("Error", "Please enter a folder ID to search.")
            return

        selected_server = self.server_dropdown.get()

        job_id_match   = re.search(HotkeyListener.JOB_ID_REGEX, folder_id)          # DE...X..
        bogen_id_match = re.match(HotkeyListener.JOB_ID_REGEX2, folder_id)          # digits
        sym_id_match   = re.match(r"(?i)^SYM\d{7,8}$", folder_id)                   # SYM1234567/8  (fixed)

        # Update PTKDB + SYM Live status boxes for ALL supported IDs
        if job_id_match or bogen_id_match or sym_id_match:
            self.update_job_status_boxes(folder_id)
        else:
            self.ptkdb_label.config(text="PTKDB: -", bg=UI_PANEL2, fg=UI_TEXT)
            self.symlive_label.config(text="SYM Live: -", bg=UI_PANEL2, fg=UI_TEXT)

        matched_folder = None

        if job_id_match:
            if selected_server == "KundenDaten":
                matched_folder = self.find_kunden_folder(folder_id)
            else:
                self.search_base_path = self.server_paths[selected_server]
                matched_folder = self.find_folder(folder_id)

        elif bogen_id_match:
            self.search_base_path = self.server_paths2[selected_server]
            matched_folder = self.find_bogen_folder(folder_id)

        elif sym_id_match:
            self.search_base_path = self.server_paths[selected_server]
            matched_folder = self.find_SYM_folder(folder_id)

        if matched_folder:
            self.load_files(matched_folder)
        else:
            messagebox.showerror("Error", f"Folder with ID {folder_id} not found.")


    def find_folder(self, folder_id):
        if len(folder_id) >= 7:
            main_folder = f"{folder_id[:7]}{'X' * 6}"
            path = os.path.join(self.search_base_path, main_folder, folder_id)
            if os.path.exists(path):
                return path
        return None

    def find_kunden_folder(self, folder_id, server="KundenDaten"):
        base_path = self.server_paths.get(server)
        if not base_path:
            return None
        if len(folder_id) >= 8:
            main_folder = f"{folder_id[:8]}{'X' * 6}"
            path = os.path.join(base_path, main_folder, folder_id)
            if os.path.exists(path):
                return path
        return None

    def find_bogen_folder(self, folder_id):
        if len(folder_id) >= 5 and folder_id.isdigit():
            main_folder = f"{folder_id[:5]}XXX"
            path = os.path.join(self.search_base_path, main_folder, folder_id)
            if os.path.exists(path):
                return path
        return None

    def find_SYM_folder(self, folder_id):
        if len(folder_id) >= 8:
            main_folder = f"{folder_id[:8]}XX"
            path = os.path.join(self.search_base_path, main_folder, folder_id)
            if os.path.exists(path):
                return path
        return None

    # -------------------- Target folders -------------------- #
    def add_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path and folder_path not in self.target_folders:
            self.target_folders.append(folder_path)
            self.save_config()
            self.load_target_folders()

    def remove_folder(self):
        selected = self.target_folder_list.curselection()
        if not selected:
            messagebox.showerror("Error", "Please select a folder to remove.")
            return
        folder_index = selected[0]
        folder_path = self.target_folders[folder_index]
        confirm = messagebox.askyesno("Confirm", f"Are you sure you want to remove the folder '{os.path.basename(folder_path)}'?")
        if confirm:
            del self.target_folders[folder_index]
            self.save_config()
            self.load_target_folders()

    def load_target_folders(self):
        self.target_folder_list.delete(0, tk.END)
        for folder in self.target_folders:
            self.target_folder_list.insert(tk.END, os.path.basename(folder))
        if self.target_folders:
            self.target_folder_list.selection_set(0)
            self.display_folder_contents()

    def display_folder_contents(self, event=None):
        selection = self.target_folder_list.curselection()
        if not selection:
            return
        folder_index = selection[0]
        folder_path = self.target_folders[folder_index]
        self.folder_contents_label.config(text=f"Folder Contents: {os.path.basename(folder_path)}")
        self.folder_contents_list.delete(0, tk.END)
        try:
            for item in os.listdir(folder_path):
                self.folder_contents_list.insert(tk.END, item)
            self.target_folder = folder_path
        except Exception as e:
            messagebox.showerror("Error", f"Could not load folder contents: {e}")

    def refresh_target_folder(self):
        if self.target_folder and self.target_folder in self.target_folders:
            index = self.target_folders.index(self.target_folder)
            self.target_folder_list.selection_clear(0, tk.END)
            self.target_folder_list.selection_set(index)
            self.display_folder_contents()

    def copy_selected_files(self):
        if not self.target_folder:
            messagebox.showerror("Error", "No target folder selected.")
            return
        if not self.current_folder:
            messagebox.showerror("Error", "No folder loaded. Please navigate to a folder first.")
            return
        selected_items = self.file_list.curselection()
        if not selected_items:
            messagebox.showerror("Error", "No files selected for copying.")
            return
        try:
            for index in selected_items:
                file_name = self.file_list.get(index)
                source_file = os.path.join(self.current_folder, file_name)
                if os.path.isfile(source_file):
                    destination_file = os.path.join(self.target_folder, file_name)
                    shutil.copy2(source_file, destination_file)
            messagebox.showinfo("Success", "Selected files copied to target folder.")
            self.refresh_target_folder()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy files: {e}")

    # -------------------- File browsing -------------------- #
    def load_files(self, folder_path):
        if self.current_folder:
            self.previous_folders.append(self.current_folder)
        self.file_list.delete(0, tk.END)
        self.current_folder_label.config(text=f"Current Folder: {folder_path}")
        try:
            for item in os.listdir(folder_path):
                self.file_list.insert(tk.END, item)
            self.current_folder = folder_path
            self.start_watchdog(folder_path)
        except Exception:
            pass

    def navigate_folder(self, event):
        if not self.current_folder:
            return
        sel = self.file_list.curselection()
        if not sel:
            return
        selected_item = self.file_list.get(sel[0])
        selected_path = os.path.join(self.current_folder, selected_item)
        if os.path.isdir(selected_path):
            self.load_files(selected_path)
        else:
            self.copy_and_open_file(selected_path)

    def copy_and_open_file(self, file_path):
        try:
            if not hasattr(self, 'temp_folder'):
                self.temp_folder = tempfile.mkdtemp()
            temp_file_path = os.path.join(self.temp_folder, os.path.basename(file_path))
            shutil.copy2(file_path, temp_file_path)
            self.last_selected_file = file_path
            self.last_temp_file = temp_file_path
            self.open_file(temp_file_path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not copy or open file: {e}")

    def open_file(self, file_path):
        try:
            if os.name == 'nt':
                os.startfile(file_path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")

    def go_back(self):
        if self.previous_folders:
            previous_folder = self.previous_folders.pop()
            self.file_list.delete(0, tk.END)
            self.current_folder_label.config(text=f"Current Folder: {previous_folder}")
            try:
                for item in os.listdir(previous_folder):
                    self.file_list.insert(tk.END, item)
                self.current_folder = previous_folder
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load previous folder: {e}")
        else:
            messagebox.showinfo("Info", "No previous folder to go back to.")

    def delete_file(self, event):
        selected_files = self.file_list.curselection()
        if not selected_files:
            messagebox.showerror("Error", "No files selected for deletion.")
            return
        try:
            for index in selected_files:
                file_name = self.file_list.get(index)
                file_path = os.path.join(self.current_folder, file_name)
                if os.path.isfile(file_path):
                    os.remove(file_path)
                else:
                    messagebox.showerror("Error", "Cannot delete folders from the server.")
            messagebox.showinfo("Success", "Selected files deleted.")
            self.load_files(self.current_folder)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete files: {e}")

    # -------------------- Watchdog -------------------- #
    def start_watchdog(self, folder_path):
        if not os.path.exists(folder_path):
            messagebox.showerror("Error", f"Folder path does not exist: {folder_path}")
            return
        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
        self.observer = Observer()
        event_handler = FileChangeHandler(self.refresh_all)
        self.observer.schedule(event_handler, folder_path, recursive=True)
        self.observer.start()

    def refresh_all(self):
        if self.current_folder:
            self.load_files(self.current_folder)
        if self.target_folder:
            self.refresh_target_folder()

    # -------------------- Switch Logs (browser open) -------------------- #
    def build_switch_ui_messages_url(self, server_key: str, any_value: str, timestamp_iso_z: str, types: list[str]) -> str:
        cfg = SWITCH_SERVER_CONFIG[server_key]
        base = f"http://{cfg['ip']}:{cfg['ui_port']}/messages"
        params = [
            ("sort", "-id"),
            ("any", any_value),
            ("timestamp", f"{timestamp_iso_z},"),
        ]
        for t in types:
            params.append(("type", t))
        return f"{base}?{urlencode(params, doseq=True)}"

    def open_switch_logs_browser(self):
        server = self.server_dropdown.get()
        if server not in SWITCH_SERVER_CONFIG:
            messagebox.showinfo("Switch Logs", f"Not configured for: {server}")
            return

        any_value = self.search_entry.get().strip()
        if not any_value:
            messagebox.showerror("Switch Logs", "Enter an ID first.")
            return

        ts = timestamp_days_ago(7)
        types = ["error"]
        url = self.build_switch_ui_messages_url(server, any_value, ts, types)  # <-- FIXED
        webbrowser.open(url)


    # ----------- FilePrep ------------
    def file_prep(self):
        if not self.current_folder:
            messagebox.showerror("Error", "No job folder loaded. Search a job first.")
            return

        sym_folder = self._find_sym_folder(self.current_folder)
        if not sym_folder:
            messagebox.showerror("Error", "SYM folder not found inside the current job folder - Go back to Main Folder.")
            return

        chosen_path = self._pick_xjdf_in_sym(sym_folder)
        if not chosen_path:
            messagebox.showerror("Error", "No valid *-live.xjdf found in SYM folder.")
            return

        location = self._read_location_from_xjdf(chosen_path)
        if not location:
            messagebox.showerror("Error", "Could not read Location from XJDF.")
            return

        target_folder = self._map_location_to_target(location)
        if not target_folder:
            messagebox.showerror("Error", f"Unknown Location '{location}'. Cannot route.")
            return

        if not os.path.exists(target_folder):
            messagebox.showerror("Error", f"Target folder not reachable:\n{target_folder}")
            return

        chosen_name = os.path.basename(chosen_path)

        if chosen_name.startswith("sw_"):
            out_name = chosen_name
        else:
            out_name = self._to_sw_name(chosen_name)

        try:
            dest_path = os.path.join(target_folder, out_name)

            if chosen_name.startswith("sw_"):
                shutil.copy2(chosen_path, dest_path)
            else:
                if not hasattr(self, "temp_folder") or not os.path.isdir(self.temp_folder):
                    self.temp_folder = tempfile.mkdtemp()

                temp_copy = os.path.join(self.temp_folder, chosen_name)
                shutil.copy2(chosen_path, temp_copy)

                temp_renamed = os.path.join(self.temp_folder, out_name)
                if os.path.exists(temp_renamed):
                    os.remove(temp_renamed)
                os.rename(temp_copy, temp_renamed)

                shutil.copy2(temp_renamed, dest_path)

            messagebox.showinfo(
                "Success",
                f"FilePrep done ✅\nLocation: {location}\nSent as:\n{out_name}\nTo:\n{target_folder}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to prepare/copy file:\n{e}")

    def _find_sym_folder(self, job_folder: str) -> str | None:
        candidates = [
            os.path.join(job_folder, "SYM"),
            os.path.join(job_folder, "Symphony"),
            os.path.join(job_folder, "sym"),
        ]
        for c in candidates:
            if os.path.isdir(c):
                return c

        try:
            for name in os.listdir(job_folder):
                p = os.path.join(job_folder, name)
                if os.path.isdir(p) and "sym" in name.lower():
                    return p
        except Exception:
            pass

        return None

    def _pick_xjdf_in_sym(self, sym_folder: str) -> str | None:
        try:
            files = os.listdir(sym_folder)
        except Exception:
            return None

        def is_live_xjdf(fn: str) -> bool:
            fn_l = fn.lower()
            return fn_l.endswith("-live.xjdf") and fn_l.endswith(".xjdf") and "-stage.xjdf" not in fn_l

        live_files = [f for f in files if os.path.isfile(os.path.join(sym_folder, f)) and is_live_xjdf(f)]
        if not live_files:
            return None

        sw_live = [f for f in live_files if f.startswith("sw_")]
        if sw_live:
            newest = max(sw_live, key=lambda f: os.path.getmtime(os.path.join(sym_folder, f)))
            return os.path.join(sym_folder, newest)

        non_sw = [f for f in live_files if not f.startswith("sw_")]
        if not non_sw:
            return None

        newest = max(non_sw, key=lambda f: os.path.getmtime(os.path.join(sym_folder, f)))
        return os.path.join(sym_folder, newest)

    def _read_location_from_xjdf(self, xjdf_path: str) -> str | None:
        try:
            tree = ET.parse(xjdf_path)
            root = tree.getroot()

            for elem in root.iter():
                if elem.tag.endswith("GeneralID"):
                    if elem.attrib.get("IDUsage") == "Location":
                        return elem.attrib.get("IDValue")
        except Exception:
            return None

        return None

    def _map_location_to_target(self, location: str) -> str | None:
        loc = (location or "").strip().upper()

        mapping = {
            "EKE": r"\\datenpool-ke.druckhaus.local\FSH-SWITCH-KE\Hotfolder\Symphony\Xjdf-IN",
            "DKE": r"\\datenpool-ke.druckhaus.local\FSH-SWITCH-KE\Hotfolder\Symphony\Xjdf-IN",
            "EDB": r"\\datenpool-db.druckhaus.local\FSH-Switch-DB\Hotfolder\Symphony\Xjdf-IN",
            "DMD": r"\\datenpool-db.druckhaus.local\FSH-Switch-DB\Hotfolder\Symphony\Xjdf-IN",
            "EHE": r"\\datenpool-mar.druckhaus.local\FSH-SWITCH-MAR\HotFolder\Symphony\Xjdf-IN",
            "EKL": r"\\datenpool-kh.druckhaus.local\FSH-SWITCH-KH\Hotfolder\Symphony\Xjdf-IN",
        }
        return mapping.get(loc)

    def _to_sw_name(self, filename: str) -> str:
        if filename.startswith("sw_"):
            return filename

        if "__" in filename:
            tail = filename.split("__", 1)[1]
        else:
            tail = filename

        tail = tail.lstrip("_")
        if tail.startswith("sw_"):
            return tail

        return "sw_" + tail
    
    # ----------- PTKDB + SYM Live status boxes ------------

    def _set_status_box(self, label: tk.Label, ok: bool, text: str):
        """PTKDB + SYM Live: green/red"""
        label.config(
            text=text,
            bg="#16a34a" if ok else "#dc2626",
            fg="white"
        )

    def _set_info_box(self, label: tk.Label, value: str | None, prefix: str):
        """Product + Machine: green/neutral"""
        v = (value or "").strip()
        if v:
            label.config(text=f"{prefix}: {v}", bg="#16a34a", fg="white")
        else:
            label.config(text=f"{prefix}: -", bg=UI_PANEL2, fg=UI_TEXT)

    def _reset_status_boxes(self):
        self.ptkdb_label.config(text="PTKDB: -", bg=UI_PANEL2, fg=UI_TEXT)
        self.symlive_label.config(text="SYM Live: -", bg=UI_PANEL2, fg=UI_TEXT)
        self.product_label.config(text="Product: -", bg=UI_PANEL2, fg=UI_TEXT)
        self.machine_label.config(text="Machine: -", bg=UI_PANEL2, fg=UI_TEXT)

    def _detect_id_kind(self, value: str) -> str:
        v = (value or "").strip()
        if re.search(HotkeyListener.JOB_ID_REGEX, v):
            return "orderId"
        if re.match(HotkeyListener.JOB_ID_REGEX2, v):  # digits -> sheetId
            return "sheetId"
        # optional, only if you really need it here
        if re.match(r"(?i)^SYM\d{7,8}$", v):
            return "sym_sheet"
        return "unknown"

    def update_job_status_boxes(self, job_id: str):
        job_id = (job_id or "").strip()
        if not job_id:
            self._set_status_box(self.ptkdb_label, False, "PTKDB: no ID")
            self._set_status_box(self.symlive_label, False, "SYM Live: no ID")
            self._set_info_box(self.product_label, None, "Product")
            self._set_info_box(self.machine_label, None, "Machine")
            return

        self._reset_status_boxes()
        kind = self._detect_id_kind(job_id)

        # -------- helpers for XML (handles root == Order and namespaces) --------
        def _local(tag: str) -> str:
            return tag.split("}", 1)[-1] if "}" in tag else tag

        def _find_first_local(root, name: str):
            target = name.lower()
            for el in root.iter():
                if _local(el.tag).lower() == target:
                    return el
            return None

        def _iter_local(root, name: str):
            target = name.lower()
            for el in root.iter():
                if _local(el.tag).lower() == target:
                    yield el

        def worker():
            # ---------------- PTKDB ----------------
            try:
                if kind == "orderId":
                    api_endpoint = "singleorder"
                elif kind in ("sheetId", "sym_sheet"):
                    api_endpoint = "sheet"
                else:
                    api_endpoint = None

                if not api_endpoint:
                    self.root.after(0, lambda: self._set_status_box(self.ptkdb_label, False, "PTKDB: unsupported"))
                else:
                    # your WORKING base url style:
                    # https://printtalk.archiv.faip.io/api/rest/production/{endpoint}?JobID=...
                    final_url = f"{PTKDB_BASE_URL}/{api_endpoint}?{urlencode({'JobID': job_id})}"
                    headers = {"x-api-key": DEFAULT_API_KEY}

                    r = requests.get(final_url, headers=headers, verify=False, timeout=15)
                    found = (r.status_code == 200)

                    self.root.after(
                        0,
                        lambda: self._set_status_box(
                            self.ptkdb_label,
                            found,
                            "PTKDB: FOUND" if found else f"PTKDB: NOT FOUND ({r.status_code})"
                        )
                    )

            except Exception as e:
                err = f"{type(e).__name__}: {str(e)[:80]}"
                self.root.after(0, lambda: self._set_status_box(self.ptkdb_label, False, f"PTKDB: {err}"))

            # ---------------- SYM LIVE ----------------
            try:
                sym_url = (
                    "http://sv-digitaldruck:10005/SymLive?"
                    + urlencode({"Type": "GetOrderDetails", "JobID": job_id})
                )

                r2 = requests.get(sym_url, timeout=15, proxies={"http": None, "https": None})

                status = step = None
                product = None
                machine = None

                if r2.status_code == 200 and (r2.text or "").strip():
                    root_xml = ET.fromstring(r2.text.strip())

                    # Order can be ROOT (<Order ...>) or nested
                    if _local(root_xml.tag).lower() == "order":
                        order = root_xml
                    else:
                        order = _find_first_local(root_xml, "Order")

                    if order is not None:
                        status = order.attrib.get("Status")
                        step = order.attrib.get("Step")

                    # Product (namespace-safe)
                    prod_node = _find_first_local(root_xml, "Product")
                    if prod_node is not None and (prod_node.text or "").strip():
                        product = prod_node.text.strip()

                    # Machine from Parameter Name="Switch-DeviceID"
                    for p in _iter_local(root_xml, "Parameter"):
                        if (p.attrib.get("Name") or "").strip() == "Switch-DeviceID":
                            if (p.text or "").strip():
                                machine = p.text.strip()
                            break

                # If no status/step -> show not ok, but keep product/machine neutral/green rules
                if not status and not step:
                    self.root.after(
                        0,
                        lambda: self._set_status_box(self.symlive_label, False, f"SYM Live: NOT FOUND ({r2.status_code})")
                    )
                    self.root.after(0, lambda: self._set_info_box(self.product_label, None, "Product"))
                    self.root.after(0, lambda: self._set_info_box(self.machine_label, None, "Machine"))
                else:
                    # YOUR RULE: Preprint + Active => RED else GREEN
                    is_red_case = (str(status).strip().lower() == "preprint" and str(step).strip().lower() == "active")
                    ok = not is_red_case

                    self.root.after(0, lambda: self._set_status_box(self.symlive_label, ok, f"SYM Live: {status} / {step}"))
                    self.root.after(0, lambda: self._set_info_box(self.product_label, product, "Product"))
                    self.root.after(0, lambda: self._set_info_box(self.machine_label, machine, "Machine"))

            except Exception as e:
                err = f"{type(e).__name__}: {str(e)[:80]}"
                self.root.after(0, lambda: self._set_status_box(self.symlive_label, False, f"SYM Live: {err}"))
                self.root.after(0, lambda: self._set_info_box(self.product_label, None, "Product"))
                self.root.after(0, lambda: self._set_info_box(self.machine_label, None, "Machine"))

        Thread(target=worker, daemon=True).start()




def main():
    root = tk.Tk()
    set_app_icon(root)
    app = FileManagerApp(root)

    hotkey_listener = HotkeyListener(app)
    hotkey_listener.start()

    root.mainloop()


if __name__ == "__main__":
    main()
