# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: /rhea_ucm/utils/graphing.py                                     ║
# ║ ⌬ Description: Entropy & Trust Diagnostic Graphing + Glyph Watermarks   ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import matplotlib
matplotlib.use("Agg")  # Ensure headless-safe rendering
import matplotlib.pyplot as plt
import logging
import warnings

from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.logging_setup import setup_logger

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

plt.rcParams['font.family'] = 'Segoe UI Emoji'

warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

class GraphingTools:
    def __init__(self, log_dir, max_points=300):
        self.logger = setup_logger("graphing", log_dir)
        self.graph_dir = os.path.abspath(os.path.join(log_dir, "..", "graphs"))
        os.makedirs(self.graph_dir, exist_ok=True)
        self.max_points = max_points

    def _downsample(self, arr, max_points=300):
        if arr is None:
            return []
        arr = list(arr)
        return arr[-max_points:]


    def _get_output_path(self, filename: str):
        return os.path.join(self.graph_dir, filename)

    def plot_entropy_trust(self, entropy_log, trust_log, output_file="entropy_trust_plot.png"):
        try:
            entropy_log = self._downsample(entropy_log)
            trust_log = self._downsample(trust_log)
            plt.figure(figsize=(10, 5))
            plt.plot(entropy_log, label="Δ Entropy", color="red", linestyle="--")
            plt.plot(trust_log, label="⚖ Trust", color="blue", linestyle="-")
            plt.title("Δ Entropy vs ⚖ Trust Levels")
            plt.xlabel("Timestep")
            plt.ylabel("Score")
            plt.grid(True)
            plt.legend()
            plt.text(0.98, 0.02, "🧠♇⸸", fontsize=12, ha="right", va="bottom",
                     transform=plt.gca().transAxes, alpha=0.5)
            plt.tight_layout()
            path = self._get_output_path(output_file)
            plt.savefig(path, bbox_inches="tight")
            plt.close()
            glyph_log("graph", f"Saved entropy/trust plot → {path}", glyph="Δ")
        except Exception as e:
            self.logger.error(f"Graphing error: {e}")

    def plot_entropy_threat(
        self,
        psi_values,
        delta_values,
        phi_values,
        health_scores,
        entropy_slope=None,
        entropy_accel=None,
        adaptive_thresh=None,
        alert_history=None,
        lorenz_fp_norm=None,
        output_file="rts_entropy_plot.png"
    ):
        try:
            # Downsample all arrays
            psi_values = self._downsample(psi_values)
            delta_values = self._downsample(delta_values)
            phi_values = self._downsample(phi_values)
            health_scores = self._downsample(health_scores)
            entropy_slope = self._downsample(entropy_slope) if entropy_slope else []
            entropy_accel = self._downsample(entropy_accel) if entropy_accel else []
            adaptive_thresh = self._downsample(adaptive_thresh) if adaptive_thresh else []
            alert_history = self._downsample(alert_history) if alert_history else []
            lorenz_fp_norm = self._downsample(lorenz_fp_norm) if lorenz_fp_norm else []

            n = len(psi_values)
            plt.figure(figsize=(16, 12))

            plt.subplot(3, 2, 1)
            plt.plot(psi_values, color="cyan", label="Ψ Signal")
            plt.title("Ψ Signal")
            plt.grid(True)
            plt.legend()

            plt.subplot(3, 2, 2)
            plt.plot(delta_values, color="orange", label="Δ Entropy Drift")
            if adaptive_thresh and len(adaptive_thresh) > 0:
                plt.plot(adaptive_thresh, color="black", linestyle="--", label="Adaptive Threshold")
                plt.legend()
                if alert_history:
                    for idx, alert in enumerate(alert_history):
                        if alert:
                            plt.axvline(idx, color="red", linestyle=":", alpha=0.2)
            plt.title("Δ Entropy Drift")
            plt.legend()
            plt.grid(True)

            plt.subplot(3, 2, 3)
            plt.plot(phi_values, color="purple", label="Φ Target")
            plt.title("Φ Target Adjustment")
            plt.legend()
            plt.grid(True)

            plt.subplot(3, 2, 4)
            plt.plot(health_scores, color="green", label="🧠 Health")
            plt.title("🧠 Health Score")
            plt.legend()
            plt.grid(True)

            if entropy_slope and len(entropy_slope) > 0:
                plt.subplot(3, 2, 5)
                plt.plot(entropy_slope, color="magenta", label="d/dt Entropy (Slope)")
                plt.title("Entropy Slope")
                plt.legend()
                plt.grid(True)

            if entropy_accel and len(entropy_accel) > 0:
                plt.subplot(3, 2, 6)
                plt.plot(entropy_accel, color="red", label="d²/dt² Entropy (Accel)")
                plt.title("Entropy Acceleration")
                plt.legend()
                plt.grid(True)

            # Optional: Lorenz FP Norm overlay
            if lorenz_fp_norm and len(lorenz_fp_norm) > 0:
                plt.subplot(3, 2, 4)
                plt.plot(lorenz_fp_norm, color="blue", linestyle="--", label="Lorenz FP Norm")
                plt.legend()

            plt.suptitle("RTS Signal + Entropy Diagnostics — ZADEIAN-RHEA v5.0", fontsize=16)
            plt.tight_layout(rect=[0, 0.03, 1, 0.97])
            path = self._get_output_path(output_file)
            plt.savefig(path, bbox_inches="tight")
            plt.close()
            glyph_log("graph", f"RTS entropy diagnostic plot saved → {path}", glyph="Ψ")
        except Exception as e:
            self.logger.error(f"RTS Graphing Error: {e}")

    def plot_network_activity(self, packet_data, output_file="network_activity_plot.png"):
        try:
            packet_data = self._downsample(packet_data)
            timestamps = list(range(len(packet_data)))
            matches = [1 if "⚠" in pkt else 0 for pkt in packet_data]
            vpns = [1 if "VPN: Yes" in pkt else 0 for pkt in packet_data]

            plt.figure(figsize=(10, 6))
            plt.plot(timestamps, matches, label="⚠ Signature Match", color="red", linestyle="--", marker="o")
            plt.plot(timestamps, vpns, label="🔐 VPN Traffic", color="blue", linestyle="-", marker="x")

            plt.title("Network Packet Signature & VPN Match")
            plt.xlabel("Packet Sequence")
            plt.ylabel("Binary Flag (1=True, 0=False)")
            plt.grid(True)
            plt.legend()
            plt.tight_layout()
            path = self._get_output_path(output_file)
            plt.savefig(path, bbox_inches="tight")
            plt.close()
            glyph_log("graph", f"Network activity plot saved → {path}", glyph="📡")
        except Exception as e:
            self.logger.error(f"Network activity plot error: {e}")

# ⌬ Compatibility shim for RTS legacy support
def plot_entropy_threat(
    psi_values,
    delta_values,
    phi_values,
    health_scores,
    entropy_slope=None,
    entropy_accel=None,
    adaptive_thresh=None,
    alert_history=None,
    lorenz_fp_norm=None,
    log_dir="logs/real_time"
):
    os.makedirs(log_dir, exist_ok=True)
    GraphingTools(log_dir).plot_entropy_threat(
        psi_values, delta_values, phi_values, health_scores,
        entropy_slope=entropy_slope,
        entropy_accel=entropy_accel,
        adaptive_thresh=adaptive_thresh,
        alert_history=alert_history,
        lorenz_fp_norm=lorenz_fp_norm
    )