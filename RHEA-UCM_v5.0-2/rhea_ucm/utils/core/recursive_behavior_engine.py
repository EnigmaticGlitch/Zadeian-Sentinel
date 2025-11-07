
# ╔══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v4.5 · Recursive Behavior Engine
# ⌬ File: /rhea_ucm/utils/core/recursive_behavior_engine.py
# ⌬ Tier: Sovereign · Glyphset: ♻⧊⚛⸸🧠
# ⌬ Description: Recursive Trust-Energy Dynamics Engine for Ψ-Φ Feedback Integration
# ═══════════════════════════════════════════════════════════════════════════════════════

import os
import sys
import math
import random
from collections import deque

from rhea_ucm.utils.core.moniker_signatures import glyph_log

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class RecursiveBehaviorEngine:
    def __init__(self, maxlen=150):
        self.trust_vector = deque(maxlen=maxlen)
        self.energy_feedback = deque(maxlen=maxlen)
        self.entropy_drift = deque(maxlen=maxlen)
        self.Ψ = deque(maxlen=maxlen)
        self.Φ = deque(maxlen=maxlen)
        self.t = 0

    def inject_signal(self, psi_value, phi_value):
        self.Ψ.append(psi_value)
        self.Φ.append(phi_value)
        trust = self.compute_recursive_trust(psi_value, phi_value)
        drift = self.compute_entropy_drift()
        feedback = self.generate_energy_feedback(trust, drift)

        self.trust_vector.append(trust)
        self.entropy_drift.append(drift)
        self.energy_feedback.append(feedback)

        glyph_log("recursive", f"t={self.t} Ψ={psi_value:.3f}, Φ={phi_value:.3f}, T={trust:.3f}, ΔS={drift:.3f}, ε={feedback:.3f}", glyph="⚛")
        self.t += 1

    def compute_recursive_trust(self, psi, phi):
        if len(self.trust_vector) < 3:
            return 0.5 + 0.1 * random.random()
        prev = list(self.trust_vector)[-3:]
        weight = sum(prev) / len(prev)
        diff = abs(psi - phi)
        trust = max(0.0, min(1.0, (1.0 - diff) * weight))
        return trust

    def compute_entropy_drift(self):
        if len(self.Ψ) < 2 or len(self.Φ) < 2:
            return 0.0
        delta_psi = abs(self.Ψ[-1] - self.Ψ[-2])
        delta_phi = abs(self.Φ[-1] - self.Φ[-2])
        drift = math.sqrt(delta_psi ** 2 + delta_phi ** 2)
        return drift

    def generate_energy_feedback(self, trust, drift):
        feedback = trust * math.exp(-drift)
        return feedback

    def get_trust_vector(self):
        return list(self.trust_vector)

    def get_energy_feedback(self):
        return list(self.energy_feedback)

    def get_entropy_drift(self):
        return list(self.entropy_drift)

    def reset(self):
        self.trust_vector.clear()
        self.energy_feedback.clear()
        self.entropy_drift.clear()
        self.Ψ.clear()
        self.Φ.clear()
        self.t = 0

# Global instance
recursive_behavior_engine = RecursiveBehaviorEngine()
