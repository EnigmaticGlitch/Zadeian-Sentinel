# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: C:/Users/south/Documents/Theories/ZADEIAN_Sentinel_RHEA-UCM_v2.3║
# ║ ⌬     /rhea_ucm/utils/interpreter.py                                    ║
# ║ ⌬ Description: RHEA-UCM 4.5 Interpreter (Signal-Entropy-Adaptation Core)║
# ╚══════════════════════════════════════════════════════════════════════════╝

import sys
import os
import math
import torch
import hashlib
from rhea_ucm.utils.secure_enclave import QuantumSafeEnclave
from rhea_ucm.utils.logging_setup import setup_logger
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.memory_manager import MemoryManager

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class RHEAInterpreter:
    def __init__(self, log_dir="logs"):
        self.logger = setup_logger("interpreter", log_dir)
        self.entropy_log = []
        self.memory_log = []
        self.hash_library = {'md5': set(), 'sha1': set(), 'sha256': set()}
        self.learning_rate = 0.05
        self.target_mean = 0.8
        self.memory_manager = MemoryManager()  # ← NEW
        glyph_log("adaptive", "🧠 Interpreter Initialized", glyph="♇")
        self.logger.info("Interpreter Core Initialized")

    def psi(self):
        """Ψ Signal - Random pulse generator with quantum-safe secure store"""
        device = "cuda" if torch.cuda.is_available() else "cpu"
        pulse = torch.rand(1, device=device).item()
        self.logger.info(f"[Ψ] Pulse Generated: {pulse:.5f} on {device}")
        try:
            ref_key = self.memory_manager.secure_store(f"{pulse:.5f}".encode())
            self.logger.info(f"[Ψ] Encrypted & Stored → ref: {ref_key[:12]}...")
        except Exception as e:
            self.logger.error(f"[Ψ] Secure store failed: {e}")
        return pulse

    def bayes(self, value, mu=0.5, sigma=0.15):
        if sigma == 0:
            sigma = 1e-6
        z = (value - mu) / sigma
        likelihood = math.exp(-0.5 * z ** 2)
        self.logger.info(f"[Bayes] value={value:.5f}, mu={mu}, sigma={sigma}, likelihood={likelihood:.5f}")
        return likelihood

    def delta(self, new_value):
        delta_val = abs(new_value - self.memory_log[-1]) if self.memory_log else 0.0
        self.entropy_log.append(delta_val)
        self.memory_log.append(float(new_value))
        self.logger.info(f"[Δ] Entropy Change: {delta_val:.5f}")
        try:
            self.memory_manager.update_entropy(delta_val)  # ← NEW
        except Exception as e:
            self.logger.error(f"[Δ] Entropy update failed: {e}")
        return delta_val

    def reg(self, value):
        adjusted = value + (self.target_mean - value) * 0.4
        self.logger.info(f"[Reg] Raw={value:.5f}, Adjusted={adjusted:.5f}")
        return adjusted

    def compute_hashes(self, content):
        if isinstance(content, str):
            content = content.encode("utf-8")
        hashes = {
            "md5": hashlib.md5(content).hexdigest(),
            "sha1": hashlib.sha1(content).hexdigest(),
            "sha256": hashlib.sha256(content).hexdigest()
        }
        self.logger.info(f"[Hashes] {hashes}")
        return hashes

    def adaptive_learning(self, score, glyph=None, trust_override=None):
        if trust_override is not None:
            score = 0.5 * score + 0.5 * trust_override

        error = self.target_mean - score
        self.learning_rate += 0.02 * error
        self.learning_rate = max(0.01, min(self.learning_rate, 1.0))

        self.logger.info(f"[Learning Rate] Updated: {self.learning_rate:.5f} (error={error:.5f})")
        if glyph:
            self.logger.info(f"[Glyph Mod] Adjusted by: {glyph}")

        # Feedback loop: update internal Ψ and modulate a(t)
        t = time.time() % 100  # use local time as proxy for cycle phase
        self.current_psi = self.generate_next_psi(t)
        if hasattr(self, "last_a_signal"):
            self.current_a = self.modulate_a_signal(self.last_a_signal)
        else:
            self.current_a = 0.0

    def generate_next_psi(self, t):
        # Ψₙ₊₁ driven by dynamic learning rate
        modulation = self.learning_rate * math.sin(t * self.learning_rate)
        psi = 0.5 + 0.5 * modulation
        self.logger.info(f"[Ψₙ₊₁] Generated Ψ={psi:.5f} with LR={self.learning_rate:.5f}")
        return psi

    def modulate_a_signal(self, a_t):
        # Modulate a(t) output by learning rate
        adjusted = a_t * (0.8 + 0.4 * self.learning_rate)
        self.last_a_signal = a_t
        self.logger.info(f"[𝒶(t)] Modulated → {adjusted:.5f} (LR={self.learning_rate:.5f})")
        return adjusted

    def emergent_behavior(self):
        if not self.memory_log:
            return 0.0
        window = self.memory_log[-5:] if len(self.memory_log) >= 5 else self.memory_log
        emergent_val = sum(window) / len(window)
        self.logger.info(f"[Emergence] Last 5 Avg: {emergent_val:.5f}")
        return emergent_val

    def emergent_structure(self):
        if not self.memory_log:
            return 0.0
        recent = self.memory_log[-5:]
        average = sum(recent) / len(recent)
        self.logger.info(f"[Structure] Memory Score: {average:.5f}")
        return average