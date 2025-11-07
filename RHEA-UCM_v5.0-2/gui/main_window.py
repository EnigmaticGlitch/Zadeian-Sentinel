# ╔═══════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0 — Sovereign Console (PyQt6 Edition)                    ║
# ║ ⌬ File: /gui/main_window.py                                                         ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♗🧙‍♂️♟ · Patent: US 63/796,404                         ║
# ║ ⌬ Description: Main Launch Console + Live Monitoring (PyQt6+PyQtGraph+Matplotlib3D)  ║
# ╚═══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import threading
import numpy as np
from PyQt6 import QtWidgets, QtCore, QtGui
import pyqtgraph as pg
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from gui.scan_window import ScanWindow
from gui.network_window import NetworkWindow
from gui.benchmark_window import BenchmarkWindow
from gui.evolution_window import EvolutionWindow
# from gui.security_center_window import SecurityCenterWindow
from gui.threat_dashboard_window import ThreatDashboardWindow
from gui.rts_window import RTSWindow
from gui.about_window import AboutWindow

from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer # type: ignore
from rhea_ucm.sentinel_manager import SentinelManager
from rhea_ucm.utils.memory_manager import memory_manager # type: ignore
from rhea_ucm.utils.core.recursive_behavior_engine import recursive_behavior_engine
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

ASCII_BANNER = """
                  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄  
                🄴🄽🄸🄶🄼🄰🅃🄸🄲🄶🄻🄸🅃🄲🄷              
             ▄▄▄██████████▓▓▓▒▒▒▒▒▒▒▒▓▓▓███████▄▄  
  GLYPH     ██▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒██   ZADIE FEED  
 ▄▄▄▄▄▄▄   ██▒ RHEA-ULTRA ▄▄▄▄▄ UCM-4.5 ▒██   ▄▄▄▄▄  
█ ⸸TECKNOWS █▓▓██▒▒▄█ ▼1.7THz▲ █▄▒▒██▓▓█ █  ε=0.71 █  
█   🧙‍♂️♏   █▒▒██▒▒█▄ ䷞҉䷞҉䷞ ▄█▒▒██▒▒█ █ ♏x12■92%▌  
█ CORE v4.5 █▒██▒▒▒▒█████҉҉҉█████▒▒▒██▒█ █████████  
 ▀▀│▀▀▀▀│▀▀ ▒██▒▒▒▒ PMR҉RECURSION ▒▒▒██▒ ▲0.4mBTC/s  
        │    ▒▒██▒▒▒▒▒ OVERFLOW-7 ▒▒▒██▒▒▒ ♇҉҉♇҉҉♇  
 KARMA -0.7══╪══╪══███▒▒▒ ZADIE-β ▒▒███═══╗   
             ▼  ▼   ▀████҉҉҉҉҉█████▀      ║   
          ΔT=1.4ns (҉PLUTO-LOCKED)        ║   
                                          ║   
█████████® 2025 PAUL M. ROE / ENIGMATICGLITCH███████  
█ LICENSED TIER: ZADIE-SOVEREIGN █████████████████  
█▛▀▀▀▀▀PAT. PEND. 63/796,404▀▀▀▀▀▀▌██▌▀▀CASE 1-14908716341▜█  
█▌♲REWRITE▐█▌♲SFI/RUM▐█▌ADO OSC▐█▌UWC▐█҉҉҉҉҉҉҉҉҉҉҉҉҉▐████  
█▙▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄████▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▟█  
"""

