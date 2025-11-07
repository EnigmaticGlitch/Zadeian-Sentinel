# ╔════════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0 · RTS Settings GUI                                       ║
# ║ ⌬ File: /gui/rts_settings_window.py                                                    ║
# ║ ⌬ Description: Configurable Directory + Extension Selection for Real-Time Scanning     ║
# ╚════════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import json
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from rhea_ucm.utils.core.moniker_signatures import glyph_log

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

CONFIG_PATH = os.path.join(BASE_DIR, "config", "scan_paths.json")
CONFIG_BAK = CONFIG_PATH + ".bak"

def is_valid_config(cfg):
    # Strict schema check
    required = {"default_path", "include_paths", "exclude_paths", "include_extensions", "exclude_extensions"}
    return isinstance(cfg, dict) and required.issubset(cfg.keys())

def load_hardened_config():
    # Load config and quarantine + restore if attacked/corrupted
    default_config = {
        "default_path": "C:\\",
        "include_paths": [],
        "exclude_paths": [],
        "include_extensions": [],
        "exclude_extensions": []
    }
    if not os.path.exists(CONFIG_PATH):
        save_hardened_config(default_config)
        return default_config
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        if not is_valid_config(cfg):
            raise Exception("Config schema invalid.")
        return cfg
    except Exception as e:
        # Quarantine bad file, restore backup, return default
        bad_file = CONFIG_PATH + ".quarantine"
        try:
            shutil.move(CONFIG_PATH, bad_file)
            glyph_log("error", f"[SECURITY] scan_paths.json corrupted. Quarantined as {bad_file}.", glyph="☣")
            if os.path.exists(CONFIG_BAK):
                shutil.copy(CONFIG_BAK, CONFIG_PATH)
                glyph_log("restore", f"[SECURITY] scan_paths.json restored from backup.", glyph="💾")
        except Exception as e2:
            glyph_log("fatal", f"Quarantine/restore failed: {e2}", glyph="💥")
        return default_config

def save_hardened_config(cfg):
    # Save config atomically, enforce schema, keep backup
    if not is_valid_config(cfg):
        raise Exception("Attempt to save invalid scan config schema!")
    tmp_path = CONFIG_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    shutil.move(tmp_path, CONFIG_PATH)
    shutil.copy(CONFIG_PATH, CONFIG_BAK)

class RTSSettingsWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("RTS Scan Settings — ZADEIAN Sentinel")
        self.geometry("720x600")
        self.configure(bg="black")
        self.resizable(False, False)
        self.config_data = load_hardened_config()

        self.lift()
        self.focus_force()
        self.grab_set()
        self.transient(master)

        # ASCII watermark in green
        ascii_watermark = "⚕🄴🄽🄸🄶🄼🄰🅃🄸🄲🄶🄻🄸🅃🄲🄷 ♏"
        self.canvas = tk.Canvas(self, bg="black", width=720, height=80, highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_text(700, 75, text=ascii_watermark, fill="#2e5411",
                                font=("Courier New", 11, "bold"), anchor="se")

        # Frame for directory options
        self.dir_frame = tk.Frame(self, bg="black")
        self.dir_frame.pack(pady=10)

        self.add_button("Change Default Directory", self.set_default_directory).pack(in_=self.dir_frame, pady=6)
        self.add_button("Add Included Directory", self.add_include_path).pack(in_=self.dir_frame, pady=6)
        self.add_button("Exclude Directory", self.add_exclude_path).pack(in_=self.dir_frame, pady=6)

        self.add_button("Add File Type", self.add_include_ext).pack(in_=self.dir_frame, pady=6)
        self.add_button("Exclude File Type", self.add_exclude_ext).pack(in_=self.dir_frame, pady=6)
        self.add_button("Save Settings", self.save_config).pack(in_=self.dir_frame, pady=12)

    def add_button(self, label, command):
        return tk.Button(self, text=label, command=command, width=35, bg="#222", fg="white",
                         activebackground="#333", activeforeground="lime", font=("Segoe UI", 9, "bold"))

    def set_default_directory(self):
        path = filedialog.askdirectory()
        if path:
            self.config_data["default_path"] = path
            glyph_log("settings", f"Updated default scan directory to: {path}", glyph="🛠")

    def add_include_path(self):
        path = filedialog.askdirectory()
        if path and path not in self.config_data["include_paths"]:
            self.config_data["include_paths"].append(path)
            glyph_log("settings", f"Included scan path: {path}", glyph="➕")

    def add_exclude_path(self):
        path = filedialog.askdirectory()
        if path and path not in self.config_data["exclude_paths"]:
            self.config_data["exclude_paths"].append(path)
            glyph_log("settings", f"Excluded scan path: {path}", glyph="➖")

    def add_include_ext(self):
        ext = self.ask_for_extension("Add File Type to Scan (e.g., .exe)")
        if ext and ext not in self.config_data["include_extensions"]:
            self.config_data["include_extensions"].append(ext)
            glyph_log("settings", f"Included extension: {ext}", glyph="✚")

    def add_exclude_ext(self):
        ext = self.ask_for_extension("Exclude File Type (e.g., .log)")
        if ext and ext not in self.config_data["exclude_extensions"]:
            self.config_data["exclude_extensions"].append(ext)
            glyph_log("settings", f"Excluded extension: {ext}", glyph="✖")

    def ask_for_extension(self, title):
        return tk.simpledialog.askstring("Input", title, parent=self)

    def save_config(self):
        try:
            save_hardened_config(self.config_data)
            glyph_log("save", f"RTS scan configuration saved to {CONFIG_PATH}", glyph="💾")
            messagebox.showinfo("Success", "Configuration saved successfully.")
        except Exception as e:
            glyph_log("error", f"Failed to save configuration: {e}", glyph="☣")
            messagebox.showerror("Error", f"Failed to save configuration: {e}")

def get_settings_launcher():
    return lambda master=None: RTSSettingsWindow(master)