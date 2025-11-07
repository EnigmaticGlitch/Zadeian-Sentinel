# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                            ║
# ║ ⌬ File: /gui/scan_window.py                                             ║
# ║ ⌬ Tier: Sovereign · Glyphset: ΨΔ⚖⧊⸸🧠♻                               ║
# ║ ⌬ Description: Visual File Scanner GUI · Anomaly Trust Overlay Engine   ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import threading
import queue
import numpy as np
from datetime import datetime
import logging

from PyQt6 import QtWidgets, QtCore, QtGui
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from rhea_ucm.utils.file_scanner import FileScanner
from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.file_guard import start_file_guard  # NEW: For FileGuard

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

TRUSTED_HASHES_PATH = os.path.join(BASE_DIR, "scan", "signatures", "trusted_hashes.jsonl")
LOG_PATH = os.path.join(BASE_DIR, "logs", "trusted_hashes.log")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

def _setup_file_guard_for_scan_window(files_to_protect):
    files_to_protect = [f for f in files_to_protect if os.path.isfile(f)]
    if files_to_protect:
        glyph_log("guard", f"FileGuard watching {files_to_protect}", glyph="🧠")
        def fg_alert(event, file):
            glyph_log("guard_alert", f"FileGuard [{event}] -> {file}", glyph="⚖")
        return start_file_guard(files_to_protect, fg_alert)
    else:
        glyph_log("guard", "No files found for FileGuard protection (ScanWindow)", glyph="⚖")
        return None

# Start FileGuard on scan window load
file_guard_observer = _setup_file_guard_for_scan_window([TRUSTED_HASHES_PATH, LOG_PATH])

# Logger setup (same as used elsewhere)
logger = logging.getLogger("TrustedHashLogger")
logger.setLevel(logging.INFO)
if not logger.handlers:
    from logging.handlers import RotatingFileHandler
    handler = RotatingFileHandler(LOG_PATH, maxBytes=7000000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)

ASCII_STAMP = """
 _____䷞_____     _____®_____
∕  ZADIE-RHEA ╲ ∕  ENIGMATIC  ╲
_____♏___∕                X               ╲___🧙‍♂️____
∕             PMR RECURSION                 ╲
∕   U.S. PAT. PEND. 63/796,404               ╲___♇___
│                      │                      │
ΔT -1.2ns           REAL-TIME             ΔT +1.2ns
▼ PSYCH/CIS/ENG      ▼ TECKNOWS             ▼ FATHER
"""

class ScanWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔍 ZADEIAN Sentinel · Scan Chamber [Ψ→Δ→⚖]")
        self.setGeometry(120, 90, 1300, 900)
        self.setMinimumSize(900, 700)
        self.setStyleSheet("background-color: #030303; color: #ffffff;")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowFlags(
            QtCore.Qt.WindowType.Window |
            QtCore.Qt.WindowType.WindowCloseButtonHint |
            QtCore.Qt.WindowType.WindowMinimizeButtonHint |
            QtCore.Qt.WindowType.WindowMaximizeButtonHint
        )

        # Watermark ASCII (bottom right)
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 10))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)
        self.watermark.setMaximumHeight(90)

        self.rhea = RHEAInterpreter()
        self.file_scanner = FileScanner()
        self.queue = queue.Queue()
        self.scan_thread = None
        self.scanning = threading.Event()
        self.file_results = []

        # Layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        header = QtWidgets.QLabel("📂 File Scanner (Entropy-Regulation Overlay)")
        header.setFont(QtGui.QFont("Helvetica", 18, QtGui.QFont.Weight.Bold))
        header.setStyleSheet("color: #66FFCC; background: transparent;")
        layout.addWidget(header, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        select_btn = QtWidgets.QPushButton("🧭 Select Folder")
        select_btn.setStyleSheet("background: #242424; color: #00FFCC; font-weight: bold; font-size: 13pt; padding: 8px 18px;")
        select_btn.clicked.connect(self.choose_folder)
        layout.addWidget(select_btn, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Log textbox
        self.textbox = QtWidgets.QTextEdit(self)
        self.textbox.setReadOnly(True)
        self.textbox.setStyleSheet("background: #1A1A1A; color: #fff; font-family: Consolas; font-size: 11pt;")
        self.textbox.setMinimumHeight(220)
        layout.addWidget(self.textbox)

        # Matplotlib figure
        self.fig = Figure(figsize=(12, 8), dpi=100, facecolor="#101010")
        self.axs = [self.fig.add_subplot(221), self.fig.add_subplot(222),
                    self.fig.add_subplot(223), self.fig.add_subplot(224)]
        self.fig.subplots_adjust(hspace=0.38, wspace=0.23)
        self.canvas = FigureCanvas(self.fig)
        layout.addWidget(self.canvas, stretch=2)

        # Button bar
        btn_bar = QtWidgets.QHBoxLayout()
        quit_btn = QtWidgets.QPushButton("🔒 Quit")
        quit_btn.setStyleSheet("background: #222; color: #FFCC00; font-weight: bold; font-size: 13pt; padding: 8px 18px;")
        quit_btn.clicked.connect(self.safe_quit)
        btn_bar.addStretch(1)
        btn_bar.addWidget(quit_btn)
        layout.addLayout(btn_bar)

        layout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        # Poll queue
        self.poll_timer = QtCore.QTimer(self)
        self.poll_timer.timeout.connect(self.poll_queue)
        self.poll_timer.start(150)

        glyph_log("adaptive", "ScanWindow [Ψ→Δ→Reg→🧠] initialized [PyQt6]", glyph="♻")
        logger.info("ScanWindow initialized [PyQt6]")  # NEW: Log init event
        print(get_footer())

    def choose_folder(self):
        if self.scanning.is_set():
            QtWidgets.QMessageBox.information(self, "Scan In Progress", "🌀 Please wait for current scan to finish.")
            return
        folder_path = QtWidgets.QFileDialog.getExistingDirectory(self, "Select folder to scan")
        if not folder_path:
            QtWidgets.QMessageBox.warning(self, "⚠ No Folder", "You must select a valid folder to begin scan.")
            glyph_log("trust_loss", "Scan aborted — no folder chosen.", glyph="⸸")
            logger.warning("Scan aborted — no folder chosen.")  # NEW
            return
        glyph_log("signal", f"Target directory selected: {folder_path}", glyph="Ψ")
        logger.info(f"Target directory selected: {folder_path}")  # NEW
        self.start_scan_thread(folder_path)

    def start_scan_thread(self, folder_path):
        self.file_results.clear()
        self.textbox.clear()
        self.scanning.set()
        self.scan_thread = threading.Thread(target=self.scan_folder, args=(folder_path,), daemon=True)
        self.scan_thread.start()

    def scan_folder(self, folder_path):
        report = self.file_scanner.scan_directory(folder_path)
        for file_entry in report:
            if not self.scanning.is_set():
                break
            filename = os.path.basename(file_entry['path'])
            status = "Trusted" if file_entry["known"] else "Unknown"
            hash_short = file_entry["hashes"].get("sha256", "")[:10]
            entropy = file_entry["entropy"]
            slope = file_entry.get("entropy_slope")
            accel = file_entry.get("entropy_acceleration")
            thresh = file_entry.get("adaptive_thresh")
            alert = file_entry.get("entropy_alert", False)

            log_msg = (
                f"📄 {filename} | Δ={entropy:.4f} | dΔ/dt={slope if slope is not None else '-'} | "
                f"d²Δ/dt²={accel if accel is not None else '-'} | "
                f"Thresh={thresh if thresh is not None else '-'} | "
                f"{status} ({hash_short}...)"
                f"{'  [⚡ ALERT!]' if alert else ''}"
            )
            self.queue.put(("log", log_msg))
            glyph_log("entropy", log_msg, glyph="Δ" if not file_entry["known"] else "⚖")
            logger.info(log_msg)  # NEW: Log every scan result
            self.file_results.append(file_entry)
        self.queue.put(("done", None))

    def poll_queue(self):
        try:
            while True:
                kind, data = self.queue.get_nowait()
                if kind == "log":
                    self.textbox.append(data)
                    self.textbox.moveCursor(QtGui.QTextCursor.MoveOperation.End)
                elif kind == "done":
                    self.plot_results()
                    self.scanning.clear()
        except queue.Empty:
            pass

    def plot_results(self):
        for ax in self.axs:
            ax.clear()
        if not self.file_results:
            self.axs[0].set_title("⚠ No Files Processed")
            self.fig.tight_layout()
            self.canvas.draw()
            return

        files = [os.path.basename(r['path']) for r in self.file_results]
        entropy = [r['entropy'] for r in self.file_results]
        slope = [r.get('entropy_slope') for r in self.file_results]
        accel = [r.get('entropy_acceleration') for r in self.file_results]
        thresh = [r.get('adaptive_thresh') for r in self.file_results]
        alerts = [r.get('entropy_alert', False) for r in self.file_results]

        y_idx = np.arange(len(files))

        # Entropy per file
        self.axs[0].barh(y_idx, entropy, color="cyan", label="Δ Entropy")
        self.axs[0].set_yticks(y_idx)
        self.axs[0].set_yticklabels(files, fontsize=8)
        self.axs[0].set_title("Δ Entropy (per file)")
        self.axs[0].set_xlabel("Bits")
        self.axs[0].grid(True)

        # Slope/Accel per file
        self.axs[1].plot(y_idx, slope, color="magenta", marker="o", label="dΔ/dt (Slope)")
        self.axs[1].plot(y_idx, accel, color="red", marker="x", label="d²Δ/dt² (Accel)")
        self.axs[1].set_title("Δ Entropy Derivatives")
        self.axs[1].set_xlabel("File #")
        self.axs[1].grid(True)
        self.axs[1].legend()

        # Adaptive threshold and alerts
        self.axs[2].plot(y_idx, thresh, color="black", linestyle="--", label="Adaptive Thresh")
        self.axs[2].bar(y_idx, alerts, color="orange", alpha=0.3, label="Anomaly Alert")
        self.axs[2].set_title("Adaptive Entropy Threshold & Alerts")
        self.axs[2].set_xlabel("File #")
        self.axs[2].grid(True)
        self.axs[2].legend()

        # Anomaly Score: entropy deviation vs. trusted/unknown
        anomaly_score = [
            abs(e - t) if t is not None else 0.0
            for e, t in zip(entropy, thresh)
        ]
        self.axs[3].barh(y_idx, anomaly_score, color="purple")
        self.axs[3].set_yticks(y_idx)
        self.axs[3].set_yticklabels([])
        self.axs[3].set_title("Anomaly Score |Δ - Thresh|")
        self.axs[3].set_xlabel("Bits")
        self.axs[3].grid(True)

        self.fig.tight_layout(rect=[0, 0, 1, 0.97])
        self.fig.suptitle("File Scan · Entropy & Trust Analytics [Ψ→Δ→⚖]", fontsize=16)
        self.canvas.draw()
        glyph_log("bayesian", "📈 Scan results plotted", glyph="⧊")

        try:
            os.makedirs("logs/graphs", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/graphs/Scan_Overlay_{timestamp}.png"
            self.fig.savefig(filename, dpi=300, bbox_inches="tight")
            glyph_log("recursive", f"📁 Plot saved to {filename}", glyph="🧠")
            logger.info(f"Plot saved to {filename}")  # NEW
        except Exception as e:
            glyph_log("anomaly", f"Failed to save scan graph: {e}", glyph="☣")
            logger.error(f"Failed to save scan graph: {e}")  # NEW

    def safe_quit(self):
        self.scanning.clear()
        if self.scan_thread and self.scan_thread.is_alive():
            self.scan_thread.join(timeout=1.5)
        self.close()
        glyph_log("trust_loss", "🛑 ScanWindow closed", glyph="⸸")
        logger.info("ScanWindow closed")  # NEW


# Standalone launch for dev/testing
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = ScanWindow()
    win.show()
    sys.exit(app.exec())