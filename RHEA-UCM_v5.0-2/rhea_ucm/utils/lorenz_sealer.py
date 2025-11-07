# ══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Lorenz Sealer Chaos Engine
# ⌬ File: /rhea_ucm/utils/lorenz_sealer.py
# ⌬ Tier: Sovereign · Glyphset: Δ♇🧬🌀
# ⌬ Description: Lorenz Attractor-based Entropic Collapse Simulation & Vault Module
# ══════════════════════════════════════════════════════════════════════════════════════

import os
import sys
import numpy as np
from datetime import datetime
import hashlib

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ╔═════════════[ Deterministic Lorenz Fingerprint ]═════════════╗

def seed_to_xyz(seed, lower=-8.0, upper=8.0):
    """Convert a numeric seed or bytes to three Lorenz initial values (x0, y0, z0)."""
    if isinstance(seed, bytes):
        h = hashlib.sha256(seed).digest()
        vals = [int.from_bytes(h[i:i+8], 'big') / 2**64 for i in range(0, 24, 8)]
    elif isinstance(seed, (int, float)):
        hexed = hashlib.sha256(str(seed).encode()).hexdigest()
        vals = [
            float(int(hexed[0:16], 16)) / 2**64,
            float(int(hexed[16:32], 16)) / 2**64,
            float(int(hexed[32:48], 16)) / 2**64
        ]
    else:
        raise TypeError("Seed must be bytes, int, or float")
    return [lower + (upper - lower) * v for v in vals]

def lorenz_fp_fast(seed, steps=200, dt=0.01, sigma=10.0, rho=28.0, beta=8/3):
    """
    Fast, stateless, deterministic Lorenz fingerprint for real-time use.
    Pure Python, no scipy dependencies.
    """
    x, y, z = seed_to_xyz(seed)
    for _ in range(steps):
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z
        x += dx * dt
        y += dy * dt
        z += dz * dt
    return (x, y, z)

def lorenz_fp_slow(seed, steps=2000, dt=0.005, sigma=10.0, rho=28.0, beta=8/3):
    """
    High-fidelity Lorenz fingerprint for forensic/offline diagnostics.
    Uses numpy for compatibility (no scipy for real-time).
    """
    x, y, z = seed_to_xyz(seed)
    for _ in range(steps):
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z
        x += dx * dt
        y += dy * dt
        z += dz * dt
    return (x, y, z)

def lorenz_fingerprint(seed, high_precision=False):
    """
    Select fast or slow Lorenz fingerprint depending on context.
    Default is fast for real-time signal analytics.
    """
    if high_precision:
        return lorenz_fp_slow(seed)
    else:
        return lorenz_fp_fast(seed)

def lorenz_fingerprint_scalar(seed, high_precision=False):
    """Maps Lorenz fingerprint to a single float (for trust, anomaly, or overlay scoring)."""
    fp = lorenz_fingerprint(seed, high_precision=high_precision)
    return float(np.linalg.norm(fp))

# ╔═════════════[ Vault/Sealer Class ]═════════════╗

class LorenzSealer:
    """
    Simulates a chaotic entropy sealer using Lorenz attractor dynamics.
    Provides deterministic fingerprinting and entropy vaulting for trust analytics.
    """
    def __init__(self, sigma=10.0, rho=28.0, beta=8.0 / 3.0):
        self.params = (sigma, rho, beta)
        self.trust_vector = []
        self.entropy_log = []

    def fingerprint_from_entropy(self, entropy, high_precision=False):
        fp = lorenz_fingerprint(
            entropy,
            high_precision=high_precision
        )
        self.trust_vector.append(np.linalg.norm(fp))
        self.entropy_log.append(entropy)
        return fp

    def fingerprint_from_bytes(self, data, high_precision=False):
        fp = lorenz_fingerprint(
            data,
            high_precision=high_precision
        )
        self.trust_vector.append(np.linalg.norm(fp))
        self.entropy_log.append(float(np.mean([b for b in data])))
        return fp

    def generate_entropy_bytes(self, size=32):
        """Simulated chaotic entropy byte stream (fallback)."""
        return os.urandom(size)

    def get_entropy_stability(self):
        """Returns rolling mean of fingerprint norm."""
        if not self.trust_vector:
            return 0.95
        return float(np.mean(self.trust_vector[-25:]))

    def boot(self):
        """Randomizes with an entropy seed for test/demo."""
        entropy = np.random.uniform(2.0, 7.0)
        return self.fingerprint_from_entropy(entropy)

# ╔═════════════[ Stateless Convenience Export ]═════════════╗

def simulate_lorenz_collapse(entropy):
    """Stateless quick fingerprint for analytics/GUI."""
    return lorenz_fingerprint(entropy)

# ╔═════════════[ Metadata Declaration for Module ID ]═════════════╗

LorenzSealer.__module__ = "rhea_ucm.utils.lorenz_sealer"