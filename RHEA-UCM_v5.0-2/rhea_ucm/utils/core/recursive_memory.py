# ╔══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Recursive Memory Vector Engine
# ⌬ File: /rhea_ucm/utils/core/recursive_memory.py
# ⌬ Tier: Sovereign · Glyphset: ♻🧠ΔΦ⸸
# ⌬ Description: Hierarchical Recursive Memory Adaptation + Trust/Energy Reinforcement
# ═══════════════════════════════════════════════════════════════════════════════════════

import os
import sys
import numpy as np
import time
from collections import deque
from rhea_ucm.utils.core.entropy_analysis import estimate_entropy, analyze_pattern_stability
from rhea_ucm.utils.core.moniker_signatures import glyph_log

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class RecursiveMemory:
    def __init__(self, maxlen=512):
        self.memory = deque(maxlen=maxlen)
        self.entropy_trace = []
        self.trust_vector = []
        self.last_update_time = time.time()

    def store(self, signal):
        self.memory.append(signal)
        entropy = estimate_entropy(list(self.memory))
        self.entropy_trace.append(entropy)
        trust = self._calculate_trust(entropy)
        self.trust_vector.append(trust)

        glyph_log("mem_store", f"Ψ: {signal:.5f} | Entropy: {entropy:.4f} | Trust: {trust:.3f}", glyph="♻")
        return entropy, trust

    def _calculate_trust(self, entropy):
        # A synthetic trust function: optimal range assumed between 2.5 and 4.0
        if entropy > 4.0:
            return max(0.1, 5.0 - entropy)
        elif entropy < 2.5:
            return max(0.1, entropy / 2.5)
        else:
            return 1.0 - abs(3.25 - entropy) / 1.75

    def recursive_update(self):
        pattern_score = analyze_pattern_stability(list(self.memory))
        average_trust = np.mean(self.trust_vector[-10:]) if self.trust_vector else 0.0
        glyph_log("recurse", f"Pattern score: {pattern_score:.4f}, Trust avg: {average_trust:.4f}", glyph="Δ")
        return pattern_score, average_trust

    def get_snapshot(self):
        return {
            "recent_signals": list(self.memory)[-10:],
            "entropy_vector": self.entropy_trace[-10:],
            "trust_vector": self.trust_vector[-10:]
        }

    def reset(self):
        self.memory.clear()
        self.entropy_trace.clear()
        self.trust_vector.clear()
        glyph_log("reset", "Recursive memory state reset", glyph="⸸")


# ══════════[ Exported Instance ]══════════
recursive_memory = RecursiveMemory()