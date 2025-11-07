# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                            ║
# ║ ⌬ File: /gui/about_window.py                                            ║
# ║ ⌬ Description: About Page — Software Info + Licensing + Attribution     ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
from PyQt6 import QtWidgets, QtGui, QtCore
# *VV REMOVE AFTER SIMULATIONS VV*
from tests_and_sims.memory_chaos_attack import start_chaos_attack_thread

import rhea_ucm.utils.network_scan as network_scan

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class AboutWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About :: ZADEIAN-RHEA Sentinel v5.0")
        self.setStyleSheet("background-color: #000000; color: #00ff00;")
        self.setFixedSize(760, 540)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QtWidgets.QLabel("ZADEIAN-RHEA Sentinel v5.0")
        title.setFont(QtGui.QFont("Consolas", 20, QtGui.QFont.Weight.Bold))
        title.setStyleSheet("color: #00ff88; background: #000;")
        layout.addWidget(title, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        subtitle = QtWidgets.QLabel("Recursive Entropy-Heuristic Adaptive Intelligence System")
        subtitle.setFont(QtGui.QFont("Consolas", 12))
        subtitle.setStyleSheet("color: #ffaa00; background: #000;")
        layout.addWidget(subtitle, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(8)

        info_text = (
            "📜 Patent-Pending :: U.S. Application No. 63/796,404\n"
            "© 2025 ZADEIAN-RHEA Framework — All Rights Reserved\n\n"
            "🔒 Quantum-Safe · Entropy-Adaptive · Recursive Glyph Engine\n"
            "🧬 Built with Sovereign Glyphsets: ♻🧠ΔΦ⸸   Tier: Sovereign\n\n"
            "🔧 Core Logic + Architecture by: EnigmaticGlitch\n"
            "✉ Contact: tecknows.maine@gmail.com\n\n"
            "This software operates under strict symbolic transformation.\n"
            "Internal mechanisms and trust calibration logic are encrypted\n"
            "within QuantumMemoryFabric™ and remain confidential."
        )
        keywords = [
            "Patent-Pending", "Application", "Framework", "Quantum-Safe",
            "Recursive", "Glyph", "Engine", "Glyphsets", "Tier", "Sovereign",
            "Core", "Logic", "Architecture", "EnigmaticGlitch", "Contact", "QuantumMemoryFabric"
        ]
        info_rich = ""
        for line in info_text.split('\n'):
            for word in line.split(' '):
                if any(kw.lower() in word.lower() for kw in keywords):
                    info_rich += f"<b>{word}</b> "
                else:
                    info_rich += f"{word} "
            info_rich += "<br>"
        info_label = QtWidgets.QLabel()
        info_label.setTextFormat(QtCore.Qt.TextFormat.RichText)
        info_label.setStyleSheet("color: #00ff00; background: #000; font-family: Consolas; font-size: 10.5pt;")
        info_label.setText(info_rich)
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        layout.addSpacing(14)

        self.close_btn = QtWidgets.QPushButton("❌ Close")
        self.close_btn.setFont(QtGui.QFont("Consolas", 11, QtGui.QFont.Weight.Bold))
        self.close_btn.setStyleSheet("""
            QPushButton {
                background: #222222;
                color: #00ff00;
                border: 0px;
                padding: 8px 22px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background: #00ff00;
                color: #000000;
            }
        """)
        self.close_btn.clicked.connect(self.accept)
        layout.addWidget(self.close_btn, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

        # === HIDDEN DEV TOOLS ===
        self.dev_btn = QtWidgets.QPushButton("🔥 CHAOS Attack [DEV]")
        self.dev_btn.setFont(QtGui.QFont("Consolas", 10))
        self.dev_btn.setStyleSheet("""
            QPushButton {
                background: #222; color: #FF3333; border-radius: 3px; padding: 6px 18px;
            }
            QPushButton:hover {
                background: #FF3333; color: #FFF; font-weight: bold;
            }
        """)
        self.dev_btn.setVisible(False)
        self.dev_btn.clicked.connect(self.toggle_chaos_attack)
        layout.addWidget(self.dev_btn, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)
        self.chaos_active = False
        self.chaos_stop_event = None

        # === Baseline Mode button (Hidden by default, toggled with Ctrl+Alt+B) ===
        self.baseline_btn = QtWidgets.QPushButton("Baseline Mode [DEV]")
        self.baseline_btn.setFont(QtGui.QFont("Consolas", 10))
        self.baseline_btn.setStyleSheet("background: #222; color: #FFB200; border-radius: 3px; padding: 6px 18px;")
        self.baseline_btn.setVisible(False)
        self.baseline_btn.clicked.connect(self.toggle_baseline_mode)
        layout.addWidget(self.baseline_btn, alignment=QtCore.Qt.AlignmentFlag.AlignHCenter)

    def keyPressEvent(self, event):
        if (event.key() == QtCore.Qt.Key.Key_C
            and event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier
            and event.modifiers() & QtCore.Qt.KeyboardModifier.AltModifier):
            self.dev_btn.setVisible(not self.dev_btn.isVisible())
        elif (event.key() == QtCore.Qt.Key.Key_B
               and event.modifiers() & QtCore.Qt.KeyboardModifier.ControlModifier
               and event.modifiers() & QtCore.Qt.KeyboardModifier.AltModifier):
            self.baseline_btn.setVisible(not self.baseline_btn.isVisible())
        elif event.key() == QtCore.Qt.Key.Key_Escape:
            self.accept()
        else:
            super().keyPressEvent(event)

    def toggle_chaos_attack(self):
        if not self.chaos_active:
            self.chaos_stop_event = start_chaos_attack_thread(interval=1.25)
            self.chaos_active = True
            QtWidgets.QMessageBox.warning(
                self, "CHAOS DEV ATTACK",
                "Live memory chaos attack is NOW ACTIVE.\n\nWatch for entropy/trust spikes!\n\nPress again to deactivate."
            )
        else:
            if self.chaos_stop_event:
                self.chaos_stop_event.set()
            self.chaos_active = False
            QtWidgets.QMessageBox.information(self, "CHAOS ATTACK", "Chaos attack thread STOPPED.")

    def toggle_baseline_mode(self):
        network_scan.baseline_mode = not getattr(network_scan, "baseline_mode", False)
        if network_scan.baseline_mode:
            msg = ("Baseline Mode is now <b>ON</b>.<br><br>"
                   "<b>All NEW, unknown network patterns will be trusted (baselined) until you turn this OFF.</b>")
            color = "#FFB200"
            glyph = "⏳"
        else:
            msg = ("Baseline Mode is now <b>OFF</b>.<br><br>"
                   "<b>Baselining stopped. Unknown patterns will now be treated as threats.</b>")
            color = "#00ff88"
            glyph = "⏹️"
        QtWidgets.QMessageBox.information(
            self, "Baseline Mode",
            f"<span style='color:{color}'>{msg}</span>"
        )
        try:
            network_scan.glyph_log("baseline_toggle", msg.replace("<br>", "\n"), glyph=glyph)
        except Exception:
            pass