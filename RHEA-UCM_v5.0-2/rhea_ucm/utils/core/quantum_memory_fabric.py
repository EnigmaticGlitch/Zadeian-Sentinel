# ╔══════════════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Quantum Memory Fabric Core
# ⌬ File: /rhea_ucm/utils/core/quantum_memory_fabric.py
# ⌬ Tier: Sovereign · Glyphset: ⚛Δ🧠⸸
# ⌬ Description: Secure AES + Lorenz-Based In-Use Entropy Protection Fabric
# ═══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import hashlib
import time
import secrets
from datetime import datetime
from Crypto.Cipher import AES
from rhea_ucm.utils.lorenz_sealer import LorenzSealer
from rhea_ucm.utils.core.moniker_signatures import glyph_log

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class QuantumMemoryFabric:
    def __init__(self, emergency_wipe_callback=None):
        glyph_log("debug", f"QuantumMemoryFabric loaded from: {__file__}", glyph="🔍")
        self.sealer = LorenzSealer()
        self.wipe_callback = emergency_wipe_callback
        self.entropy_window = []
        self._security_params = {
            'key_rotation_interval': 300,
            'entropy_threshold': 0.85
        }
        self.shared_key = self._generate_chaotic_key()
        self.last_rotation = time.time()
        self.nonce = secrets.token_bytes(16)
        self.memory = {}

    def update_entropy(self, new_val: float):
        self.entropy_window.append(new_val)
        if len(self.entropy_window) > 30:
            self.entropy_window.pop(0)
        self._check_entropy_drift()

    def _check_entropy_drift(self):
        if len(self.entropy_window) < 5:
            return
        drift = sum(abs(self.entropy_window[-1] - v) for v in self.entropy_window[-5:]) / 5
        if drift > 1.5:
            self.rotate_keys()
            glyph_log("entropy", f"Entropy drift={drift:.3f} → Triggered AES rekey.", glyph="♻")

    def _create_cipher(self, key, nonce):
        return AES.new(key[:32], AES.MODE_EAX, nonce=nonce)

    def encrypt(self, data: bytes) -> bytes:
        try:
            start = time.perf_counter()
            self._check_rotation_needed()
            key = self._generate_chaotic_key()
            cipher = self._create_cipher(key, self.nonce)
            ciphertext, tag = cipher.encrypt_and_digest(data)
            duration = (time.perf_counter() - start) * 1000
            glyph_log("signal", f"Encrypted: {data[:12]}... | {duration:.2f}ms", glyph="🔐")
            return cipher.nonce + tag + ciphertext
        except Exception as e:
            glyph_log("error", f"Encryption failed: {e}", glyph="☣")
            return b""

    def decrypt(self, payload: bytes) -> bytes:
        try:
            if len(payload) < 48:
                raise ValueError("Invalid payload length")
            self._check_rotation_needed()
            nonce = payload[:16]
            tag = payload[16:32]
            ciphertext = payload[32:]
            key = self._generate_chaotic_key()
            cipher = self._create_cipher(key, nonce)
            result = cipher.decrypt_and_verify(ciphertext, tag)
            glyph_log("signal", f"Decrypted: {result[:12]}... | {len(result)} bytes", glyph="🔓")
            return result
        except Exception as e:
            glyph_log("error", f"Decryption failed: {e}", glyph="☣")
            return b""

    def encrypt_in_use(self, data: bytes) -> tuple[bytes, bytes]:
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("encrypt_in_use expects bytes")

        ref_key = hashlib.sha3_256(data + self.nonce).hexdigest()
        cipher = AES.new(self.shared_key, AES.MODE_EAX, nonce=self.nonce)
        ciphertext, tag = cipher.encrypt_and_digest(data)

        self.memory[ref_key] = {
            "nonce": self.nonce,
            "ciphertext": ciphertext,
            "tag": tag
        }

        glyph_log("memory", f"🧠 Encrypted in-use & stored → {ref_key[:8]}...", glyph="🦬")
        return ciphertext, ref_key.encode()

    def decrypt_in_use(self, ref_key_bytes: bytes) -> bytes:
        try:
            ref_key = ref_key_bytes.decode()
            record = self.memory.get(ref_key)
            if not record or not all(k in record for k in ("nonce", "ciphertext", "tag")):
                raise ValueError("Missing or invalid record")

            cipher = AES.new(self.shared_key, AES.MODE_EAX, nonce=record["nonce"])
            decrypted = cipher.decrypt_and_verify(record["ciphertext"], record["tag"])
            return decrypted
        except Exception as e:
            glyph_log("error", f"Decryption failed: {e}", glyph="☣")
            return b""

    def _generate_chaotic_key(self, size=32) -> bytes:
        stability = self.sealer.get_entropy_stability()
        if stability < self._security_params['entropy_threshold']:
            if self.wipe_callback:
                self.wipe_callback(reason=f"Entropy collapse detected: {stability:.2f}")
        chaotic_noise = self.sealer.generate_entropy_bytes(size)
        return hashlib.shake_256(chaotic_noise).digest(size)

    def _check_rotation_needed(self):
        if (time.time() - self.last_rotation) > self._security_params['key_rotation_interval']:
            self.rotate_keys()

    def rotate_keys(self):
        self.shared_key = self._generate_chaotic_key()
        self.sealer.boot()
        self.last_rotation = time.time()
        glyph_log("entropy", "[♻] Rekeyed AES chaotic key due to policy or drift.", glyph="♻")