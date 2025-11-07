# ... [HEADER BLOCK UNCHANGED] ...

import os
import sys
import numpy as np
import math
from scipy.integrate import solve_ivp

from PyQt6 import QtWidgets, QtCore, QtGui
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.core.fingerprint_oscillator import compute_fingerprint_vector
from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
from rhea_ucm.utils.memory_manager import memory_manager

from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

ASCII_STAMP = """
∕  ZADIE-RHEA ╳ ∕  ENIGMATIC  ╳
_____♏___∕                X               ╳___🧙‍♂️____
∕       SECURE MEMORY | REAL-TIME UWC ∆T ±1.2ns        ∕
∕  PAT. PEND. 63/796,404     |     Tier: Sovereign       ∕___♇___
"""

class EvolutionWindow(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🧐 Evolution Monitor — Secure Memory Diagnostics")
        self.setGeometry(180, 120, 1280, 800)
        self.setMinimumSize(1000, 700)
        self.setStyleSheet("background-color: #000000; color: #ffffff;")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowFlags(
            QtCore.Qt.WindowType.Window |
            QtCore.Qt.WindowType.WindowCloseButtonHint |
            QtCore.Qt.WindowType.WindowMinimizeButtonHint |
            QtCore.Qt.WindowType.WindowMaximizeButtonHint
        )

        # Load system relativity constants
        self.sys_constants = get_latest_system_constants()
        self.speed_of_light = self.sys_constants.get("speed_of_light", 1e8)
        self.event_horizon = self.sys_constants.get("event_horizon", 1000)
        self.grav_constant = self.sys_constants.get("gravitational_constant", 1e-8)

        glyph_log("system", f"System Relativity Constants Loaded: {self.sys_constants}", glyph="⧫")

        # Watermark
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 10))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        # Layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        header = QtWidgets.QLabel("🧚 Secure Memory Entropy Interface")
        header.setFont(QtGui.QFont("Segoe UI", 18, QtGui.QFont.Weight.Bold))
        header.setStyleSheet("color: #00ffcc; background: transparent;")
        layout.addWidget(header, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Display system constants in the window
        sys_info = QtWidgets.QLabel(
            f"System Physics: c={self.speed_of_light:.1f}, G={self.grav_constant:.3g}, EH={self.event_horizon}"
        )
        sys_info.setStyleSheet("color: #ccc; background: transparent; font-size: 11pt;")
        layout.addWidget(sys_info, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # Matplotlib Figure
        self.fig = Figure(figsize=(13, 7), dpi=100, facecolor="black")
        self.ax1 = self.fig.add_subplot(211, facecolor="black")
        self.ax2 = self.fig.add_subplot(212, facecolor="black")
        self.canvas = FigureCanvas(self.fig)
        layout.addWidget(self.canvas, stretch=3)

        # Buttons
        ctrl_bar = QtWidgets.QHBoxLayout()
        run_btn = QtWidgets.QPushButton("🛱 Run Entropy Sim")
        run_btn.setStyleSheet("background: #202020; color: #00ffcc; font-weight: bold; font-size: 13pt; padding: 8px 18px;")
        run_btn.clicked.connect(self.run_simulation)
        ctrl_bar.addWidget(run_btn)

        quit_btn = QtWidgets.QPushButton("🚪 Quit")
        quit_btn.setStyleSheet("background: #222; color: #FF5555; font-weight: bold; font-size: 13pt; padding: 8px 18px;")
        quit_btn.clicked.connect(self.safe_quit)
        ctrl_bar.addWidget(quit_btn)

        ctrl_bar.addStretch(1)
        layout.addLayout(ctrl_bar)
        layout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignBottom)

        self.trust_model = QuantumAdversarialBayesianTrust()
        self.behavior_engine = AdaptiveBehaviorEngine()

        glyph_log("emergent", "EvolutionWindow [🧐 Memory Entropy Diagnostic] initialized [PyQt6]", glyph="♇")
        print(get_footer())

    def compute_signal_a(self, t, t_osc=25, t_peak=100):
        # Make the envelope amplitude scale with the measured "speed of light"
        α = 1.2 * (self.speed_of_light / 1e8)  # Normalize to a base speed
        β = 0.035
        γ = 0.2
        μ = 0.1
        ν = 0.025
        η = 0.08
        δ = 0.5
        λ = 0.02
        ω = 0.4
        try:
            term1 = α * math.exp(-β * (t_peak - t))
            term2 = γ
            term3 = μ * (t ** (2 / 3))
            term4 = ν * t
            term5 = η * math.log(t)
            term6 = δ * math.exp(-λ * t) * math.sin(ω * (t - t_osc))
            return term1 + term2 + term3 + term4 + term5 + term6
        except Exception:
            return 0.0

    def trust_derivative(self, t, y, entropy=0.4, trust_max=1.0):
        # Use grav_constant to slow or accelerate trust drift based on system IO
        alpha = 0.6 * (1.0 + self.grav_constant * 1e8)
        beta = 0.3
        trust = y[0]
        dtrust_dt = -alpha * entropy + beta * (trust_max - trust)
        return [dtrust_dt]

    def run_simulation(self):
        # Scale the simulation range and t_osc by event_horizon
        t_max = max(100, int(self.event_horizon))
        t_vals = np.linspace(1, t_max, 200)
        t_osc = min(25, t_max // 4)
        a_trace = []
        glyph_trace = []
        glyph_coords = []
        total_scores = []
        trust_scores = []
        factor_logs = {key: [] for key in self.trust_model.get_factors().keys()}
        trust_ivp = solve_ivp(lambda t, y: self.trust_derivative(t, y), [1, t_max], [0.4], t_eval=t_vals)
        trust_scores = trust_ivp.y[0]
        for i, t in enumerate(t_vals):
            trust = trust_scores[i]
            score = self.trust_model.compute_entropy_score(t, t_osc)
            total_scores.append(score)
            for key in factor_logs:
                factor_logs[key].append(self.trust_model.last_factor_values[key])
            psi = np.sin(0.05 * t)
            delta = abs(np.cos(0.05 * t))
            phi = psi + (0.8 - psi) * 0.4
            # Entropy noise is now system-calibrated
            entropy = np.random.uniform(0.1, 1.2 * (1 + self.grav_constant * 1e8))
            a_t = self.compute_signal_a(t, t_osc)
            a_trace.append(a_t)
            glyph_log("signal", f"𝑶(t) = {a_t:.5f}", glyph="𝑶")
            try:
                _, glyph = compute_fingerprint_vector(psi, delta, phi, trust=trust, entropy=entropy)
                self.behavior_engine.adaptive_learning(score, glyph=glyph)
                if hasattr(memory_manager, "symbolic_reseal_feedback"):
                    memory_manager.symbolic_reseal_feedback(glyph, trust)
                if glyph.strip():
                    glyph_trace.append(glyph)
                    glyph_coords.append((t, trust))
                else:
                    glyph_trace.append(" ")
                    glyph_coords.append((t, trust))
            except Exception:
                glyph_trace.append(" ")
                glyph_coords.append((t, trust))
        # Plot 1: Stacked Trust Factors
        self.ax1.clear()
        stack_data = np.array([factor_logs[name] for name in factor_logs])
        self.ax1.stackplot(t_vals, stack_data, labels=factor_logs.keys())
        self.ax1.set_title("Stacked Area Chart of Trust Components", color="white")
        self.ax1.set_xlabel("Time", color="white")
        self.ax1.set_ylabel("Trust Score Contribution", color="white")
        self.ax1.tick_params(colors="white")
        self.ax1.legend(loc='upper right', fontsize='small')
        # Plot 2: Multi-Line Trust and Signal
        self.ax2.clear()
        for name in factor_logs.keys():
            self.ax2.plot(t_vals, factor_logs[name], label=name)
        self.ax2.plot(t_vals, trust_scores, label="ODE Trust Score", color='cyan', linewidth=2, linestyle='--')
        self.ax2.plot(t_vals, a_trace, label="𝑶(t) — Signal Envelope", color='#ff66cc', linewidth=1.5, linestyle='-.')
        for i, glyph in enumerate(glyph_trace):
            if glyph.strip():
                self.ax2.annotate(glyph, glyph_coords[i], color="#00ffcc", fontsize=8, ha="center", va="bottom")
        self.ax2.set_title("Multi-Line Plot of Trust Components Over Time", color="white")
        self.ax2.set_xlabel("Time", color="white")
        self.ax2.set_ylabel("Score", color="white")
        self.ax2.tick_params(colors="white")
        self.ax2.legend(loc='upper right', fontsize='small')
        self.fig.tight_layout()
        self.canvas.draw()

    def safe_quit(self):
        glyph_log("trust_loss", "🚩 EvolutionWindow closed", glyph="⬸")
        self.close()

# Standalone launch for test/dev
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = EvolutionWindow()
    win.show()