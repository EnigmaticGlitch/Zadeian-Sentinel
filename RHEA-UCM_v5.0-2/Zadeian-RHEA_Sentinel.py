# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel Sovereign Console — Launcher                    ║
# ║ ⌬ File: Zadeian-RHEA_Sentinel.py                                        ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404           ║
# ║ ⌬ Description: Entry Point for PMR-Based Adaptive Security Framework    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import sys
import os
import platform
import datetime
from PyQt6 import QtWidgets

from gui.main_window import MainWindow
from rhea_ucm.sentinel_manager import SentinelManager
from rhea_ucm.utils.logging_setup import initialize_global_logging
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer

# --- The Theory of Relativity of Run-time ---
from rhea_ucm.utils.core import system_relativity
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Unified path override for both source and compiled
os.chdir(BASE_DIR)

# Initialize System Relativity
SYSTEM_CONSTANTS = get_latest_system_constants()

def check_python_version():
    if sys.version_info < (3, 8):
        sys.exit("⛔ Python 3.8+ is required to run ZADEIAN-RHEA Sentinel.")

def check_working_dir():
    try:
        import rhea_ucm
    except ImportError:
        sys.exit("⛔ Error: Could not locate 'rhea_ucm' module. Ensure it's bundled correctly in the executable.")

if __name__ == "__main__":
    check_python_version()
    check_working_dir()

    glyph_log("phase_lock", f"🛡️ Launching ZADEIAN-RHEA Sentinel v2.3.1 on {platform.system()}", glyph="♇")
    initialize_global_logging()

    # Right after logger or before GUI startup
    system_relativity.log_system_constants()


    sentinel_manager = SentinelManager()
    sentinel_manager.start_system()

    qapp = QtWidgets.QApplication(sys.argv)
    win = MainWindow(sentinel_manager)
    win.show()
    sys.exit(qapp.exec())  # Clean exit with return code