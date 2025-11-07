# ╔══════════════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v4.5 · Fingerprint Oscillator Core Engine                      ⌬
# ⌬ File: /rhea_ucm/utils/core/fingerprint_oscillator.py                                 ⌬
# ⌬ Tier: Sovereign · Glyphset: 🧬✫⧊☣Δ                                                   ⌬
# ⌬ Description: Phase-driven entropy fingerprint generator + trust-resonant modulator   ⌬
# ═══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import numpy as np
import math
import time

# Constants for phase behavior scaling
PHASE_SCALE = 0.15
TRUST_WEIGHT = 0.5
ENTROPY_WEIGHT = 0.35
TIME_DECAY_MOD = 0.01

def compute_fingerprint_vector(psi, delta, phi, trust=0.75, entropy=0.0, t=None):
    """
    Generate a dynamic fingerprint vector based on signal phase state and trust entropy coupling.
    :param psi: Ψ signal (float)
    :param delta: Δ entropy signal (float)
    :param phi: Φ phase target adjustment (float)
    :param trust: Trust score [0.0 - 1.0]
    :param entropy: Current entropy delta
    :param t: Optional time override (in seconds)
    :return: fingerprint_vector (float), glyph_label (str)
    """
    t = t or time.time()
    fingerprint = (
        math.sin(psi + PHASE_SCALE * t) * 0.33 +
        math.cos(delta - PHASE_SCALE * t * 0.9) * 0.27 +
        math.sin(phi * 2.5 + np.pi / 4) * 0.21 +
        TRUST_WEIGHT * (trust - 0.5) +
        ENTROPY_WEIGHT * (0.5 - entropy)
    )

    # Normalize between -1.0 and +1.0
    fingerprint = max(min(fingerprint, 1.0), -1.0)

    # Determine glyph based on signal signature
    glyph = "🧬"
    if abs(fingerprint) < 0.15:
        glyph = "✫"  # Stable
    elif 0.15 <= abs(fingerprint) < 0.4:
        glyph = "Δ"  # Moderate variation
    elif 0.4 <= abs(fingerprint) < 0.65:
        glyph = "⧊"  # Signal disturbance
    else:
        glyph = "☣"  # Entropic chaos

    return fingerprint, glyph