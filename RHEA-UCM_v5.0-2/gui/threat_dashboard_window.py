# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                            ║
# ║ ⌬ File: /gui/threat_dashboard_window.py                                 ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404            ║
# ║ ⌬ Description: Threat Dashboard GUI (PyQt6 Edition, Live Edition)       ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import json
from collections import deque
from PyQt6 import QtWidgets, QtCore, QtGui
import numpy as np
import pyqtgraph as pg

from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.signature_checker import SignatureChecker
from rhea_ucm.utils.file_scanner import FileScanner

def get_project_root():
    here = os.path.abspath(os.path.dirname(__file__))
    prev, cur = None, here
    while cur != prev:
        if os.path.isdir(os.path.join(cur, "logs")) and os.path.isdir(os.path.join(cur, "rhea_ucm")):
            return cur
        prev, cur = cur, os.path.dirname(cur)
    return here

BASE_DIR = getattr(sys, 'frozen', False) and sys._MEIPASS or get_project_root()
THREAT_LOG_PATH = os.path.join(BASE_DIR, "logs", "threat_events.jsonl")
TRUSTED_DB_PATH = os.path.join(BASE_DIR, "scan", "signatures", "trusted_db.jsonl")
BLACKLIST_DB_PATH = os.path.join(BASE_DIR, "scan", "signatures", "suspect_db.jsonl")

ASCII_STAMP = """
 _____䷞_____     _____®_____
∕  ZADIE-RHEA ╲ ∕  ENIGMATIC  ╲
_____♏___∕                X               ╲___🧙‍♂️____
∕        THREAT DASHBOARD                  ╲
∕   U.S. PAT. PEND. 63/796,404             ╲___♇___
"""

DEFAULT_PAGE_SIZE = 500  # Number of entries to show per page

class ThreatDashboardWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sig_checker = SignatureChecker()
        self.setWindowTitle("☣ ZADEIAN Sentinel — Threat Dashboard")
        self.setGeometry(240, 140, 1200, 820)
        self.setMinimumSize(900, 620)
        self.setStyleSheet("background-color: #1a1a1a; color: #ffffff;")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowFlags(
            QtCore.Qt.WindowType.Window |
            QtCore.Qt.WindowType.WindowCloseButtonHint |
            QtCore.Qt.WindowType.WindowMinimizeButtonHint |
            QtCore.Qt.WindowType.WindowMaximizeButtonHint
        )

        self.page_size = DEFAULT_PAGE_SIZE
        self.current_offset = 0   # Offset from end (0 = most recent page)
        self.loaded_set_type = "all"  # 'all', 'trusted', 'blacklist'

        # Layouts
        vlayout = QtWidgets.QVBoxLayout(self)
        vlayout.setContentsMargins(16, 16, 16, 16)

        # Watermark ASCII
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 10))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)
        self.watermark.setMaximumHeight(100)

        # Header
        header = QtWidgets.QLabel("☣ Threat Dashboard — Live Threat Intelligence")
        header.setFont(QtGui.QFont("Helvetica", 19, QtGui.QFont.Weight.Bold))
        header.setStyleSheet("color: #FF3333; background: transparent;")
        vlayout.addWidget(header, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Dropdown Filter
        self.filter_dropdown = QtWidgets.QComboBox(self)
        self.filter_dropdown.addItems(["All", "Suspicious/Anomalous", "Whitelist", "Blacklist"])
        self.filter_dropdown.currentIndexChanged.connect(self.apply_filter)
        vlayout.addWidget(self.filter_dropdown, alignment=QtCore.Qt.AlignmentFlag.AlignLeft)

        # Table for threat summary
        self.table = QtWidgets.QTableWidget(self)
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Timestamp", "Type", "Severity", "Source", "SHA256", "Description", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet(
            "background: #181818; color: #FFD700; font: 12pt 'Consolas';"
            "gridline-color: #2e5411;"
        )
        vlayout.addWidget(self.table, stretch=3)

        # PyQtGraph chart for visual threat signal
        self.threat_plot = pg.PlotWidget(background='k')
        self.threat_plot.setTitle("Real-Time Threat Score (Δ, Φ, Trust)", color='w', size='15pt')
        self.threat_plot.showGrid(x=True, y=True)
        self.threat_plot.getAxis('bottom').setPen('w')
        self.threat_plot.getAxis('left').setPen('w')
        vlayout.addWidget(self.threat_plot, stretch=2)

        # Button Bar
        btn_bar = QtWidgets.QHBoxLayout()
        self.refresh_btn = QtWidgets.QPushButton("🔄 Refresh")
        self.refresh_btn.setStyleSheet("background: #222; color: #00FF88; font-weight: bold; font-size: 13pt; padding: 8px 20px;")
        self.refresh_btn.clicked.connect(self.reload_and_display)
        btn_bar.addWidget(self.refresh_btn)

        self.prev_btn = QtWidgets.QPushButton("⬅ Older")
        self.prev_btn.setStyleSheet("background: #222; color: #FFD700; font-size: 12pt; padding: 6px 16px;")
        self.prev_btn.clicked.connect(self.load_prev_page)
        btn_bar.addWidget(self.prev_btn)

        self.next_btn = QtWidgets.QPushButton("Newer ➡")
        self.next_btn.setStyleSheet("background: #222; color: #FFD700; font-size: 12pt; padding: 6px 16px;")
        self.next_btn.clicked.connect(self.load_next_page)
        btn_bar.addWidget(self.next_btn)

        self.quit_btn = QtWidgets.QPushButton("✖ Close Dashboard")
        self.quit_btn.setStyleSheet("background: #222; color: #FF5555; font-weight: bold; font-size: 13pt; padding: 8px 20px;")
        self.quit_btn.clicked.connect(self.close)
        btn_bar.addWidget(self.quit_btn)
        btn_bar.addStretch(1)
        vlayout.addLayout(btn_bar)

        vlayout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        glyph_log("emergent", "ThreatDashboardWindow initialized [PyQt6]", glyph="♇")
        print(get_footer())

        # === Initialize ===
        self.all_threats = []
        self.reload_and_display()
        self.update_plot()

        self.plot_timer = QtCore.QTimer(self)
        self.plot_timer.timeout.connect(self.update_plot)
        self.plot_timer.start(1800)

    def reload_and_display(self):
        idx = self.filter_dropdown.currentIndex()
        self.all_threats = self.load_aggregated_threat_events(
            offset=self.current_offset, limit=self.page_size, filter_idx=idx
        )
        self.apply_filter(idx)

    def load_aggregated_threat_events(self, offset=0, limit=DEFAULT_PAGE_SIZE, filter_idx=0):
        """Load paged threats for main, OR full trust/blacklist sets for respective filters."""
        # All/Suspicious: paged, Whitelist/Blacklist: load from dedicated files
        if filter_idx == 2:  # Whitelist
            return self.load_jsonl_db(TRUSTED_DB_PATH, tag="trusted")
        elif filter_idx == 3:  # Blacklist
            return self.load_jsonl_db(BLACKLIST_DB_PATH, tag="blacklist")
        else:  # All / Suspicious/Anomalous
            events = []
            if os.path.isfile(THREAT_LOG_PATH):
                lines = deque(maxlen=limit + offset)
                with open(THREAT_LOG_PATH, "r", encoding="utf-8") as f:
                    for line in f:
                        lines.append(line)
                lines_to_read = list(lines)[:-offset] if offset > 0 else list(lines)
                lines_to_read = lines_to_read[-limit:] if len(lines_to_read) > limit else lines_to_read
                for line in lines_to_read:
                    try:
                        event = json.loads(line)
                        events.append(event)
                    except Exception as e:
                        glyph_log("anomaly", f"Skipped bad threat log line: {e}", glyph="☣")
            return events

    def load_jsonl_db(self, path, tag="trusted"):
        """Load JSONL db for whitelist/blacklist (whole file, but typically small)."""
        result = []
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                        # Synthesize row as much as possible for UI
                        entry = {
                            "timestamp": obj.get("timestamp", ""),
                            "event_type": tag,
                            "severity": tag,
                            "src": obj.get("src", ""),
                            "sha256": obj.get("sha256", obj.get("digest", "")),
                            "description": obj.get("description", ""),
                        }
                        result.append(entry)
                    except Exception as je:
                        glyph_log("anomaly", f"Bad {tag} db line: {je}", glyph="☣")
        return result

    def save_jsonl_db_entry(self, path, sha, tag="trusted", src="", description=""):
        """Append a single SHA as JSON object to the db."""
        entry = {
            "timestamp": QtCore.QDateTime.currentDateTime().toString(QtCore.Qt.DateFormat.ISODate),
            "event_type": tag,
            "severity": tag,
            "src": src,
            "sha256": sha,
            "description": description
        }
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
            glyph_log("trust_gain" if tag == "trusted" else "trust_loss",
                      f"SHA {sha[:12]}... saved to {tag} db", glyph="✔" if tag == "trusted" else "☣")
        except Exception as e:
            glyph_log("anomaly", f"Failed to write to {tag} db: {e}", glyph="☣")

    def load_prev_page(self):
        if self.filter_dropdown.currentIndex() in (0, 1):  # Only for main log
            self.current_offset += self.page_size
            self.reload_and_display()

    def load_next_page(self):
        if self.filter_dropdown.currentIndex() in (0, 1):
            if self.current_offset >= self.page_size:
                self.current_offset -= self.page_size
            else:
                self.current_offset = 0
            self.reload_and_display()

    def apply_filter(self, idx):
        self.display_threats(self.all_threats)

    def display_threats(self, events):
        self.table.setRowCount(len(events))
        for row, event in enumerate(events):
            ts = event.get("timestamp", "")
            typ = event.get("event_type", "")
            sev = event.get("severity", "")
            src = event.get("src", "") or event.get("path", "")
            sha = (event.get("sha256", "") or "")[:16]
            desc = event.get("description", "")
            for col, val in enumerate([ts, typ, sev, src, sha, desc]):
                item = QtWidgets.QTableWidgetItem(str(val))
                if col == 2:
                    if sev.lower() == "critical":
                        item.setForeground(QtGui.QBrush(QtGui.QColor("#FF3333")))
                    elif sev.lower() == "high":
                        item.setForeground(QtGui.QBrush(QtGui.QColor("#FF9900")))
                    elif sev.lower() == "info" or sev.lower() == "trusted":
                        item.setForeground(QtGui.QBrush(QtGui.QColor("#00FF88")))
                    elif sev.lower() == "blacklist":
                        item.setForeground(QtGui.QBrush(QtGui.QColor("#FF5555")))
                self.table.setItem(row, col, item)
            # Actions
            btn_widget = QtWidgets.QWidget()
            btn_layout = QtWidgets.QHBoxLayout(btn_widget)
            btn_trust = QtWidgets.QPushButton("Trust")
            btn_black = QtWidgets.QPushButton("Blacklist")
            btn_invest = QtWidgets.QPushButton("Investigate")
            btn_trust.clicked.connect(lambda _, r=row: self.promote_to_trusted(r, events))
            btn_black.clicked.connect(lambda _, r=row: self.promote_to_blacklist(r, events))
            btn_invest.clicked.connect(lambda _, r=row: self.investigate(r, events))
            for btn in (btn_trust, btn_black, btn_invest):
                btn.setMaximumWidth(80)
                btn.setStyleSheet("font-size: 11pt; padding: 2px 6px; background: #242424; color: #FFD700;")
            btn_layout.addWidget(btn_trust)
            btn_layout.addWidget(btn_black)
            btn_layout.addWidget(btn_invest)
            btn_layout.setContentsMargins(0,0,0,0)
            self.table.setCellWidget(row, 6, btn_widget)

    def promote_to_trusted(self, row, events):
        sha = events[row].get("sha256", "")
        src = events[row].get("src", "")
        desc = events[row].get("description", "")
        if sha:
            self.save_jsonl_db_entry(TRUSTED_DB_PATH, sha, tag="trusted", src=src, description=desc)
            QtWidgets.QMessageBox.information(self, "Trust", f"SHA {sha[:16]} added to Whitelist.")
            self.reload_and_display()

    def promote_to_blacklist(self, row, events):
        sha = events[row].get("sha256", "")
        src = events[row].get("src", "")
        desc = events[row].get("description", "")
        if sha:
            self.save_jsonl_db_entry(BLACKLIST_DB_PATH, sha, tag="blacklist", src=src, description=desc)
            QtWidgets.QMessageBox.information(self, "Blacklist", f"SHA {sha[:16]} added to Blacklist.")
            self.reload_and_display()

    def investigate(self, row, events):
        event = events[row]
        msg = ""
        for k, v in event.items():
            msg += f"{k}: {v}\n"
        QtWidgets.QMessageBox.information(self, "Threat Investigation", msg)

    def update_plot(self):
        t = np.linspace(0, 100, 50)
        entropy = np.sin(0.05 * t) + 1 + 0.2 * np.random.randn(len(t))
        phi = np.cos(0.05 * t) + 1
        trust = 0.8 + 0.1 * np.random.randn(len(t))
        self.threat_plot.clear()
        self.threat_plot.plot(t, entropy, pen=pg.mkPen('r', width=2), name="Δ Entropy")
        self.threat_plot.plot(t, phi, pen=pg.mkPen('y', width=2, style=QtCore.Qt.PenStyle.DashLine), name="Φ Mod")
        self.threat_plot.plot(t, trust, pen=pg.mkPen('g', width=2, style=QtCore.Qt.PenStyle.DotLine), name="Trust Score")

    def closeEvent(self, event):
        glyph_log("trust_loss", "☣ ThreatDashboard closed", glyph="⸸")
        super().closeEvent(event)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = ThreatDashboardWindow()
    win.show()
    sys.exit(app.exec())
