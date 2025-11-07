# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.            ║
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                           ║
# ║ ⌬ File: /gui/benchmark_window.py                                       ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404           ║
# ║ ⌬ Description: Real-Time RHEA Benchmark Monitor w/ Glyphic Telemetry   ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import threading
import time
import numpy as np
from collections import deque
from datetime import datetime

from PyQt6 import QtWidgets, QtCore, QtGui
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from benchmark.benchmark_runner import BenchmarkRunner
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.logging_setup import get_log_dir
from gui.trust_diagnostic_window import TrustDiagnosticWindow

from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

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

class BenchmarkWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📈 ZADEIAN Sentinel Live Benchmark Monitor v5.0")
        self.setGeometry(110, 80, 1580, 970)
        self.setMinimumSize(1100, 720)
        self.setStyleSheet("background-color: #030303; color: #FFFFFF;")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)

        self.runner = BenchmarkRunner()
        self.graph_dir = os.path.join(get_log_dir(base="logs/graphs"), "benchmark")
        os.makedirs(self.graph_dir, exist_ok=True)

        self.pulse_data = deque(maxlen=200)
        self.entropy_data = deque(maxlen=200)
        self.regulation_data = deque(maxlen=200)
        self.health_score_history = deque(maxlen=200)
        self.entropy_spikes = []
        self.sampling = False
        self.benchmark_running = False
        self.scan_thread = None
        self.pulse = 0

        # Layout
        vlayout = QtWidgets.QVBoxLayout(self)
        vlayout.setContentsMargins(18, 18, 18, 18)

        # Watermark ASCII (bottom right)
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 10))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)
        self.watermark.setMaximumHeight(110)

        # Title
        title = QtWidgets.QLabel("📈 RHEA Benchmark Live Monitoring")
        title.setFont(QtGui.QFont("Arial", 22, QtGui.QFont.Weight.Bold))
        title.setStyleSheet("color: #66FFCC;")
        vlayout.addWidget(title, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Optionally display system relativity constants
        sys_const = get_latest_system_constants()
        sys_info = f'System Physics: c={sys_const.get("speed_of_light", "N/A"):.1f}, G={sys_const.get("gravitational_constant", "N/A"):.2e}, EH={sys_const.get("event_horizon", "N/A")}'
        sys_const_label = QtWidgets.QLabel(sys_info)
        sys_const_label.setFont(QtGui.QFont("Segoe UI", 11, QtGui.QFont.Weight.Normal))
        sys_const_label.setStyleSheet("color: #aaf6ff;")
        vlayout.addWidget(sys_const_label, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Health Score Frame
        health_frame = QtWidgets.QFrame()
        health_frame.setStyleSheet("background: #030303; border: 0px;")
        health_hbox = QtWidgets.QHBoxLayout(health_frame)
        health_hbox.setContentsMargins(16, 6, 16, 6)

        self.health_label_prefix = QtWidgets.QLabel("Health Score :")
        self.health_label_prefix.setFont(QtGui.QFont("Helvetica", 36, QtGui.QFont.Weight.Bold))
        self.health_label_prefix.setStyleSheet("color: #FFD700; background: #030303;")
        health_hbox.addWidget(self.health_label_prefix)

        self.health_label_value = QtWidgets.QLabel("Calculating...")
        self.health_label_value.setFont(QtGui.QFont("Helvetica", 48, QtGui.QFont.Weight.Bold))
        self.health_label_value.setStyleSheet("color: #00FF88; background: #030303;")
        health_hbox.addWidget(self.health_label_value)

        vlayout.addWidget(health_frame, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Matplotlib Figure
        self.fig = Figure(facecolor="#181818", figsize=(16, 12), dpi=100)
        self.ax1 = self.fig.add_subplot(411)
        self.ax2 = self.fig.add_subplot(412)
        self.ax3 = self.fig.add_subplot(413)
        self.ax4 = self.fig.add_subplot(414)
        self.fig.subplots_adjust(hspace=0.52)
        self.canvas = FigureCanvas(self.fig)
        vlayout.addWidget(self.canvas, stretch=3)

        # Button bar
        btn_bar = QtWidgets.QHBoxLayout()
        btn_bar.setSpacing(14)
        save_btn = QtWidgets.QPushButton("🖼 Save Graph")
        save_btn.setStyleSheet("background: #181818; color: #33FF99; font-weight: bold; padding: 8px 20px;")
        save_btn.clicked.connect(self.save_graph)
        btn_bar.addWidget(save_btn)

        diag_btn = QtWidgets.QPushButton("🔍 Trust Diagnostic")
        diag_btn.setStyleSheet("background: #181818; color: #66CCFF; font-weight: bold; padding: 8px 20px;")
        diag_btn.clicked.connect(self.open_trust_diagnostic)
        btn_bar.addWidget(diag_btn)

        btn_bar.addStretch(1)
        vlayout.addLayout(btn_bar)

        # Add ASCII watermark at the bottom
        vlayout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        glyph_log("adaptive", "BenchmarkWindow initialized [PyQt6]", glyph="♻")
        print(get_footer())

        self.sampling = True
        self.benchmark_running = True
        self.scan_thread = threading.Thread(target=self.continuous_benchmark, daemon=True)
        self.scan_thread.start()

        self.glow_timer = QtCore.QTimer(self)
        self.glow_timer.timeout.connect(self.animate_glow)
        self.glow_timer.start(180)  # ms

        self.graph_timer = QtCore.QTimer(self)
        self.graph_timer.timeout.connect(self.update_graph)
        self.graph_timer.start(1400)

        self.update_graph()

    def continuous_benchmark(self):
        while self.sampling:
            self.pulse_data.extend(self.runner.benchmark_pulse_speed(10))
            new_entropy = self.runner.benchmark_entropy_reaction(10)
            self.entropy_data.extend(new_entropy)
            self.regulation_data.extend(self.runner.benchmark_regulation_speed(10))
            for i, v in enumerate(new_entropy):
                if len(self.entropy_data) > 2 and v > 2 * np.mean(self.entropy_data):
                    self.entropy_spikes.append(len(self.entropy_data) - len(new_entropy) + i)
                    if len(self.entropy_spikes) > 200:
                        self.entropy_spikes.pop(0)
                    glyph_log("entropy", f"Entropy spike detected: {v:.4f}", glyph="Δ")
            time.sleep(2)

    def compute_health_score(self):
        if self.pulse_data and self.entropy_data and self.regulation_data:
            avg_pulse = np.mean(self.pulse_data)
            avg_entropy = np.mean(self.entropy_data)
            avg_regulation = np.mean(self.regulation_data)
            score = 1 / max(avg_pulse + avg_entropy + avg_regulation, 0.001)
            glyph_log("emergent", f"Live Health Score: {score:.4f}", glyph="🧠")
            return score
        return 0

    def determine_health_color(self, score):
        if score >= 7.0: return "#00cc66"
        elif 4.0 <= score < 7.0: return "#ffff00"
        elif 1.0 <= score < 4.0: return "#ff9900"
        else: return "#cc0000"

    def animate_glow(self):
        # Animate health score color
        score = self.compute_health_score()
        base_color = self.determine_health_color(score)
        # Make a soft pulsing effect by modulating brightness
        glow = int(96 + 80 * abs(np.sin(self.pulse / 8.0)))
        if base_color.startswith("#"):
            hex_color = base_color[1:]
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            # Brighten/soften
            r = min(255, int(r + (glow - 96) / 2))
            g = min(255, int(g + (glow - 96) / 2))
            b = min(255, int(b + (glow - 96) / 2))
            color = f"#{r:02x}{g:02x}{b:02x}"
        else:
            color = base_color
        self.health_label_value.setStyleSheet(f"color: {color}; background: #030303;")
        self.pulse += 1

    def update_graph(self):
        self.ax1.clear()
        self.ax2.clear()
        self.ax3.clear()
        self.ax4.clear()

        self.ax1.plot(self.pulse_data, label="✪ Ψ Pulse Speed", color="cyan")
        self.ax1.set_title("Pulse Signal Generation Speed (Ψ)", color="cyan")
        self.ax1.set_ylabel("Time (s)", color="white")
        self.ax1.legend()
        self.ax1.grid(True)

        self.ax2.plot(self.entropy_data, label="⚡ Δ Entropy Reaction Speed", color="orange")
        for spike in self.entropy_spikes:
            self.ax2.axvline(spike, color='red', linestyle='--', linewidth=1, alpha=0.5)
        self.ax2.set_title("Entropy Reaction Speed (Δ)", color="orange")
        self.ax2.set_ylabel("Time (s)", color="white")
        self.ax2.legend()
        self.ax2.grid(True)

        self.ax3.plot(self.regulation_data, label="♻️ Regulation Adjustment Speed", color="lime")
        self.ax3.set_title("Homeostatic Regulation Speed", color="lime")
        self.ax3.set_xlabel("Samples", color="white")
        self.ax3.set_ylabel("Time (s)", color="white")
        self.ax3.legend()
        self.ax3.grid(True)

        health_score = self.compute_health_score()
        self.health_score_history.append(health_score)
        bar_color = self.determine_health_color(health_score)

        self.ax4.plot(self.health_score_history, label="🧠 Health Score Over Time", color=bar_color)
        self.ax4.set_title("Health Score History", color=bar_color)
        self.ax4.set_ylabel("Score", color="white")
        self.ax4.set_xlabel("Samples", color="white")
        self.ax4.legend()
        self.ax4.grid(True)

        self.health_label_value.setText(f"{health_score:.2f}")
        self.canvas.draw()

    def save_graph(self):
        try:
            filename = f"benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            path = os.path.join(self.graph_dir, filename)
            self.fig.savefig(path, dpi=300, bbox_inches="tight")
            glyph_log("bayesian", f"📊 Benchmark graph saved → {path}", glyph="⧊")
        except Exception as e:
            glyph_log("anomaly", f"Failed to save benchmark graph: {str(e)}", glyph="☣")

    def open_trust_diagnostic(self):
        if not hasattr(self, 'trust_diag') or self.trust_diag is None or not self.trust_diag.isVisible():
            self.trust_diag = TrustDiagnosticWindow(self)
            self.trust_diag.show()
        else:
            self.trust_diag.raise_()
            self.trust_diag.activateWindow()
        print("TrustDiagnosticWindow launch called!")  # Debug
        glyph_log("signal", "TrustDiagnosticWindow invoked via BenchmarkWindow", glyph="Ψ")
        TrustDiagnosticWindow(self)

    def closeEvent(self, event):
        self.sampling = False
        self.benchmark_running = False
        if self.scan_thread and self.scan_thread.is_alive():
            self.scan_thread.join(timeout=1)
        glyph_log("phase_lock", "Benchmark monitor closed", glyph="♇")
        super().closeEvent(event)

# For standalone test/dev run
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = BenchmarkWindow()
    win.show()
    sys.exit(app.exec())