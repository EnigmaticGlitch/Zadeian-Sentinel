from PyQt6 import QtWidgets, QtCore, QtGui
import sys
import numpy as np
import math
import pyqtgraph as pg

from rhea_ucm.utils.memory_manager import memory_manager
from rhea_ucm.utils.real_time_loop import get_monitor_instance
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.core.fingerprint_oscillator import compute_fingerprint_vector
from gui.rts_settings_window import RTSSettingsWindow

ASCII_STAMP = """
 _____䷞_____     _____®_____
∕  ZADIE-RHEA ╲ ∕  ENIGMATIC  ╲
_____♏___∕                X               ╲___🧙‍♂️____
∕             PMR RECURSION                 ╲
∕   U.S. PAT. PEND. 63/796,404               ╲___♗♇___
│                      │                      │
ΔT -1.2ns           REAL-TIME             ΔT +1.2ns
▼ PSYCH/CIS/ENG      ▼ TECKNOWS             ▼ FATHER

▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
║ ZADEIAN-RHEA v5.0 | PMR · UWC · SFI · RUM · ADO | 🧙‍♂️♇♏ ║
║      REAL-TIME ENTROPY SIGNAL MONITORING | Tier: Sovereign     ║
▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
"""

class RTSWindow(QtWidgets.QWidget):  # Use QWidget (NOT QDialog)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("RTS Signal Monitor — ZADEIAN Sentinel")
        self.setWindowFlags(
            QtCore.Qt.WindowType.Window |
            QtCore.Qt.WindowType.CustomizeWindowHint |
            QtCore.Qt.WindowType.WindowMinimizeButtonHint |
            QtCore.Qt.WindowType.WindowMaximizeButtonHint |
            QtCore.Qt.WindowType.WindowCloseButtonHint
        )

        self.setGeometry(110, 110, 1100, 850)
        self.setMinimumSize(800, 550)
        self.setObjectName("RTSMainWidget")
        self.is_paused = False

        self.monitor = get_monitor_instance()

        self.setStyleSheet("""
            QWidget#RTSMainWidget {
                border: 3px solid #33FF99;
                border-radius: 16px;
                background-color: #1a1a1a;
            }
            QWidget {
                color: #ffffff;
            }
        """)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)

        # ASCII banner
        self.banner = QtWidgets.QTextEdit(self)
        self.banner.setReadOnly(True)
        self.banner.setText(ASCII_STAMP)
        self.banner.setFont(QtGui.QFont("Courier New", 9))
        self.banner.setStyleSheet("background: #000; color: #2e5411; border: 0px;")
        self.banner.setMaximumHeight(130)
        layout.addWidget(self.banner)

        # Control bar
        btn_bar = QtWidgets.QHBoxLayout()
        self.start_btn = QtWidgets.QPushButton("▶ Start Scan")
        self.start_btn.setStyleSheet("background: #1a1a1a; color: #33FF99;")
        self.start_btn.clicked.connect(self.start_scan)
        btn_bar.addWidget(self.start_btn)

        self.stop_btn = QtWidgets.QPushButton("■ Stop Scan")
        self.stop_btn.setStyleSheet("background: #1a1a1a; color: #FF5555;")
        self.stop_btn.clicked.connect(self.stop_scan)
        btn_bar.addWidget(self.stop_btn)

        self.pause_btn = QtWidgets.QPushButton("⏸ Pause")
        self.pause_btn.setStyleSheet("background: #1a1a1a; color: #FFCC00;")
        self.pause_btn.clicked.connect(self.toggle_pause)
        btn_bar.addWidget(self.pause_btn)

        self.plot_btn = QtWidgets.QPushButton("📈 Plot Graph")
        self.plot_btn.setStyleSheet("background: #1a1a1a; color: #66CCFF;")
        self.plot_btn.clicked.connect(self.plot_graph)
        btn_bar.addWidget(self.plot_btn)

        self.quit_btn = QtWidgets.QPushButton("✖ Exit RTS Monitor")
        self.quit_btn.setStyleSheet("background: #1a1a1a; color: #FF6666;")
        self.quit_btn.clicked.connect(self.safe_quit)
        btn_bar.addWidget(self.quit_btn)

        self.settings_btn = QtWidgets.QPushButton("⚙ Settings")
        self.settings_btn.setStyleSheet("background: #1a1a1a; color: gray;")
        self.settings_btn.clicked.connect(self.open_settings_window)
        btn_bar.addWidget(self.settings_btn)
        layout.addLayout(btn_bar)

        # Four pyqtgraph plots
        self.pgplots = []
        self.plot_titles = [
            ("Ψ Signal", "cyan"),
            ("Δ Entropy Drift", "red"),
            ("Φ Target Modulation", "orange"),
            ("🧠 Health Score + Lorenz FP", "lime")
        ]
        plot_grid = QtWidgets.QGridLayout()
        for i, (title, color) in enumerate(self.plot_titles):
            plot = pg.PlotWidget(background='k')
            plot.setTitle(title, color='w', size='16pt')
            plot.showGrid(x=True, y=True)
            plot.getAxis('bottom').setPen('w')
            plot.getAxis('left').setPen('w')
            self.pgplots.append(plot)
            plot_grid.addWidget(plot, i // 2, i % 2)
        layout.addLayout(plot_grid)

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(1200)  # ms

        glyph_log("adaptive", "RTSWindow [ΨΔΦ→🧠] initialized [PyQtGraph]", glyph="♇")
        print(get_footer())

    def open_settings_window(self):
        dlg = RTSSettingsWindow(self)
        dlg.exec()

    def start_scan(self):
        self.monitor.start()

    def stop_scan(self):
        self.monitor.stop()
        self.is_paused = False

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        self.pause_btn.setText("▶ Resume" if self.is_paused else "⏸ Pause")
        state = "paused" if self.is_paused else "resumed"
        glyph_log("signal", f"RTS plotting {state} by user", glyph="Φ")

    def plot_graph(self):
        self.update_plot(force=True)

    def _downsample(self, arr, max_points=150):
        if arr is None:
            return []
        return arr[-max_points:]

    def update_plot(self, force=False):
        if not self.monitor.running and not force:
            return
        if self.is_paused and not force:
            return
        max_points = 150
        psi = self._downsample(list(self.monitor.psi_values), max_points)
        delta = self._downsample(list(self.monitor.delta_values), max_points)
        phi = self._downsample(list(self.monitor.phi_values), max_points)
        score = self._downsample(list(self.monitor.health_scores), max_points)
        entropy = self._downsample(list(memory_manager.buffer.entropy_vector), max_points)
        lorenz_fp_norm = self._downsample(list(getattr(self.monitor, "lorenz_fp_norm_history", [])), max_points)
        t = np.arange(len(psi))

        # Plot 1: Ψ Signal
        self.pgplots[0].clear()
        self.pgplots[0].plot(t, psi, pen=pg.mkPen('c', width=2), symbol='o', symbolPen='c', symbolBrush='c')

        # Plot 2: Δ Entropy Drift
        self.pgplots[1].clear()
        capped_entropy = [min(d, math.log2(32)) for d in delta]
        self.pgplots[1].plot(t, capped_entropy, pen=pg.mkPen('r', width=2), symbol='x', symbolPen='r', symbolBrush='r')

        # Plot 3: Φ Target Modulation
        self.pgplots[2].clear()
        self.pgplots[2].plot(t, phi, pen=pg.mkPen('y', width=2), symbol='o', symbolPen='y', symbolBrush='y')

        # Plot 4: 🧠 Health Score + Lorenz FP overlay
        self.pgplots[3].clear()
        health_curve = self.pgplots[3].plot(t, score, pen=pg.mkPen('g', width=2), symbol=None, name="🧠 Health")

        # Lorenz FP Norm overlay as dashed blue
        if lorenz_fp_norm and len(lorenz_fp_norm) == len(score):
            self.pgplots[3].plot(
                t, lorenz_fp_norm,
                pen=pg.mkPen('#00BFFF', width=1.5, style=QtCore.Qt.PenStyle.DashLine),
                name="Lorenz FP Norm"
            )

        # Glyph overlays (scatter)
        glyphs = []
        for i in range(len(psi)):
            try:
                fingerprint, glyph = compute_fingerprint_vector(
                    psi[i], delta[i], phi[i], trust=score[i], entropy=entropy[i] if i < len(entropy) else 0
                )
                color = None
                symbol = None
                size = 16
                if glyph == "☣":
                    color, symbol = '#FF2222', 'x'
                elif glyph == "⧊":
                    color, symbol = '#FF8C00', 's'
                elif glyph == "Δ":
                    color, symbol = '#FFD700', 't'
                elif glyph == "✫":
                    color, symbol = '#33FF99', 'o'
                if color and symbol:
                    spot = dict(pos=(i, score[i]), brush=color, size=size, symbol=symbol)
                    glyphs.append(spot)
            except Exception:
                continue
        if glyphs:
            scatter = pg.ScatterPlotItem(size=16)
            scatter.addPoints(glyphs)
            self.pgplots[3].addItem(scatter)

    def safe_quit(self):
        self.monitor.stop()
        self.close()
        glyph_log("trust_loss", "🚩 RTSWindow closed", glyph="⬸")

def launch_rts_interface_gui():
    app = QtWidgets.QApplication.instance()
    owns_app = False
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
        owns_app = True
    win = RTSWindow()
    win.show()
    if owns_app:
        sys.exit(app.exec())

if __name__ == '__main__':
    launch_rts_interface_gui()