# ════════════════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v5.0 · Secure Adaptive Buffer + Passive Entropy Logger
# ⌞ File: /rhea_ucm/utils/memory_manager.py
# ⌞ Tier: Sovereign · Glyphset: ♻🧠∆Φ⭸
# ⌞ Description: Quantum-Safe Entropy-Aware Secure Memory Buffer + Entropy Tracker
# ════════════════════════════════════════════════════════════════════════════════

import os
import sys
import math
import time
import random
import hashlib
from collections import deque
from Crypto.Cipher import AES
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.symbolic_memory_cache import SymbolicMemoryCache
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# --- Adaptive parameters based on system relativity ---
sys_constants = get_latest_system_constants()
ram_gb = sys_constants.get('ram_gb', 8)
cpu_cores = sys_constants.get('cpu_cores', 4)
speed_of_light = sys_constants.get('speed_of_light', 1e7)
event_horizon = sys_constants.get('event_horizon', 500)

# Adaptive sizes
ADAPTIVE_MAXLEN = min(4096, 1024 + int(128 * ram_gb) + 64 * cpu_cores)
ADAPTIVE_LOGLEN = min(400, 100 + int(16 * ram_gb) + int(speed_of_light // 2e6))
ADAPTIVE_FLUSH_LIMIT = int(0.88 * ADAPTIVE_MAXLEN)
ADAPTIVE_ENTROPY_THRESHOLD = 0.004 if ram_gb < 4 else 0.002
ADAPTIVE_GRADIENT_THRESHOLD = 0.15 if cpu_cores < 8 else 0.22
ADAPTIVE_SYNTHETIC_UPPER = 0.95 if ram_gb > 6 else 0.70

class MemoryBuffer:
    def __init__(self, maxlen=ADAPTIVE_MAXLEN):
        self.buffer = deque(maxlen=maxlen)
        self.entropy_vector = []
        self.gradient_vector = []

    def append(self, value):
        if isinstance(value, bytes):
            try:
                value = float(value.decode().strip())
            except Exception as e:
                print(f"[MemoryBuffer] ✗ Cannot decode byte input: {e}")
                return
        self.buffer.append(value)
        entropy = self._calculate_entropy(bins=32)
        self.entropy_vector.append(entropy)
        if len(self.entropy_vector) > 1:
            grad = abs(self.entropy_vector[-1] - self.entropy_vector[-2])
            self.gradient_vector.append(grad)
            glyph_log("gradient", f"Entropy Gradient ε(t) = {grad:.5f}", glyph="∆")
        self._adaptive_flush_policy()

    def average(self):
        return sum(self.buffer) / len(self.buffer) if self.buffer else 0.0

    def _calculate_entropy(self, bins=32):
        if not self.buffer:
            return 0.0
        data = list(self.buffer)
        min_val, max_val = min(data), max(data)
        if max_val == min_val:
            return 0.0
        step = (max_val - min_val) / bins
        histogram = [0] * bins
        for val in data:
            idx = min(int((val - min_val) / step), bins - 1)
            histogram[idx] += 1
        total = len(data)
        probs = [count / total for count in histogram if count > 0]
        return -sum(p * math.log2(p) for p in probs)

    def entropy(self):
        return self.entropy_vector[-1] if self.entropy_vector else 0.0

    def entropy_gradient(self):
        return self.gradient_vector[-1] if self.gradient_vector else 0.0

    def get_recent_vector(self):
        return list(self.buffer)

    def reset(self):
        self.buffer.clear()
        self.entropy_vector.clear()
        self.gradient_vector.clear()

    def _adaptive_flush_policy(self):
        # Flush policy: flush or snapshot if buffer is almost full (prevents memory leaks on large/slow systems)
        if len(self.buffer) > ADAPTIVE_FLUSH_LIMIT:
            glyph_log("flush", f"[MemoryBuffer] Adaptive flush: {len(self.buffer)}/{self.buffer.maxlen}", glyph="♻")
            # Optionally, snapshot/summarize to disk here, or just clear old
            # For now, only drop oldest entries as per deque default

class EntropyTracker:
    def __init__(self, loglen=ADAPTIVE_LOGLEN):
        self.entropy_log = deque(maxlen=loglen)
        self.hash_log = deque(maxlen=loglen)

    def update(self, value):
        if value > 0:
            self.entropy_log.append(value)
            entropy_hash = hashlib.sha256(str(value).encode()).hexdigest()
            self.hash_log.append(entropy_hash)
            glyph_log("hash", f"EntropyHash ⛓ {entropy_hash[:8]}...", glyph="⛓")

    def get_entropy_log(self):
        return list(self.entropy_log)

    def get_hash_log(self):
        return list(self.hash_log)

    def reset(self):
        self.entropy_log.clear()
        self.hash_log.clear()

class MemoryManager:
    def __init__(self):
        self.buffer = MemoryBuffer(maxlen=ADAPTIVE_MAXLEN)
        self.entropy = EntropyTracker(loglen=ADAPTIVE_LOGLEN)
        self.enclave = QuantumMemoryFabric(emergency_wipe_callback=self.emergency_wipe)
        self.benchmark_log = []
        self.idle_fallback_enabled = True
        # Store thresholds for reference
        self.entropy_threshold = ADAPTIVE_ENTROPY_THRESHOLD
        self.gradient_threshold = ADAPTIVE_GRADIENT_THRESHOLD
        self.synthetic_upper = ADAPTIVE_SYNTHETIC_UPPER
        self.flush_limit = ADAPTIVE_FLUSH_LIMIT

    def emergency_wipe(self, reason="Unknown"):
        print(f"[MemoryManager] 🚨 Emergency Wipe Triggered — {reason}")
        self.buffer.reset()
        self.entropy.reset()
        self.enclave.rotate_keys()
        glyph_log("wipe", f"Entropy wipe + rekey issued: {reason}", glyph="⬸")

    def update_entropy(self, new_val):
        self.entropy.update(new_val)

    def secure_store(self, signal_value):
        start = time.perf_counter()
        try:
            if isinstance(signal_value, bytes):
                try:
                    signal_value = float(signal_value.decode().strip())
                except Exception as e:
                    print(f"[MemoryManager] ✗ Cannot decode byte input: {e}")
                    return

            self.buffer.append(signal_value)
            self.entropy.update(self.buffer.entropy())

            packed_data = bytes(f"{signal_value:.5f}", encoding="utf-8")
            encrypted, ref_key = self.enclave.encrypt_in_use(packed_data)

            if not isinstance(encrypted, bytes):
                raise ValueError("Encryption output must be bytes")

            digest = hashlib.sha256(encrypted).hexdigest()
            glyph_log("memory", f"🧠 Encrypted in-use & stored → {digest[:8]}...", glyph="🧬")
            print(f"[MemoryManager] Securely stored Ψ: {signal_value:.5f} → ⛓ {digest[:12]}...")

            if len(encrypted) < 32:
                glyph_log("encrypt", "⚠ AES encryption payload is unusually small", glyph="⚠")

        except Exception as e:
            print(f"[MemoryManager] Secure store error: {e}")
        finally:
            elapsed = (time.perf_counter() - start) * 1000
            self.benchmark_log.append(elapsed)
            print(f"[MemoryManager] ⏱ Secure store time: {elapsed:.3f} ms")

    def get_avg_store_time(self):
        return sum(self.benchmark_log) / len(self.benchmark_log) if self.benchmark_log else 0.0

    def self_oscillate(self, threshold=None):
        # Use adaptive entropy threshold if not explicitly provided
        if threshold is None:
            threshold = self.entropy_threshold
        if self.idle_fallback_enabled and self.buffer.entropy() < threshold:
            synthetic = random.uniform(0.25, self.synthetic_upper)
            glyph_log("injection", f"🧩 Synthetic Ψ Injected: {synthetic:.5f}", glyph="🧩", color="#FF69B4")
            print(f"[MemoryManager] ⚠ Low entropy detected. Injecting synthetic Ψ: {synthetic:.5f}")
            self.secure_store(synthetic)

    def symbolic_reseal_feedback(self, glyph, trust_score):
        if not glyph or not isinstance(glyph, str):
            return

        glyph = glyph.strip()

        if glyph == "☣":
            self.emergency_wipe(reason=f"Glyph {glyph} triggered reseal")

        elif glyph == "∆" and self.buffer.entropy_gradient() > self.gradient_threshold:
            glyph_log("rekey", f"∆ Entropy gradient exceeded threshold → Resealing", glyph="∆")
            self.enclave.rotate_keys()

        elif glyph == "✫" and trust_score > 0.9:
            glyph_log("trust_gain", f"✫ High trust state stabilized at {trust_score:.4f}", glyph="✫")

        elif glyph == "⧒" and trust_score < 0.45:
            glyph_log("rekey", f"⧒ Bayesian glyph triggered reseal at trust={trust_score:.4f}", glyph="⬸")
            self.enclave.rotate_keys()
            try:
                SymbolicMemoryCache().store("auto_reseal_trigger", glyph)
            except Exception as e:
                glyph_log("error", f"⚠ Symbolic reseal cache error: {e}", glyph="☣")

memory_manager = MemoryManager()