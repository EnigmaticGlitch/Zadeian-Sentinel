# ══════════════════════════════════════════════════════════════════════════════
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌞ ZADEIAN-RHEA Sentinel v4.5                                            ║
# ║ ⌞ File: /rhea_ucm/utils/symbolic_memory_cache.py                        ║
# ║ ⌞ Tier: Sovereign · Glyphset: 🧐♗∆Ψ                                      ║
# ║ ⌞ Description: Symbolic Working Memory for Trust, Entropy, and Pattern  ║
# ╚════════════════════════════════════════════════════

import os
import sys
import time
import hashlib
import random
from typing import Union
from collections import deque
from rhea_ucm.utils.core.moniker_signatures import glyph_log # type: ignore

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class SymbolicMemoryCache:
    def __init__(self, maxlen=256):
        self.cache = deque(maxlen=maxlen)
        self.symbolic_map = {}

    def _generate_hash(self, entry):
        base = str(entry).encode('utf-8')
        return hashlib.sha256(base).hexdigest()

    def store(self, score: Union[float, str], glyph: str = "Ψ"):
        timestamp = time.time()
        try:
            score = float(score)
        except Exception:
            score = 0.0

        entry = {
            "timestamp": timestamp,
            "score": round(score, 4),
            "glyph": glyph,
            "tag": self._generate_hash(f"{score}-{glyph}-{timestamp}")
        }
        self.cache.append(entry)
        self.symbolic_map[entry['tag']] = entry
        glyph_log("memory", f"🧐 Stored: {entry['score']} as [{entry['glyph']}] → {entry['tag'][:8]}…", glyph="♗")

    def recall_recent(self, n=5):
        return list(self.cache)[-n:]

    def recall_by_glyph(self, glyph):
        return [e for e in self.cache if e['glyph'] == glyph]

    def trust_weight(self):
        if not self.cache:
            return 0.0
        return round(sum(e['score'] for e in self.cache) / len(self.cache), 4)

    def retrieve(self, glyph=None, tag=None):
        if tag:
            return self.symbolic_map.get(tag)
        elif glyph:
            results = self.recall_by_glyph(glyph)
            return results[-1] if results else None
        return None

    def clear(self):
        self.cache.clear()
        self.symbolic_map.clear()
        glyph_log("reset", "🧐 Symbolic Memory Cache Reset", glyph="∆")

# Optional self-test
if __name__ == "__main__":
    smc = SymbolicMemoryCache()
    for _ in range(10):
        smc.store(random.uniform(0.4, 1.0), glyph=random.choice(["Ψ", "∆", "Φ"]))
    print("Recent:", smc.recall_recent())
    print("Ψ Entries:", smc.recall_by_glyph("Ψ"))
    print("Trust Weight:", smc.trust_weight())
    print("Retrieve by glyph ∆:", smc.retrieve(glyph="∆"))