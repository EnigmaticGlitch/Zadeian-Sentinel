# ════════════════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v5.0 · AES-Lorenz Secure Memory Vault
# ⌞ File: /rhea_ucm/utils/secure_enclave.py
# ⌞ Tier: Sovereign · Glyphset: ♇🔐🧬
# ⌞ Description: Lorenz-AES Entropy-Modulated Enclave for Ψ Protection
# ════════════════════════════════════════════════════════════════════════════════

import os
import sys
import secrets
import hashlib
import threading
from datetime import datetime
from collections import defaultdict
from Crypto.Cipher import AES
from rhea_ucm.utils.lorenz_sealer import LorenzSealer
from rhea_ucm.utils.core.moniker_signatures import glyph_log

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class QuantumSafeEnclave:
    def __init__(self, entropy_threshold=0.85):
        self.entropy_threshold = entropy_threshold
        self.entropy_window = []
        self.memory = {}
        self.sealer = LorenzSealer()
        self._rekey()

    def _rekey(self):
        self.shared_key = self._generate_entropy_key()
        self.nonce = secrets.token_bytes(16)
        glyph_log("rekey", "[🔐] AES Lorenz enclave rekeyed", glyph="♻")

    def _generate_entropy_key(self, size=32):
        stability = self.sealer.get_entropy_stability()
        if stability < self.entropy_threshold:
            glyph_log("entropy", f"⚠ Low stability ({stability:.2f}) triggered rekey", glyph="☣")
        raw = self.sealer.generate_entropy_bytes(size)
        return hashlib.shake_256(raw).digest(size)

    def _cipher(self, key, nonce):
        return AES.new(key[:32], AES.MODE_EAX, nonce=nonce)

    def store(self, psi_data: bytes) -> str:
        key = self.shared_key
        cipher = self._cipher(key, self.nonce)
        ciphertext, tag = cipher.encrypt_and_digest(psi_data)
        final = self.nonce + tag + ciphertext
        ref_key = hashlib.sha256(final).hexdigest()
        self.memory[ref_key] = final
        glyph_log("store", f"Stored Ψ: ⛓ {ref_key[:10]}...", glyph="🧬")
        return ref_key

    def retrieve(self, ref_key: str) -> bytes:
        payload = self.memory.get(ref_key)
        if not payload or len(payload) < 48:
            return b''
        try:
            nonce = payload[:16]
            tag = payload[16:32]
            ciphertext = payload[32:]
            cipher = self._cipher(self.shared_key, nonce)
            return cipher.decrypt_and_verify(ciphertext, tag)
        except Exception as e:
            glyph_log("error", f"Secure retrieval failed: {e}", glyph="☣")
            return b''

    def update_entropy(self, value):
        self.entropy_window.append(value)
        if len(self.entropy_window) > 30:
            self.entropy_window.pop(0)
        self._check_entropy_drift()

    def _check_entropy_drift(self):
        if len(self.entropy_window) < 5:
            return
        drift = sum(abs(self.entropy_window[-1] - v) for v in self.entropy_window[-5:]) / 5
        if drift > 1.25:
            glyph_log("entropy", f"Drift ε={drift:.3f} → reseal", glyph="∆")
            self._rekey()

class SymbolicMemoryCache:
    def __init__(self):
        self._lock = threading.Lock()
        self._cache = defaultdict(list)

    def store(self, key, value):
        with self._lock:
            self._cache[key].append({
                "value": value,
                "timestamp": datetime.utcnow().isoformat()
            })

    def retrieve(self, key, recent=1):
        with self._lock:
            return self._cache[key][-recent:] if key in self._cache else []

    def dump_all(self):
        with self._lock:
            return dict(self._cache)

    def reset(self):
        with self._lock:
            self._cache.clear()