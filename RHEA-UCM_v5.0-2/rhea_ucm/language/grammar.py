# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel Sovereign Core Patch · RHEA-UCM v5.0 Upgrade    ║
# ║ ⌬ Author: EnigmaticGlitch · © 2025 All Rights Reserved                  ║
# ║ ⌬ Description: Replaces v2.3.1 base modules with RHEA 4.5 symbol-core    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ========== /rhea_ucm/language/grammar.py ==========
class Grammar:
    @staticmethod
    def Psi(x):
        return x

    @staticmethod
    def Delta(x, entropy_factor=0.01):
        if isinstance(x, (int, float)):
            return x * (1 + entropy_factor)
        if isinstance(x, dict):
            return {k: Grammar.Delta(v, entropy_factor) for k, v in x.items()}
        return x

    @staticmethod
    def Recursion(x, depth=1):
        result = x
        for _ in range(depth):
            result = Grammar.Psi(result)
        return result

    @staticmethod
    def Equilibrium(x, y, balance=0.5):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
            return (x * balance) + (y * (1 - balance))
        return (x, y)


# ========== /rhea_ucm/language/taxonomy.py ==========
class Taxonomy:
    def __init__(self, domain, kingdom, class_, order, family, genus, species):
        self.domain = domain
        self.kingdom = kingdom
        self.class_ = class_
        self.order = order
        self.family = family
        self.genus = genus
        self.species = species

    def as_dict(self):
        return {
            "domain": self.domain,
            "kingdom": self.kingdom,
            "class": self.class_,
            "order": self.order,
            "family": self.family,
            "genus": self.genus,
            "species": self.species,
        }


# ========== /rhea_ucm/language/signal.py ==========
from datetime import datetime

class Signal:
    def __init__(self, taxonomy, payload, timestamp=None):
        self.taxonomy = taxonomy
        self.payload = payload
        self.timestamp = timestamp or datetime.utcnow()

    def as_dict(self):
        return {
            "taxonomy": self.taxonomy.as_dict(),
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat()
        }


# ========== PATCH: Zadeian-RHEA_Sentinel.py ==========
# 🔧 PATCH: Update version reference
# ⌬ Before: "Launching ZADEIAN-RHEA Sentinel v2.3.1"
# ⌬ After:  "Launching ZADEIAN-RHEA Sentinel v4.5"
# Line replacement needed:
#     glyph_log("phase_lock", f"🛡️ Launching ZADEIAN-RHEA Sentinel v2.3.1 ...")
# → glyph_log("phase_lock", f"🛡️ Launching ZADEIAN-RHEA Sentinel v4.5 ...")

# ========== NEXT: GUI glyph & entropy trace integration (Phase 2) ==========

