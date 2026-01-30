import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
from threading import Thread
from tkinter.ttk import Progressbar
import json
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import sys
import ctypes

# -------------------- App Identity + Icon helpers -------------------- #
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Bulk.Jobs.Manager.app")

def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel)

def set_app_icon(root):
    """Safe icon setter for Tk + PyInstaller."""
    ico = resource_path("myicon.ico")
    if not os.path.exists(ico):
        return
    try:
        root.iconbitmap(ico)
        root.update_idletasks()
    except Exception:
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
        UI_PANEL2="#94fc86",
        UI_TEXT="#e6edf3",
        UI_MUTED="#051d61",
        UI_BORDER="#81004b",
        UI_ACCENT="#f5a022",
        UI_RED="#ef4444"
    ),
}



# Globals that your styling functions use
UI_BG     = "#1e1e1e"
UI_PANEL  = "#1e1e1e"
UI_PANEL2 = "#6e0000"
UI_TEXT   = "white"
UI_MUTED  = "#aaaaaa"
UI_BORDER = "#333333"
UI_ACCENT = "#3a3a3a"
UI_RED    = "#ef4444"

DEFAULT_THEME = "Clasic Light"

def apply_theme_globals(name: str):
    """Updates global UI_* colors from selected theme."""
    global UI_BG, UI_PANEL, UI_PANEL2, UI_TEXT, UI_MUTED, UI_BORDER, UI_ACCENT, UI_RED

    # fallback if theme name not found
    t = THEMES.get(name) or THEMES.get(DEFAULT_THEME) or next(iter(THEMES.values()))

    UI_BG     = t["UI_BG"]
    UI_PANEL  = t["UI_PANEL"]
    UI_PANEL2 = t["UI_PANEL2"]
    UI_TEXT   = t["UI_TEXT"]
    UI_MUTED  = t["UI_MUTED"]
    UI_BORDER = t["UI_BORDER"]
    UI_ACCENT = t["UI_ACCENT"]
    UI_RED    = t["UI_RED"]


