# ╔══════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                                        ║
# ║ ⌬ File: /rhea_ucm/utils/oscillatory_fingerprint_monitor.py                          ║
# ║ ⌬ Tier: Sovereign · Glyphset: ΨΦΔ♻🧠𝒶                                                ║
# ║ ⌬ Description: Real-Time Oscillatory Entropy Fingerprint & Trust Profiling Engine   ║
# ╚══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import time
import math
import random

from rhea_ucm.utils.memory_manager import memory_buffer, entropy_tracker
from rhea_ucm.utils.core.moniker_signatures import glyph_log

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class OscillatoryFingerprintMonitor:
    def __init__(self):
        self.t = 0
        self.t_osc = 0
        self.psi_values = []
        self.delta_values = []
        self.phi_values = []
        self.a_values = []
        self.health_scores = []
        self.active = False

    def compute_signal_a(self, t, t_peak=100):
        α = 1.2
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
            term6 = δ * math.exp(-λ * t) * math.sin(ω * (t - self.t_osc))
            return term1 + term2 + term3 + term4 + term5 + term6
        except Exception as e:
            glyph_log("error", f"𝒶(t) computation error: {e}", glyph="☣")
            return 0.0

    def generate_signals(self):
        self.t += 1
        a_t = self.compute_signal_a(self.t)

        psi = 0.5 + 0.5 * math.sin(a_t)
        delta = abs(random.gauss(0.25, 0.1))
        phi = 0.5 + 0.5 * math.sin(a_t + 1.5)

        memory_buffer.append(delta)
        health_score = 1.0 - abs(delta - 0.3)

        self.psi_values.append(psi)
        self.delta_values.append(delta)
        self.phi_values.append(phi)
        self.a_values.append(a_t)
        self.health_scores.append(health_score)

        glyph_log("entropy", f"Δ Entropy Update → {delta:.4f}", glyph="Δ")
        glyph_log("adaptive", f"🧠 Health Score: {health_score:.4f}", glyph="🧠")
        glyph_log("signal", f"𝒶(t) = {a_t:.5f} (Signal Driver)", glyph="𝒶")

    def start(self):
        self.active = True
        glyph_log("signal", "🌀 Real-Time Monitor Thread Started", glyph="Ψ")
        while self.active:
            self.generate_signals()
            time.sleep(1.0)

    def stop(self):
        self.active = False
        glyph_log("signal", "🛑 Real-Time Monitor Thread Stopped", glyph="Ψ")

# ══════════[ Exported Singleton ]══════════
monitor_instance = OscillatoryFingerprintMonitor()