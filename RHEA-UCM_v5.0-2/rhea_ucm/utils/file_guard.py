# ╔══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.                                                              ║
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                                                                            ║
# ║ ⌬ File: /rhea_ucm/utils/file_guard.py (Integrated into: Scanners )                                                      ║
# ║ ⌬ Tier: Sovereign · Glyphset: 🧠♾⚖⸸ · Patent: US 63/796,404 · Copyright-Pending + Protected Framework Logic           ║
# ║ ⌬ Description: Protects Files from - File Mods/Deletions/Moves                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

import os, threading, hashlib, time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

def hash_file(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:
        return None

def is_symlink(path):
    return os.path.islink(path)

class FileGuardHandler(FileSystemEventHandler):
    def __init__(self, files_to_watch, on_alert):
        super().__init__()
        self.files_to_watch = set(os.path.abspath(f) for f in files_to_watch)
        self.on_alert = on_alert

    def _guard_call(self, event_type, file_path):
        try:
            if is_symlink(file_path):
                self.on_alert("SYMLINK_ALERT", file_path)
            else:
                self.on_alert(event_type, file_path)
        except Exception as e:
            print(f"[FileGuard] Alert callback error: {e}")

    def on_modified(self, event):
        if os.path.abspath(event.src_path) in self.files_to_watch:
            self._guard_call("MODIFIED", event.src_path)

    def on_deleted(self, event):
        if os.path.abspath(event.src_path) in self.files_to_watch:
            self._guard_call("DELETED", event.src_path)

    def on_moved(self, event):
        paths = {os.path.abspath(event.src_path), os.path.abspath(event.dest_path)}
        if paths & self.files_to_watch:
            self._guard_call("MOVED", event.src_path)

def start_file_guard(files, alert_fn, poll_interval=10):
    observer = Observer()
    watched_dirs = set(os.path.dirname(os.path.abspath(f)) for f in files)
    handler = FileGuardHandler(files, alert_fn)
    for d in watched_dirs:
        observer.schedule(handler, d, recursive=False)
    thread = threading.Thread(target=observer.start, daemon=True)
    thread.start()

    # Initial file hashes
    hashes = {f: hash_file(f) for f in files}
    def poll_loop():
        while True:
            for f in files:
                if is_symlink(f):
                    alert_fn("SYMLINK_ALERT", f)
                else:
                    new_hash = hash_file(f)
                    if new_hash != hashes.get(f):
                        alert_fn("INTEGRITY", f)
                        hashes[f] = new_hash
            time.sleep(poll_interval)
    threading.Thread(target=poll_loop, daemon=True).start()
    return observer