def apply_ttk_theme(root):
    """ttk styling."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TLabel", background=UI_PANEL, foreground=UI_TEXT)
    style.configure("Muted.TLabel", background=UI_PANEL, foreground=UI_MUTED)

    style.configure("TFrame", background=UI_PANEL)

    style.configure("Primary.TButton",
                    background=UI_ACCENT,
                    foreground="white",
                    padding=(10, 8),
                    relief="flat")
    style.map("Primary.TButton",
              background=[("active", UI_BORDER)],
              foreground=[("active", "white")])

    style.configure("Ghost.TButton",
                    background=UI_PANEL2,
                    foreground=UI_TEXT,
                    padding=(10, 8),
                    relief="flat")
    style.map("Ghost.TButton",
              background=[("active", UI_BORDER)],
              foreground=[("active", UI_TEXT)])

    style.configure("Danger.TButton",
                    background=UI_RED,
                    foreground="white",
                    padding=(10, 8),
                    relief="flat")
    style.map("Danger.TButton",
              background=[("active", UI_RED)],
              foreground=[("active", "white")])

    style.configure(
        "Custom.TCombobox",
        fieldbackground=UI_PANEL2,
        background=UI_PANEL2,
        foreground=UI_TEXT,
        arrowcolor=UI_TEXT,
        bordercolor=UI_BORDER
    )
    style.map(
        "Custom.TCombobox",
        fieldbackground=[("readonly", UI_PANEL2)],
        foreground=[("readonly", UI_TEXT)],
        background=[("readonly", UI_PANEL2)],
    )

def style_text(widget: tk.Text):
    widget.configure(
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


# -------------------- Watchdog -------------------- #
class FolderMonitorHandler(FileSystemEventHandler):
    def __init__(self, app):
        self.app = app

    def on_modified(self, event):
        self.app.refresh_folder_contents()

    def on_created(self, event):
        self.app.refresh_folder_contents()

    def on_deleted(self, event):
        self.app.refresh_folder_contents()



# -------------------- Bulk Jobs App -------------------- #
class BulkJobsApp:
    CONFIG_FILE = "bulk_jobs_config.json"

    JOB_ID_REGEX = re.compile(r"[A-Z]{2}\d{2}\d{4,}X\d{2}")
    BOGEN_EXTRACT_REGEX = re.compile(r"(?<!\d)\d{10}(?!\d)")
    BOGEN_ID_REGEX      = re.compile(r"^\d{10}$")
    SYM_ID_REGEX = re.compile(r"^[A-Z]{3}\d+")

    def __init__(self, root):
        self.root = root

        # ---- stable config path (next to exe / script) ----
        app_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
        self.CONFIG_FILE = os.path.join(app_dir, "bulk_jobs_config.json")

        self.observer = None
        self.config = self.load_config()

        # ---- theme init (GUI only) ----
        saved_theme = self.config.get("ui_theme", DEFAULT_THEME)
        self.theme_var = tk.StringVar(value=saved_theme)
        apply_theme_globals(saved_theme)

        
        self.root.title("Bulk Jobs Manager")
        self.root.geometry("720x720")
        self.root.minsize(720, 580)

        self.root.configure(bg=UI_BG)
        apply_ttk_theme(self.root)
        set_app_icon(self.root)

        # ==================== COMPACT VALUES ====================
        PAD_X = 8
        PAD_Y_TOP = 8
        GAP = 6
        PANEL_PAD = 8
        INNER_PAD = 8

        # -------------------- Header (compact) -------------------- #
        self.header = tk.Frame(self.root, bg=UI_BG)
        self.header.pack(fill=tk.X, padx=PAD_X, pady=(PAD_Y_TOP, GAP))

        tk.Label(
            self.header, text="Bulk Jobs Manager",
            bg=UI_BG, fg=UI_TEXT,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")


    # -------------------- Main content (compact grid) -------------------- #
        self.content = tk.Frame(self.root, bg=UI_BG)
        self.content.pack(fill=tk.BOTH, expand=True, padx=PAD_X, pady=(0, PAD_X))

        self.content.grid_columnconfigure(0, weight=1, uniform="cols")
        self.content.grid_columnconfigure(1, weight=1, uniform="cols")

        # rows: 0 + 1 are fixed height, 2 + 3 expand
        self.content.grid_rowconfigure(0, weight=0)
        self.content.grid_rowconfigure(1, weight=0)
        self.content.grid_rowconfigure(2, weight=1)
        self.content.grid_rowconfigure(3, weight=1)

        # -------------------- Row 0: server + folder + theme -------------------- #
        self.server_frame = tk.Frame(
            self.content,
            bg=UI_PANEL,
            highlightthickness=1,
            highlightbackground=UI_BORDER
        )
        self.server_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, GAP))

        self.server_frame.grid_columnconfigure(6, weight=1)

        # Server
        ttk.Label(self.server_frame, text="Server", style="TLabel")\
            .grid(row=0, column=0, sticky="w", padx=(INNER_PAD, 0), pady=4)

        self.server_dropdown = ttk.Combobox(self.server_frame, state="readonly", width=18, style="Custom.TCombobox")
        self.server_dropdown["values"] = ["KE_Datenpool", "DB_Datenpool", "MAR_Datenpool", "KH_Datenpool"]
        self.server_dropdown.current(0)
        self.server_dropdown.grid(row=0, column=1, sticky="w", padx=(6, 10), pady=6)

        ttk.Label(self.server_frame, text="Job Folder", style="TLabel").grid(row=0, column=2, sticky="w", pady=6)

        self.folder_dropdown = ttk.Combobox(self.server_frame, state="readonly", width=18, style="Custom.TCombobox")
        self.folder_dropdown["values"] = ["artwork", "Druckdaten", "impFiles", "Log", "originale", "SYM", "thumbnail"]
        self.folder_dropdown.set(self.config.get("job_folder", "originale"))
        self.folder_dropdown.grid(row=0, column=3, sticky="w", padx=(6, 10), pady=6)

        ttk.Label(self.server_frame, text="Theme", style="TLabel").grid(row=0, column=4, sticky="w", pady=6)

        self.theme_dropdown = ttk.Combobox(
            self.server_frame, state="readonly", width=18,
            textvariable=self.theme_var, style="Custom.TCombobox",
        )
        self.theme_dropdown["values"] = list(THEMES.keys())
        self.theme_dropdown.grid(row=0, column=5, sticky="w", padx=(6, INNER_PAD), pady=6)
        self.theme_dropdown.bind("<<ComboboxSelected>>", self._on_theme_change)

        # -------------------- Row 1: file types + progress + open folder -------------------- #
        self.file_types_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.file_types_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, GAP))
        self.file_types_frame.grid_columnconfigure(1, weight=1)

        self.file_types_button = ttk.Button(
            self.file_types_frame, text="Select File Types",
            command=self.open_file_types_window, style="Ghost.TButton",
        )
        self.file_types_button.grid(row=0, column=0, sticky="w", padx=INNER_PAD, pady=6)

        self.progress = Progressbar(self.file_types_frame, orient=tk.HORIZONTAL, length=190, mode="determinate")
        self.progress.grid(row=0, column=1, sticky="ew", padx=(8, 8), pady=6)

        self.open_folder_button = ttk.Button(
            self.file_types_frame, text="Open Target Folder",
            command=self.open_selected_target_folder, style="Ghost.TButton",
        )
        self.open_folder_button.grid(row=0, column=2, sticky="e", padx=(0, INNER_PAD), pady=6)

        # -------------------- Row 2 left: input -------------------- #
        self.input_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.input_frame.grid(row=2, column=0, sticky="nsew", padx=(0, GAP))
        self.input_frame.grid_rowconfigure(1, weight=1)
        self.input_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(self.input_frame, text="Input Job Data", style="TLabel").grid(row=0, column=0, sticky="w", padx=INNER_PAD, pady=(6, 0))

        self.input_text = tk.Text(self.input_frame, height=5, wrap="word")
        style_text(self.input_text)
        self.input_text.grid(row=1, column=0, sticky="nsew", padx=INNER_PAD, pady=(6, 6))

        # -------------------- Row 2 right: target folders -------------------- #
        self.target_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.target_frame.grid(row=2, column=1, sticky="nsew", padx=(GAP, 0))
        self.target_frame.grid_rowconfigure(1, weight=1)
        self.target_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(self.target_frame, text="Target Folders", style="TLabel").grid(row=0, column=0, sticky="w", padx=INNER_PAD, pady=(6, 0))

        self.target_folder_listbox = tk.Listbox(self.target_frame, selectmode=tk.SINGLE, height=5)
        style_listbox(self.target_folder_listbox)
        self.target_folder_listbox.grid(row=1, column=0, sticky="nsew", padx=INNER_PAD, pady=(6, 6))

        for folder in self.config.get("target_folders", []):
            self.target_folder_listbox.insert(tk.END, os.path.basename(folder))
        self.target_folder_listbox.bind("<<ListboxSelect>>", self.on_target_folder_select)

        # -------------------- Row 3 left: extracted + buttons -------------------- #
        self.extracted_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.extracted_frame.grid(row=3, column=0, sticky="nsew", padx=(0, GAP), pady=(GAP, 0))
        self.extracted_frame.grid_rowconfigure(1, weight=1)
        self.extracted_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(self.extracted_frame, text="Extracted Job IDs", style="TLabel").grid(row=0, column=0, sticky="w", padx=INNER_PAD, pady=(6, 0))

        self.extracted_text = tk.Text(self.extracted_frame, height=5, wrap="word")
        style_text(self.extracted_text)
        self.extracted_text.grid(row=1, column=0, sticky="nsew", padx=INNER_PAD, pady=(6, 6))

        self.action_frame = tk.Frame(self.extracted_frame, bg=UI_PANEL)
        self.action_frame.grid(row=2, column=0, sticky="w", padx=INNER_PAD, pady=(0, 6))

        self.extract_button = ttk.Button(self.action_frame, text="Extract IDs", command=self.extract_job_ids, style="Primary.TButton")
        self.extract_button.pack(side=tk.LEFT)

        self.copy_button = ttk.Button(self.action_frame, text="Copy Files", command=self.start_copy_thread, style="Primary.TButton")
        self.copy_button.pack(side=tk.LEFT, padx=(6, 0))

        # -------------------- Row 3 right: folder contents + add/remove -------------------- #
        self.contents_frame = tk.Frame(self.content, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        self.contents_frame.grid(row=3, column=1, sticky="nsew", padx=(GAP, 0), pady=(GAP, 0))
        self.contents_frame.grid_rowconfigure(1, weight=1)
        self.contents_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(self.contents_frame, text="Folder Contents", style="TLabel").grid(row=0, column=0, sticky="w", padx=INNER_PAD, pady=(6, 0))

        self.folder_contents_listbox = tk.Listbox(self.contents_frame, selectmode=tk.EXTENDED, height=5)
        style_listbox(self.folder_contents_listbox)
        self.folder_contents_listbox.grid(row=1, column=0, sticky="nsew", padx=INNER_PAD, pady=(6, 6))
        self.folder_contents_listbox.bind("<Delete>", self.delete_target_file)

        self.button_frame = tk.Frame(self.contents_frame, bg=UI_PANEL)
        self.button_frame.grid(row=2, column=0, sticky="ew", padx=INNER_PAD, pady=(0, 6))

        self.add_folder_button = ttk.Button(self.button_frame, text="Add Hotfolder", command=self.add_target_folder, style="Primary.TButton")
        self.add_folder_button.pack(side=tk.LEFT)

        self.remove_folder_button = ttk.Button(self.button_frame, text="Remove Hotfolder", command=self.remove_target_folder, style="Ghost.TButton")
        self.remove_folder_button.pack(side=tk.LEFT, padx=(6, 0))

        self.selected_file_types = []


        # ---- Paths ----
        self.server_jobs_paths = {
            "KE_Datenpool": r"\\datenpool-ke.druckhaus.local\FSH-JOBS-KE",
            "DB_Datenpool": r"\\datenpool-db.druckhaus.local\FSH-JOBS-DB",
            "MAR_Datenpool": r"\\datenpool-mar.druckhaus.local\FSH-JOBS-MAR",
            "KH_Datenpool": r"\\datenpool-kh.druckhaus.local\FSH-JOBS-KH",
        }
        self.server_bogen_paths = {
            "KE_Datenpool": r"\\datenpool-ke.druckhaus.local\FSH-DRUCKBOGEN-KE",
            "DB_Datenpool": r"\\datenpool-db.druckhaus.local\FSH-DRUCKBOGEN-DB",
            "MAR_Datenpool": r"\\datenpool-mar.druckhaus.local\FSH-DRUCKBOGEN-MAR",
            "KH_Datenpool": r"\\datenpool-kh.druckhaus.local\FSH-DRUCKBOGEN-KH",
        }

        self.apply_theme(saved_theme)



    # -------------------- Theme handling (GUI only) -------------------- #
    def _on_theme_change(self, event=None):
        name = self.theme_var.get()
        self.apply_theme(name)

    def apply_theme(self, theme_name: str):
        apply_theme_globals(theme_name)

        self.root.configure(bg=UI_BG)
        apply_ttk_theme(self.root)

        # base frames
        for w in (self.header, self.content):
            w.configure(bg=UI_BG)

        # panels
        for w in (
            self.server_frame,
            self.file_types_frame,
            self.input_frame,
            self.extracted_frame,
            self.target_frame,
            self.contents_frame,
        ):
            w.configure(bg=UI_PANEL, highlightbackground=UI_BORDER)

        # inner frames
        for w in (
            self.action_frame,
            self.button_frame,
        ):
            w.configure(bg=UI_PANEL)

        # header labels
        for child in self.header.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(bg=UI_BG, fg=UI_TEXT)

        # widgets
        style_text(self.input_text)
        style_text(self.extracted_text)
        style_listbox(self.target_folder_listbox)
        style_listbox(self.folder_contents_listbox)

        # save theme
        self.config["ui_theme"] = theme_name
        self.save_config()

        self.root.update_idletasks()


    # -------------------- Functions below are (logic) -------------------- #
    def resolve_job_path(self, server_name: str, job_id: str, job_folder: str) -> str:
        job_id = (job_id or "").strip()
        job_folder = (job_folder or "").strip()

        if self.BOGEN_ID_REGEX.fullmatch(job_id):
            base = self.server_bogen_paths.get(server_name)
            if not base:
                return ""
            prefix = f"{job_id[:5]}XXX"
            root_path = os.path.join(base, prefix, job_id)
            if not os.path.exists(root_path):
                return ""
            if job_folder:
                sub = os.path.join(root_path, job_folder)
                if os.path.exists(sub):
                    return sub
            return root_path

        if self.JOB_ID_REGEX.fullmatch(job_id) or self.JOB_ID_REGEX.search(job_id):
            base = self.server_jobs_paths.get(server_name)
            if not base:
                return ""
            if len(job_id) < 7:
                return ""
            main_folder = f"{job_id[:7]}{'X' * 6}"
            root_path = os.path.join(base, main_folder, job_id)

            if not os.path.exists(root_path):
                return ""
            if job_folder:
                sub = os.path.join(root_path, job_folder)
                if os.path.exists(sub):
                    return sub
            return root_path

        if re.fullmatch(r"SYM\d+", job_id, flags=re.IGNORECASE):
            base = self.server_jobs_paths.get(server_name)
            if not base:
                return ""
            if len(job_id) < 8:
                return ""
            prefix = f"{job_id[:8]}XX"
            root_path = os.path.join(base, prefix, job_id)

            if not os.path.exists(root_path):
                return ""
            if job_folder:
                sub = os.path.join(root_path, job_folder)
                if os.path.exists(sub):
                    return sub
            return root_path

        return ""

    def open_selected_target_folder(self):
        selected = self.target_folder_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "No target folder selected.")
            return
        folder_name = self.target_folder_listbox.get(selected[0])
        folder_path = next(
            (folder for folder in self.config["target_folders"] if os.path.basename(folder) == folder_name), None
        )
        if folder_path and os.path.exists(folder_path):
            os.startfile(folder_path)
        else:
            messagebox.showerror("Error", "Selected folder does not exist.")

    def add_target_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path and folder_path not in self.config.get("target_folders", []):
            self.config.setdefault("target_folders", []).append(folder_path)
            self.target_folder_listbox.insert(tk.END, os.path.basename(folder_path))
            self.save_config()

    def remove_target_folder(self):
        selected = self.target_folder_listbox.curselection()
        if selected:
            folder_name = self.target_folder_listbox.get(selected[0])
            folder_path = next((folder for folder in self.config["target_folders"] if os.path.basename(folder) == folder_name), None)
            if folder_path:
                self.config["target_folders"].remove(folder_path)
                self.target_folder_listbox.delete(selected[0])
                self.save_config()

    def on_target_folder_select(self, event=None):
        self.display_folder_contents(event)

    def display_folder_contents(self, event=None):
        selected = self.target_folder_listbox.curselection()
        if not selected:
            self.stop_monitoring_folder()
            self.folder_contents_listbox.delete(0, tk.END)
            return
        folder_name = self.target_folder_listbox.get(selected[0])
        folder_path = next((folder for folder in self.config.get("target_folders", []) if os.path.basename(folder) == folder_name), None)
        if not folder_path or not os.path.exists(folder_path):
            messagebox.showerror("Error", f"Folder does not exist: {folder_path}")
            return

        self.folder_contents_listbox.delete(0, tk.END)
        try:
            for item in os.listdir(folder_path):
                self.folder_contents_listbox.insert(tk.END, item)
            self.start_monitoring_folder(folder_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load contents: {e}")

    def refresh_folder_contents(self):
        self.display_folder_contents()

    def start_monitoring_folder(self, folder_path):
        self.stop_monitoring_folder()
        self.observer = Observer()
        event_handler = FolderMonitorHandler(self)
        self.observer.schedule(event_handler, folder_path, recursive=False)
        self.observer.start()

    def stop_monitoring_folder(self):
        if self.observer and self.observer.is_alive():
            try:
                self.observer.stop()
                self.observer.join(timeout=1)
            except RuntimeError:
                print("Observer thread is already being joined.")
            finally:
                self.observer = None

    def load_config(self):
        if os.path.exists(self.CONFIG_FILE):
            with open(self.CONFIG_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        return {}

    def save_config(self):
        # keep current job_folder in config too
        try:
            self.config["job_folder"] = self.folder_dropdown.get()
        except Exception:
            pass

        with open(self.CONFIG_FILE, "w", encoding="utf-8") as file:
            json.dump(self.config, file, indent=4)

    def start_copy_thread(self):
        selected_target = self.target_folder_listbox.curselection()
        if not selected_target:
            messagebox.showerror("Error", "No target folder selected.")
            return

        target_folder_name = self.target_folder_listbox.get(selected_target[0])
        target_folder_path = next(
            (folder for folder in self.config.get("target_folders", [])
             if os.path.basename(folder) == target_folder_name),
            None
        )
        if not target_folder_path:
            messagebox.showerror("Error", "Invalid target folder.")
            return

        job_ids_raw = self.extracted_text.get("1.0", tk.END).strip().splitlines()
        job_ids = [jid.strip() for jid in job_ids_raw if jid.strip()]
        if not job_ids:
            messagebox.showerror("Error", "No job IDs to process.")
            return

        server_name = self.server_dropdown.get()
        job_folder = self.folder_dropdown.get()
        selected_types = list(self.selected_file_types)

        self.progress['value'] = 0

        Thread(
            target=self.copy_files_worker,
            args=(job_ids, server_name, job_folder, target_folder_path, selected_types),
            daemon=True
        ).start()

    def matches_selected(self, file_name, selected_types):
        if not selected_types:
            return True

        name_lower = file_name.lower()

        wants_live = any(t.lower() == "-live.xjdf" for t in selected_types)
        wants_stage = any(t.lower() == "-stage.xjdf" for t in selected_types)
        wants_all_xjdf = any(t.lower() == ".xjdf" for t in selected_types)

        if name_lower.endswith(".xjdf"):
            if wants_all_xjdf:
                return True
            if wants_live and name_lower.endswith("-live.xjdf"):
                return True
            if wants_stage and name_lower.endswith("-stage.xjdf"):
                return True
            if wants_live or wants_stage:
                return False

        return any(name_lower.endswith(t.lower()) for t in selected_types)

    def copy_files_worker(self, job_ids, server_name, job_folder, target_folder_path, selected_types):
        try:
            self.stop_monitoring_folder()

            total_jobs = len(job_ids)
            completed_jobs = 0
            warnings = []
            errors = []
            copied_count = 0
            copied_paths = []

            def set_progress(pct):
                self.root.after(0, lambda: self.progress.config(value=pct))

            def show_info(title, text):
                self.root.after(0, lambda: messagebox.showinfo(title, text))

            def show_warn(title, text):
                self.root.after(0, lambda: messagebox.showwarning(title, text))

            def show_error(title, text):
                self.root.after(0, lambda: messagebox.showerror(title, text))

            for job_id in job_ids:
                job_id = (job_id or "").strip()
                job_path = self.resolve_job_path(server_name, job_id, job_folder)

                if not job_path:
                    warnings.append(f"Not found (resolve_job_path returned empty): {job_id}")
                    completed_jobs += 1
                    set_progress((completed_jobs / total_jobs) * 100)
                    continue

                if not os.path.exists(job_path):
                    warnings.append(f"Path does not exist: {job_id} -> {job_path}")
                    completed_jobs += 1
                    set_progress((completed_jobs / total_jobs) * 100)
                    continue

                try:
                    for root, dirs, files in os.walk(job_path):
                        for file_name in files:
                            if self.matches_selected(file_name, selected_types):
                                src = os.path.join(root, file_name)
                                dst = os.path.join(target_folder_path, file_name)
                                try:
                                    shutil.copy2(src, dst)
                                    copied_count += 1
                                    copied_paths.append(dst)
                                except Exception as e:
                                    errors.append(f"Copy failed: {src} -> {e}")

                        if root == job_path:
                            continue
                        break

                except Exception as e:
                    errors.append(f"Failed to access {job_path}: {e}")

                completed_jobs += 1
                set_progress((completed_jobs / total_jobs) * 100)

            if (job_folder or "").strip().upper() == "SYM":
                try:
                    rename_files_in_folder(target_folder_path)
                except Exception as e:
                    errors.append(f"Renaming failed: {e}")

            show_info("Done", f"Completed. Copied files: {copied_count}")

            if warnings:
                show_warn("Warnings", "\n".join(warnings[:200]))
            if errors:
                show_error("Errors", "\n".join(errors[:200]))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Copy crashed", str(e)))
        finally:
            self.root.after(0, lambda: self.start_monitoring_folder(target_folder_path))

    def delete_target_file(self, event):
        selected_items = self.folder_contents_listbox.curselection()
        if not selected_items:
            messagebox.showerror("Error", "No files selected for deletion.")
            return
        try:
            for index in selected_items:
                file_name = self.folder_contents_listbox.get(index)
                selected = self.target_folder_listbox.curselection()
                folder_path = None
                if selected:
                    folder_name = self.target_folder_listbox.get(selected[0])
                    folder_path = next(
                        (folder for folder in self.config["target_folders"] if os.path.basename(folder) == folder_name),
                        None
                    )
                if folder_path:
                    file_path = os.path.join(folder_path, file_name)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
            self.refresh_folder_contents()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete files: {e}")

    def open_file_types_window(self):
        window = tk.Toplevel(self.root)
        window.title("Select File Types")
        window.geometry("320x460")
        window.configure(bg=UI_BG)
        set_app_icon(window)

        self.file_types = [
            "INFO.xml", "PRINT.pdf", ".ppf", ".jdf", ".ppxml", ".log",
            ".xjdf", "-live.xjdf", "-stage.xjdf",
            ".pdf", ".xml", ".ptk", ".zip"
        ]

        self.file_type_vars = {}
        for file_type in self.file_types:
            var = tk.BooleanVar(value=file_type in self.selected_file_types)
            cb = tk.Checkbutton(
                window,
                text=file_type,
                variable=var,
                bg=UI_BG,
                fg=UI_TEXT,
                selectcolor=UI_PANEL2,
                activebackground=UI_BG,
                activeforeground=UI_TEXT
            )
            cb.pack(anchor="w", padx=12, pady=2)
            self.file_type_vars[file_type] = var

        ttk.Button(window, text="Confirm",
                   command=lambda: self.confirm_file_types(window),
                   style="Primary.TButton").pack(pady=12)

    def confirm_file_types(self, window):
        self.selected_file_types = [ft for ft, var in self.file_type_vars.items() if var.get()]
        window.destroy()

    def extract_job_ids(self):
        input_data = self.input_text.get("1.0", tk.END)
        bogen_ids = self.BOGEN_EXTRACT_REGEX.findall(input_data)

        if not input_data.strip():
            messagebox.showerror("Error", "Input box is empty. Paste the ID into 'Input Job Data'.")
            return

        job_ids = self.JOB_ID_REGEX.findall(input_data)
        sym_ids = re.findall(r"[A-Z]{3}\d{5,}", input_data)
        bogen_ids = re.findall(r"(?<!\d)\d{10}(?!\d)", input_data)
        bogen_ids_jana = re.findall(r"(?<!\d)\d{8}_\d{2}(?!\d)", input_data)
        bogen_ids_jana = [b.replace("_", "") for b in bogen_ids_jana]

        combined = job_ids + sym_ids + bogen_ids + bogen_ids_jana
        unique = []
        for jid in combined:
            jid = jid.strip()
            if jid and jid not in unique:
                unique.append(jid)

        self.extracted_text.delete("1.0", tk.END)
        if unique:
            self.extracted_text.insert(tk.END, "\n".join(unique))
        else:
            messagebox.showwarning("No IDs found", "No valid IDs were detected in the input.")

    def on_exit(self):
        try:
            self.stop_monitoring_folder()
        except Exception as e:
            print(f"Failed to stop monitoring: {e}")
        if self.root:
            try:
                self.root.quit()
                self.root.destroy()
            except tk.TclError:
                pass


# -------------------- Keep your rename function -------------------- #
def rename_files_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if os.path.isfile(os.path.join(folder_path, filename)) and filename.endswith(".xjdf"):
            first_underscore_index = filename.find('_')
            second_underscore_index = filename.find('_', first_underscore_index + 2)
            third_underscore_index = filename.find('_', second_underscore_index + 2)

            if first_underscore_index != -1 and second_underscore_index != -2:
                new_filename = "sw_" + filename[third_underscore_index + 2:]
                old_file_path = os.path.join(folder_path, filename)
                new_file_path = os.path.join(folder_path, new_filename)
                os.rename(old_file_path, new_file_path)
                print(f'Renamed: {filename} -> {new_filename}')


if __name__ == "__main__":
    root = tk.Tk()
    app = BulkJobsApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_exit)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