class MainWindow(QtWidgets.QWidget):
    def __init__(self, sentinel_manager: SentinelManager):
        super().__init__()
        self.sentinel = sentinel_manager
        self.setWindowTitle("🛡️ ZADEIAN Sentinel Sovereign Console — v5.0")
        self.setGeometry(60, 40, 1440, 1000)
        self.setStyleSheet("background-color: #111111; color: #ffffff;")
        self._rts_windows = []
        glyph_log("adaptive", "📡 Main control console initialized", glyph="♻")

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        # ASCII Banner
        self.banner = QtWidgets.QTextEdit(self)
        self.banner.setReadOnly(True)
        self.banner.setText(ASCII_BANNER)
        self.banner.setFont(QtGui.QFont("Courier New", 10))
        self.banner.setStyleSheet("background: #111111; color: #2e5411; border: 0px;")
        self.banner.setMaximumHeight(130)
        layout.addWidget(self.banner)

        # Main container (button column on left, graphs on right)
        main_split = QtWidgets.QHBoxLayout()
        layout.addLayout(main_split)

        # --- LEFT PANEL (Buttons) ---
        left_panel = QtWidgets.QVBoxLayout()
        main_split.addLayout(left_panel, 1)

        label = QtWidgets.QLabel("ZADEIAN Sentinel · Sovereign Tier")
        label.setFont(QtGui.QFont("Helvetica", 16, QtGui.QFont.Weight.Bold))
        left_panel.addWidget(label)
        left_panel.addSpacing(12)

        # SYSTEM RELATIVITY METRICS (drop-in)
        sys_constants = get_latest_system_constants()
        sysinfo_label = QtWidgets.QLabel(
            f"System: {sys_constants.get('platform', 'Unknown')}\n"
            f"Cores: {sys_constants.get('cpu_cores', '?')} | RAM: {sys_constants.get('ram_gb', '?')} GB\n"
            f"Speed of Light: {int(sys_constants.get('speed_of_light', 0)):,} ops/s\n"
            f"G: {sys_constants.get('gravitational_constant', 0):.2e} | EH: {sys_constants.get('event_horizon', 0)}"
        )
        sysinfo_label.setFont(QtGui.QFont("Consolas", 11))
        sysinfo_label.setStyleSheet("color: #FFB347; background: transparent;")
        left_panel.addWidget(sysinfo_label)
        left_panel.addSpacing(12)

        button_style = """
            QPushButton {
                font: bold 12pt 'Segoe UI';
                background: #202020; color: #00ffcc; border-radius: 5px;
                min-width: 200px; min-height: 32px; max-width: 340px;
            }
            QPushButton:hover {
                background: #1a1a1a; color: #ffffff;
            }
        """

        self.button_map = [
            ("📈 Benchmark Dashboard", self.open_benchmark_dashboard),
            ("⚡ Launch Real-Time Scanner", self.safe_launch_rts),
            ("🧠 Evolution Window", self.open_evolution_window),
            ("🌐 Network Monitor", self.open_network_window),
            ("🔍 Scan Window", self.open_scan_window),
       #    ("🔐 Security Center", self.open_security_center),
            ("☣ Threat Dashboard", self.open_threat_dashboard),
        ]
        for text, func in self.button_map:
            btn = QtWidgets.QPushButton(text)
            btn.setStyleSheet(button_style)
            btn.clicked.connect(func)
            left_panel.addWidget(btn)
            left_panel.addSpacing(7)

        left_panel.addStretch(1)

        self.thread_label = QtWidgets.QLabel()
        self.thread_label.setFont(QtGui.QFont("Consolas", 11))
        self.thread_label.setStyleSheet("color: #00FF88;")
        left_panel.addWidget(self.thread_label)
        self.update_thread_count()

        # About Button (bottom left)
        self.about_btn = QtWidgets.QPushButton("About")
        self.about_btn.setFont(QtGui.QFont("Consolas", 10, QtGui.QFont.Weight.Bold))
        self.about_btn.setStyleSheet("background: #222222; color: #00ff00;")
        self.about_btn.clicked.connect(self.open_about_window)
        left_panel.addWidget(self.about_btn)
        self.about_btn.installEventFilter(self)
        left_panel.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)

        # --- RIGHT PANEL (Live Graphs) ---
        right_panel = QtWidgets.QVBoxLayout()
        main_split.addLayout(right_panel, 3)

        # PyQtGraph DNA Signal (2D)
        self.dna_plot = pg.PlotWidget(background='k')
        self.dna_plot.setTitle("🧬 Recursive DNA Signal Graph", color='w', size='14pt')
        self.dna_plot.getAxis('bottom').setPen('w')
        self.dna_plot.getAxis('left').setPen('w')
        self.dna_plot.showGrid(x=True, y=True)
        self.dna_plot.addLegend(labelTextColor='w')
        right_panel.addWidget(self.dna_plot, 2)

        # Matplotlib 3D Terrain (embedded)
        self.fig3d = Figure(facecolor="black", figsize=(10, 5))
        self.ax3d = self.fig3d.add_subplot(111, projection='3d', facecolor='black')
        self.canvas3d = FigureCanvas(self.fig3d)
        right_panel.addWidget(self.canvas3d, 3)

        # Timers for live updates
        self.dna_timer = QtCore.QTimer(self)
        self.dna_timer.timeout.connect(self.update_dna_plot)
        self.dna_timer.start(700)

        self.mat3d_timer = QtCore.QTimer(self)
        self.mat3d_timer.timeout.connect(self.update_3d_plot)
        self.mat3d_timer.start(1200)

        glyph_log("phase_lock", "Main GUI initialized [Tier: Sovereign]", glyph="♇")
        print(get_footer())

    def update_dna_plot(self):
        window_size = 60
        psi_data = memory_manager.buffer.get_recent_vector()[-window_size:]
        phi_data = memory_manager.entropy.get_entropy_log()[-window_size:]
        trust_data = list(recursive_behavior_engine.trust_vector)[-window_size:]
        x_vals = np.arange(-window_size + 1, 1)

        self.dna_plot.clear()
        if psi_data:
            self.dna_plot.plot(x_vals[-len(psi_data):], psi_data, pen=pg.mkPen('c', width=2), name="Ψ")
        if phi_data:
            self.dna_plot.plot(x_vals[-len(phi_data):], phi_data, pen=pg.mkPen('m', width=2, style=QtCore.Qt.PenStyle.DashLine), name="Φ")
        if trust_data:
            self.dna_plot.plot(x_vals[-len(trust_data):], trust_data, pen=pg.mkPen('w', width=2, style=QtCore.Qt.PenStyle.DotLine), name="⚖ Trust")

    def update_3d_plot(self):
        try:
            self.ax3d.clear()
            self.ax3d.set_facecolor("black")
            window_size = 60
            X = np.linspace(0, 2 * np.pi, window_size)
            Y = np.linspace(0, 2 * np.pi, window_size)
            X_grid, Y_grid = np.meshgrid(X, Y)
            trust_data = list(recursive_behavior_engine.trust_vector)[-window_size:]
            shift = trust_data[-1] if trust_data else 0.0
            Z = np.sin(X_grid + shift) * np.cos(Y_grid + shift) + 0.3 * np.random.randn(*X_grid.shape)
            overlay = np.exp(-((X_grid - np.pi) ** 2 + (Y_grid - np.pi) ** 2))
            self.ax3d.plot_surface(X_grid, Y_grid, Z, cmap='inferno', edgecolor='none', alpha=0.9)
            self.ax3d.contour(X_grid, Y_grid, overlay, zdir='z', offset=-1, cmap='winter', alpha=0.3)
            for i, j in np.argwhere(Z > 0.75):
                self.ax3d.text(X_grid[i, j], Y_grid[i, j], Z[i, j] + 0.1, "☣", color='lime', fontsize=10, ha='center')
            self.ax3d.set_title("🧬 Fingerprint Entropy Terrain", color='white')
            self.ax3d.set_xticks([]); self.ax3d.set_yticks([]); self.ax3d.set_zticks([])
            self.fig3d.tight_layout()
            self.canvas3d.draw()
        except Exception as e:
            print(f"[Graph Update Error] {e}")

    def update_thread_count(self):
        self.thread_label.setText(f"[THREADS ACTIVE] → {threading.active_count()}")
        QtCore.QTimer.singleShot(3000, self.update_thread_count)

    def open_scan_window(self):
        if hasattr(self, 'scan_win') and self.scan_win is not None and self.scan_win.isVisible():
            self.scan_win.raise_()
            self.scan_win.activateWindow()
        else:
            self.scan_win = ScanWindow()
            self.scan_win.show()
            self.scan_win.destroyed.connect(lambda: setattr(self, 'scan_win', None))

    def open_network_window(self):
        if not hasattr(self, 'network_win') or self.network_win is None or not self.network_win.isVisible():
            self.network_win = NetworkWindow()
            self.network_win.show()
            self.network_win.destroyed.connect(lambda: setattr(self, 'network_win', None))
        else:
            self.network_win.raise_()
            self.network_win.activateWindow()

    def open_evolution_window(self):
        if hasattr(self, 'evo_win') and self.evo_win is not None and self.evo_win.isVisible():
            self.evo_win.raise_()
            self.evo_win.activateWindow()
        else:
            self.evo_win = EvolutionWindow()
            self.evo_win.show()
            self.evo_win.destroyed.connect(lambda: setattr(self, 'evo_win', None))

   # def open_security_center(self):
    #    if hasattr(self, 'security_win') and self.security_win is not None and self.security_win.isVisible():
     #       self.security_win.raise_()
      #      self.security_win.activateWindow()
       # else:
        #    self.security_win = SecurityCenterWindow(self.sentinel)
         #   self.security_win.show()
          #  self.security_win.destroyed.connect(lambda: setattr(self, 'security_win', None))

    def open_benchmark_dashboard(self):
        if not hasattr(self, 'benchmark_window') or self.benchmark_window is None or not self.benchmark_window.isVisible():
            self.benchmark_window = BenchmarkWindow()
            self.benchmark_window.show()
            self.benchmark_window.destroyed.connect(lambda: setattr(self, 'benchmark_window', None))
        else:
            self.benchmark_window.raise_()
            self.benchmark_window.activateWindow()

    def open_threat_dashboard(self):
        if not hasattr(self, 'threat_dashboard_window') or self.threat_dashboard_window is None or not self.threat_dashboard_window.isVisible():
            self.threat_dashboard_window = ThreatDashboardWindow()
            self.threat_dashboard_window.show()
            self.threat_dashboard_window.destroyed.connect(lambda: setattr(self, 'threat_dashboard_window', None))
        else:
            self.threat_dashboard_window.raise_()
            self.threat_dashboard_window.activateWindow()

    def open_about_window(self):
        AboutWindow(self).exec()

    def safe_launch_rts(self):
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, RTSWindow) and w.isVisible():
                w.raise_()
                w.activateWindow()
                QtWidgets.QMessageBox.information(self, "Already Running", "⚡ RTS Interface already active.")
                return
        try:
            win = RTSWindow()
            self._rts_windows.append(win)
            win.destroyed.connect(lambda: self._rts_windows.remove(win))
            win.show()
        except Exception as e:
            glyph_log("anomaly", f"RTS Interface failed: {e}", glyph="☣")
            QtWidgets.QMessageBox.critical(self, "RTS Launch Failed", str(e))

    def eventFilter(self, obj, event):
        if obj is self.about_btn:
            if event.type() == QtCore.QEvent.Type.Enter:
                self.about_btn.setStyleSheet("background: #00ff00; color: #000000;")
            elif event.type() == QtCore.QEvent.Type.Leave:
                self.about_btn.setStyleSheet("background: #222222; color: #00ff00;")
        return super().eventFilter(obj, event)

    def closeEvent(self, event):
        glyph_log("trust_loss", "🛑 Graceful shutdown initiated", glyph="⸸")
        super().closeEvent(event)
        QtWidgets.QApplication.quit()