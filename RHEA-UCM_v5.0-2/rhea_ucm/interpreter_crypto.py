# ╔══════════════════════════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0 · AES + Entropy-Based Reseal Validator                                    ║
# ║ ⌬ File: /rhea_ucm/utils/interpreter_crypto.py                                                           ║
# ║ ⌬ Tier: Sovereign · Glyphset: ⚛🧬⧈                                                                       ║
# ║ ⌬ Description: AES-EAX + Lorenz Entropy Validator for Secure Memory Resealing                          ║
# ╚══════════════════════════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import hashlib
from Crypto.Cipher import AES
from rhea_ucm.utils.lorenz_sealer import LorenzSealer
from rhea_ucm.utils.core.moniker_signatures import glyph_log

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class AESResealValidator:
    def __init__(self):
        self.sealer = LorenzSealer()
        glyph_log("init", "AES Entropy Reseal Validator Initialized", glyph="⚛")

    def _derive_key(self, seed):
        entropy = self.sealer.generate_entropy_bytes(32)
        return hashlib.blake2s(seed + entropy).digest()

    def encrypt_payload(self, data: bytes, seed: bytes) -> tuple:
        key = self._derive_key(seed)
        cipher = AES.new(key, AES.MODE_EAX)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        return cipher.nonce + tag + ciphertext, key

    def decrypt_payload(self, encrypted: bytes, seed: bytes) -> bytes:
        if len(encrypted) < 48:
            raise ValueError("Encrypted payload too short")
        key = self._derive_key(seed)
        nonce = encrypted[:16]
        tag = encrypted[16:32]
        ciphertext = encrypted[32:]
        cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag)

    def validate_reseal(self, test_data: bytes = b"RESEAL-CHECK") -> bool:
        try:
            seed = hashlib.sha256(test_data).digest()
            encrypted, key_used = self.encrypt_payload(test_data, seed)
            decrypted = self.decrypt_payload(encrypted, seed)
            if decrypted == test_data:
                glyph_log("reseal", "✅ AES Reseal Validation Passed", glyph="⧈")
                return True
            else:
                glyph_log("reseal", "❌ AES Reseal Mismatch", glyph="☣")
                return False
        except Exception as e:
            glyph_log("reseal", f"❌ AES Reseal Error: {e}", glyph="☣")
            return False