# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                            ║
# ║ ⌬ File: /gui/security_center_window.py                                  ║
# ║ ⌬ Description: GUI Trust Center & Symbolic Signature Quarantine Engine  ║
# ║ ⌬ Glyphset: ⚖Ψ⧊⸸♻ · Patent: US 63/796,404                              ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
from PyQt6 import QtWidgets, QtGui, QtCore
from rhea_ucm.utils.core.moniker_signatures import glyph_log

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

class SecurityCenterWindow(QtWidgets.QWidget):
    def __init__(self, sentinel_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚖ ZADEIAN Security Trust Center · Signature Control")
        self.setGeometry(240, 140, 900, 690)
        self.setMinimumSize(800, 550)
        self.setStyleSheet("background-color: #030303; color: #ffffff;")
        self.sentinel = sentinel_manager

        # ════════════════[ Layout ]════════════════
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)

        # ══ Watermark
        self.watermark = QtWidgets.QLabel(ASCII_STAMP)
        self.watermark.setFont(QtGui.QFont("Courier New", 9))
        self.watermark.setStyleSheet("color: #2e5411; background: transparent;")
        self.watermark.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignTop)
        self.watermark.setMaximumHeight(110)
        main_layout.addWidget(self.watermark, alignment=QtCore.Qt.AlignmentFlag.AlignRight)

        # ══ File Controls
        main_layout.addSpacing(10)
        file_layout = QtWidgets.QHBoxLayout()
        label = QtWidgets.QLabel("Selected File:")
        label.setStyleSheet("color: #00BFFF; background: #030303;")
        file_layout.addWidget(label)

        self.file_entry = QtWidgets.QLineEdit()
        self.file_entry.setMinimumWidth(420)
        file_layout.addWidget(self.file_entry)

        browse_btn = QtWidgets.QPushButton("📁 Browse File")
        browse_btn.setStyleSheet("background: #242424; color: #00BFFF; font-weight: bold;")
        browse_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(browse_btn)

        main_layout.addLayout(file_layout)

        # ══ Action Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(12)
        check_btn = QtWidgets.QPushButton("🔍 Check Signature")
        check_btn.setStyleSheet("background: #242424; color: #00FF88; font-weight: bold;")
        check_btn.clicked.connect(self.check_signature)
        btn_layout.addWidget(check_btn)

        trust_btn = QtWidgets.QPushButton("⚖ Trust File")
        trust_btn.setStyleSheet("background: #242424; color: #33FF33; font-weight: bold;")
        trust_btn.clicked.connect(self.trust_file)
        btn_layout.addWidget(trust_btn)

        quarantine_btn = QtWidgets.QPushButton("⸸ Quarantine File")
        quarantine_btn.setStyleSheet("background: #242424; color: #FF5F5F; font-weight: bold;")
        quarantine_btn.clicked.connect(self.quarantine_file)
        btn_layout.addWidget(quarantine_btn)

        refresh_btn = QtWidgets.QPushButton("♻ Refresh Lists")
        refresh_btn.setStyleSheet("background: #242424; color: #FFCC00; font-weight: bold;")
        refresh_btn.clicked.connect(self.refresh_tables)
        btn_layout.addWidget(refresh_btn)

        main_layout.addLayout(btn_layout)

        # ══ Trusted Tree
        main_layout.addSpacing(12)
        trusted_label = QtWidgets.QLabel("🧬 Trusted Signatures:")
        trusted_label.setStyleSheet("color: #33FF33; background: #030303;")
        main_layout.addWidget(trusted_label)

        self.trusted_tree = QtWidgets.QListWidget()
        self.trusted_tree.setStyleSheet("background: #d9d9d9; color: #000000; font: 9pt 'Courier New';")
        self.trusted_tree.setMinimumHeight(80)
        main_layout.addWidget(self.trusted_tree)

        # ══ Blacklist Tree
        main_layout.addSpacing(8)
        blacklist_label = QtWidgets.QLabel("☣ Blacklisted Signatures:")
        blacklist_label.setStyleSheet("color: #FF4444; background: #030303;")
        main_layout.addWidget(blacklist_label)

        self.blacklist_tree = QtWidgets.QListWidget()
        self.blacklist_tree.setStyleSheet("background: #d9d9d9; color: #000000; font: 9pt 'Courier New';")
        self.blacklist_tree.setMinimumHeight(80)
        main_layout.addWidget(self.blacklist_tree)

        self.refresh_tables()
        glyph_log("trust_gain", "🧠 Security Center Initialized [PyQt6]", glyph="⚖")

    def browse_file(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select File")
        if file_path:
            self.file_entry.setText(file_path)
            glyph_log("signal", f"File selected: {file_path}", glyph="Ψ")

    def check_signature(self):
        file_path = self.file_entry.text()
        if not os.path.isfile(file_path):
            QtWidgets.QMessageBox.critical(self, "Error", "Invalid file selected.")
            glyph_log("anomaly", f"Invalid path attempted: {file_path}", glyph="☣")
            return
        result = self.sentinel.check_file_signature(file_path)
        msg = (
            f"Trusted: {len(result['trusted'])}\n"
            f"Blacklisted: {len(result['blacklisted'])}\n"
            f"Status: {result['status']}"
        )
        QtWidgets.QMessageBox.information(self, "Scan Result", msg)
        glyph_log("bayesian", f"Scan ⧊ → {msg.replace(chr(10), ' | ')}", glyph="⧊")

    def trust_file(self):
        file_path = self.file_entry.text()
        if os.path.isfile(file_path):
            self.sentinel.update_signature_trust(file_path, good=True)
            self.refresh_tables()
            glyph_log("trust_gain", f"🧠 Trusted file: {file_path}", glyph="⚖")

    def quarantine_file(self):
        file_path = self.file_entry.text()
        if os.path.isfile(file_path):
            self.sentinel.update_signature_trust(file_path, good=False)
            self.refresh_tables()
            glyph_log("trust_loss", f"☣ Quarantined file: {file_path}", glyph="⸸")

    def refresh_tables(self):
        self.trusted_tree.clear()
        self.blacklist_tree.clear()

        sig_checker = getattr(self.sentinel, "signature_checker", None)
        trusted = []
        blacklist = []
        if sig_checker:
            t = getattr(sig_checker, "trusted", [])
            trusted = t() if callable(t) else (t if t is not None else [])
            b = getattr(sig_checker, "blacklist", [])
            blacklist = b() if callable(b) else (b if b is not None else [])

        for h in trusted:
            self.trusted_tree.addItem(str(h))
        for h in blacklist:
            self.blacklist_tree.addItem(str(h))

        glyph_log("adaptive", "♻ Signature tables refreshed", glyph="♻")
