# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v4.5                                               ║
# ║ ⌬ File: /rhea_ucm/utils/enclave_selector.py                                ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧠⸸ΨΦΔ                                       ║
# ║ ⌬ Description: Selector for Entropy-Tuned Enclave Modules                  ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import random
from rhea_ucm.utils.secure_enclave import QuantumSafeEnclave
from rhea_ucm.utils.lorenz_sealer import LorenzSealer

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Available enclave types
ENCLAVES = {
    "secure": QuantumSafeEnclave,
    "quantum": QuantumSafeEnclave,
    "lorenz": LorenzSealer
}

def enclave(mode="auto"):
    """
    Select and return an appropriate enclave instance based on mode.

    Modes:
        - 'auto': Weighted selection based on entropy
        - 'secure': Force QuantumSafeEnclave
        - 'quantum': Force QuantumSafeEnclave
        - 'lorenz': Force LorenzSealer
    """
    if mode == "auto":
        weights = {
            "secure": random.uniform(0.2, 0.4),
            "quantum": random.uniform(0.4, 0.6),
            "lorenz": random.uniform(0.1, 0.3),
        }
        selected = max(weights, key=weights.get)
    else:
        selected = mode.lower()

    enclave_class = ENCLAVES.get(selected)
    if not enclave_class:
        raise ValueError(f"Unknown enclave type: {selected}")

    instance = enclave_class()
    if hasattr(instance, "boot"):
        instance.boot()
    return instance