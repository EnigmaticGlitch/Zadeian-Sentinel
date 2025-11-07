# ╔══════════════════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · RTS Scan Settings (PyQt6 Edition)                         ⌬
# ⌬ File: gui/rts_settings_window.py                                                       ⌬
# ⌬ Description: PyQt6 RTS Scan Configuration                                              ⌬
# ╚══════════════════════════════════════════════════════════════════════════════════════════╝

import sys
import os
import json
from PyQt6 import QtWidgets, QtCore
from rhea_ucm.utils.real_time_loop import load_scan_config, CONFIG_PATH, get_monitor_instance
from rhea_ucm.utils.core.moniker_signatures import glyph_log

class RTSSettingsWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙ RTS Scan Settings")
        self.setStyleSheet("background: #181818; color: #33FF99;")
        self.setFixedSize(540, 420)

        config = load_scan_config()

        # Layout
        layout = QtWidgets.QVBoxLayout(self)
        header = QtWidgets.QLabel("🛠 Configure Scan Paths", self)
        header.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 18px; font-weight: bold; color: #33FF99;")
        layout.addWidget(header)

        form = QtWidgets.QFormLayout()
        form.setLabelAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(8)

        # Fields
        self.default_path_var = QtWidgets.QLineEdit(config.get("default_path", "C:\\"))
        self.include_paths_var = QtWidgets.QLineEdit(",".join(config.get("include_paths", [])))
        self.exclude_paths_var = QtWidgets.QLineEdit(",".join(config.get("exclude_paths", [])))
        self.include_ext_var = QtWidgets.QLineEdit(",".join(config.get("include_extensions", [])))
        self.exclude_ext_var = QtWidgets.QLineEdit(",".join(config.get("exclude_extensions", [])))

        form.addRow(self.styled_label("Default Path:"), self.default_path_var)
        form.addRow(self.styled_label("Included Paths (comma-separated):"), self.include_paths_var)
        form.addRow(self.styled_label("Excluded Paths (comma-separated):"), self.exclude_paths_var)
        form.addRow(self.styled_label("Included Extensions (comma-separated):"), self.include_ext_var)
        form.addRow(self.styled_label("Excluded Extensions (comma-separated):"), self.exclude_ext_var)

        layout.addLayout(form)
        layout.addStretch(1)

        # Button bar
        btn_bar = QtWidgets.QHBoxLayout()
        btn_bar.addStretch(1)
        apply_btn = QtWidgets.QPushButton("✅ Apply")
        apply_btn.setStyleSheet("background: #222; color: #33FF99; font-weight: bold; padding: 4px 16px;")
        apply_btn.clicked.connect(self.save_config)
        btn_bar.addWidget(apply_btn)

        close_btn = QtWidgets.QPushButton("✖ Close")
        close_btn.setStyleSheet("background: #222; color: #FF6666; font-weight: bold; padding: 4px 16px;")
        close_btn.clicked.connect(self.close)
        btn_bar.addWidget(close_btn)
        layout.addLayout(btn_bar)

    def styled_label(self, text):
        lbl = QtWidgets.QLabel(text)
        lbl.setStyleSheet("color: #66ffcc; font-size: 11pt;")
        return lbl

    def save_config(self):
        new_config = {
            "default_path": self.default_path_var.text().strip(),
            "include_paths": [s.strip() for s in self.include_paths_var.text().split(",") if s.strip()],
            "exclude_paths": [s.strip() for s in self.exclude_paths_var.text().split(",") if s.strip()],
            "include_extensions": [s.strip() for s in self.include_ext_var.text().split(",") if s.strip()],
            "exclude_extensions": [s.strip() for s in self.exclude_ext_var.text().split(",") if s.strip()],
        }
        try:
            os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(new_config, f, indent=2)
            glyph_log("config", "RTS Scan configuration updated", glyph="⚙")
            get_monitor_instance().scan_config = load_scan_config()
        except Exception as e:
            glyph_log("error", f"Failed to write scan config: {e}", glyph="☣")
        self.accept()

def launch_rts_settings(parent=None):
    dialog = RTSSettingsWindow(parent)
    dialog.exec()

# Optional: For standalone testing
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    launch_rts_settings()
    sys.exit(0)