# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                            ║
# ║ ⌬ File: /gui/network_window.py                                          ║
# ║ ⌬ Description: Real-Time Network Monitor · Entropy Summary Pipeline     ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404            ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import numpy as np
from datetime import datetime

from PyQt6 import QtWidgets, QtCore, QtGui

from rhea_ucm.utils.network_scan import NetworkAnalyzer
from rhea_ucm.utils.graphing import GraphingTools
from rhea_ucm.utils.logging_setup import get_log_dir
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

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

class NetworkWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ZADEIAN Sentinel - Network Monitor [Ψ→Δ→Net→Reg]")
        self.setGeometry(180, 90, 1200, 850)
        self.setMinimumSize(880, 640)
        self.setStyleSheet("background-color: #030303; color: #FFFFFF;")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowFlags(
            QtCore.Qt.WindowType.Window |
            QtCore.Qt.WindowType.WindowCloseButtonHint |
            QtCore.Qt.WindowType.WindowMinimizeButtonHint |
            QtCore.Qt.WindowType.WindowMaximizeButtonHint
        )

        self.packet_data = []
        self.packet_analytics = []
        self.max_packets_display = 60
        self.scan_active = False
        self.timer = None

        self.log_dir = get_log_dir(base="logs/network", session_prefix="NetScan")
        self.graph_tools = GraphingTools(log_dir=self.log_dir)
        self.analyzer = NetworkAnalyzer(self._enqueue_packet, self.log_dir)

        # Layouts
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        # Watermark ASCII at bottom right
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 9))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        # Header
        header = QtWidgets.QLabel("Network Activity Monitor [Packet Summaries]")
        header.setFont(QtGui.QFont("Helvetica", 18, QtGui.QFont.Weight.Bold))
        header.setStyleSheet("color: #00BFFF; background: transparent;")
        layout.addWidget(header, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Packet List
        self.packet_listbox = QtWidgets.QListWidget(self)
        self.packet_listbox.setFont(QtGui.QFont("Consolas", 9))
        self.packet_listbox.setStyleSheet("background: #1A1A1A; color: lime; border: 2px solid #222;")
        self.packet_listbox.setFixedHeight(420)
        layout.addWidget(self.packet_listbox)

        # Button bar
        btn_bar = QtWidgets.QHBoxLayout()
        button_cfg = "background: #242424; font-weight: bold; font-size: 12pt; padding: 6px 24px; border-radius: 8px;"
        self.start_button = QtWidgets.QPushButton("⚡ Start Scan")
        self.start_button.setStyleSheet(button_cfg + "color: #00BFFF;")
        self.start_button.clicked.connect(self._start_scan)
        btn_bar.addWidget(self.start_button)

        self.stop_button = QtWidgets.QPushButton("🛑 Stop Scan")
        self.stop_button.setStyleSheet(button_cfg + "color: #FF5F5F;")
        self.stop_button.clicked.connect(self._stop_scan)
        btn_bar.addWidget(self.stop_button)

        self.plot_button = QtWidgets.QPushButton("📈 Plot Network Analytics")
        self.plot_button.setStyleSheet(button_cfg + "color: #00FF88;")
        self.plot_button.clicked.connect(self._schedule_plot)
        btn_bar.addWidget(self.plot_button)

        self.quit_button = QtWidgets.QPushButton("🔒 Quit")
        self.quit_button.setStyleSheet(button_cfg + "color: #FFCC00;")
        self.quit_button.clicked.connect(self._on_close)
        btn_bar.addWidget(self.quit_button)

        btn_bar.addStretch(1)
        layout.addLayout(btn_bar)

        # Watermark always bottom right
        layout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        glyph_log("adaptive", "NetworkWindow initialized [PyQt6]", glyph="♻")
        print(get_footer())

    def _start_scan(self):
        if self.scan_active:
            QtWidgets.QMessageBox.information(self, "Scan Already Running", "Please stop the current scan before starting a new one.")
            return
        try:
            self.packet_data.clear()
            self.packet_analytics.clear()
            self.scan_active = True
            self.analyzer.start_scan()
            self._start_timer()
            glyph_log("signal", "Network scan started (live feed enabled).", glyph="Ψ")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Scan Error", str(e))
            glyph_log("fatal", f"Start scan failure: {e}", glyph="💥")

    def _stop_scan(self):
        if not self.scan_active:
            return
        try:
            self.scan_active = False
            self.analyzer.stop_scan()
            if self.timer:
                self.timer.stop()
            glyph_log("trust_loss", "Network scan halted by user.", glyph="⸸")
        except Exception as e:
            glyph_log("anomaly", f"Stop scan failure: {e}", glyph="☣")

    def _on_close(self):
        self._stop_scan()
        self.close()
        glyph_log("signal", "Network window closed cleanly.", glyph="✖")

    def _enqueue_packet(self, packet_summary):
        try:
            display_text = (
                f"[Src: {packet_summary.get('src', '?')}] → [Dst: {packet_summary.get('dst', '?')}] "
                f"| VPN: {'Yes' if packet_summary.get('vpn') else 'No'} "
                f"| Match: {'⚠' if packet_summary.get('match') else '✔'} "
                f"| Δ={packet_summary.get('entropy', '-'):.4f} "
                f"| dΔ/dt={packet_summary.get('entropy_slope', '-')} "
                f"| d²Δ/dt²={packet_summary.get('entropy_acceleration', '-')} "
                f"| Thresh={packet_summary.get('adaptive_thresh', '-')} "
                f"| Alert={'⚡' if packet_summary.get('entropy_alert') else ''} "
                f"| {packet_summary.get('proto', 'N/A')}"
            )
            self.packet_data.append(display_text)
            self.packet_analytics.append(packet_summary)
            if len(self.packet_data) > self.max_packets_display:
                self.packet_data.pop(0)
                self.packet_analytics.pop(0)
        except Exception as e:
            glyph_log("anomaly", f"Failed to enqueue packet: {e}", glyph="☣")

    def _start_timer(self):
        # Use QTimer for polling instead of after/threads
        if self.timer:
            self.timer.stop()
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self._poll_packets)
        self.timer.start(500)

    def _poll_packets(self):
        try:
            self.analyzer.process_pending_packets()
            self._update_display()
        except Exception as e:
            glyph_log("anomaly", f"Polling error: {e}", glyph="☣")
        if not self.scan_active and self.timer:
            self.timer.stop()

    def _update_display(self):
        self.packet_listbox.clear()
        for summary in self.packet_data:
            self.packet_listbox.addItem(summary)

    def _schedule_plot(self):
        if not self.packet_analytics or len(self.packet_analytics) < 2:
            glyph_log("anomaly", "Plot aborted: insufficient Ψ packet analytics.", glyph="☣")
            return
        QtCore.QTimer.singleShot(100, self._run_plot)

    def _run_plot(self):
        try:
            analytics = self.packet_analytics
            y_idx = np.arange(len(analytics))
            entropy = [pkt.get("entropy", 0) for pkt in analytics]
            slope = [pkt.get("entropy_slope", 0) for pkt in analytics]
            accel = [pkt.get("entropy_acceleration", 0) for pkt in analytics]
            thresh = [pkt.get("adaptive_thresh", 0) for pkt in analytics]
            alert = [1 if pkt.get("entropy_alert") else 0 for pkt in analytics]

            import matplotlib.pyplot as plt
            plt.figure(figsize=(15, 10))
            plt.subplot(2, 2, 1)
            plt.plot(y_idx, entropy, color="cyan", label="Δ Entropy")
            plt.title("Δ Entropy (Packets)")
            plt.xlabel("Packet #")
            plt.grid(True)
            plt.legend()

            plt.subplot(2, 2, 2)
            plt.plot(y_idx, slope, color="magenta", label="dΔ/dt Slope")
            plt.plot(y_idx, accel, color="red", label="d²Δ/dt² Accel")
            plt.title("Δ Entropy Derivatives")
            plt.xlabel("Packet #")
            plt.grid(True)
            plt.legend()

            plt.subplot(2, 2, 3)
            plt.plot(y_idx, thresh, color="black", linestyle="--", label="Adaptive Thresh")
            plt.bar(y_idx, alert, color="orange", alpha=0.3, label="Anomaly Alert")
            plt.title("Adaptive Entropy Threshold & Alerts")
            plt.xlabel("Packet #")
            plt.grid(True)
            plt.legend()

            plt.subplot(2, 2, 4)
            plt.plot(y_idx, [pkt.get("length", 0) for pkt in analytics], color="purple", label="Packet Size (bytes)")
            plt.title("Packet Lengths")
            plt.xlabel("Packet #")
            plt.grid(True)
            plt.legend()

            plt.suptitle("Network Packet Analytics [Δ Entropy, Anomalies, Trust]", fontsize=16)
            plt.tight_layout(rect=[0, 0, 1, 0.97])

            os.makedirs("logs/graphs", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/graphs/Network_Overlay_{timestamp}.png"
            plt.savefig(filename, dpi=300, bbox_inches="tight")
            plt.close()
            glyph_log("bayesian", f"Network analytics plot saved: {filename}", glyph="⧊")
        except Exception as e:
            with open("crash_report.txt", "w") as f:
                f.write(f"Network plot crash: {str(e)}\n")
            glyph_log("fatal", f"Plot failed: {str(e)}", glyph="💥")

# Standalone launch for dev/testing
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = NetworkWindow()
    win.show()
    sys.exit(app.exec())