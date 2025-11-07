# ═══════════════════════════════════════════════════════════════════════════════════
# ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.
# ⌬ ZADEIAN-RHEA Sentinel v5.0
# ⌬ File: /gui/trust_diagnostic_window.py
# ⌬ Tier: Sovereign · Glyphset: Ψ∆Φ⚖️
# ⌬ Description: Trust Diagnostic Window — Entropy-Calibrated Multi-Factor Plot Viewer
# ═══════════════════════════════════════════════════════════════════════════════════

import os
import sys
import numpy as np

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QSizePolicy, QLabel
)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class TrustDiagnosticWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🧬 Trust Diagnostic Analyzer")
        self.setMinimumSize(1200, 850)
        self.setStyleSheet("background-color: black; color: white;")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)

        self.model = QuantumAdversarialBayesianTrust()

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Physics constants banner
        constants = get_latest_system_constants()
        phys_const = (
            f"System Physics: c={constants['speed_of_light']:.2e}, "
            f"G={constants['gravitational_constant']:.2e}, "
            f"EH={constants['event_horizon']}"
        )
        const_label = QLabel(phys_const)
        const_label.setStyleSheet("color: #00ffcc; background: black; font-size: 12pt;")
        layout.addWidget(const_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.fig = Figure(figsize=(12, 6), dpi=100, facecolor="black")
        self.ax1 = self.fig.add_subplot(211, facecolor="black")
        self.ax2 = self.fig.add_subplot(212, facecolor="black")
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.canvas)

        # Generate Plot Button
        self.plot_button = QPushButton("📊 Generate Diagnostics")
        self.plot_button.setStyleSheet(
            "background-color: #202020; color: #00ffcc; font-weight: bold; font-size: 14px;"
        )
        self.plot_button.clicked.connect(self.generate_plots)
        layout.addWidget(self.plot_button)

        glyph_log("signal", "TrustDiagnosticWindow Launched", glyph="Ψ")

    def generate_plots(self):
        try:
            t_vals = np.linspace(1, 100, 200)
            t_osc = 25
            total_scores = []
            factor_logs = {k: [] for k in self.model.get_factors().keys()}

            for t in t_vals:
                score = self.model.compute_entropy_score(t, t_osc)
                total_scores.append(score)
                for key in factor_logs:
                    factor_logs[key].append(self.model.last_factor_values[key])

            self.ax1.clear()
            stack_data = np.array([factor_logs[name] for name in factor_logs])
            self.ax1.stackplot(t_vals, stack_data, labels=factor_logs.keys())
            self.ax1.set_title("Trust Component Contributions", color="white")
            self.ax1.set_xlabel("Time", color="white")
            self.ax1.set_ylabel("Score Contribution", color="white")
            self.ax1.tick_params(colors="white")
            self.ax1.legend(loc='upper right', fontsize='small', facecolor="black", labelcolor="white")

            self.ax2.clear()
            for name in factor_logs.keys():
                self.ax2.plot(t_vals, factor_logs[name], label=name)
            self.ax2.plot(t_vals, total_scores, label="Total Trust Score", color='white', linewidth=2, linestyle='--')
            self.ax2.set_title("Multi-Line Trust Component Plot", color="white")
            self.ax2.set_xlabel("Time", color="white")
            self.ax2.set_ylabel("Score", color="white")
            self.ax2.tick_params(colors="white")
            self.ax2.legend(loc='upper right', fontsize='small', facecolor="black", labelcolor="white")

            self.fig.tight_layout()
            self.canvas.draw()
            glyph_log("plot", "Trust Diagnostic Graphs Updated", glyph="∆")
        except Exception as e:
            glyph_log("anomaly", f"TrustDiagnosticWindow failed: {e}", glyph="☣")

    def closeEvent(self, event):
        glyph_log("signal", "TrustDiagnosticWindow Closed", glyph="✖")
        event.accept()