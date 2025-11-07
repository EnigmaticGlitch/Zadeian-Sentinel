# ══════════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v5.0 · Adaptive Behavioral Resilience Engine
# ⌞ File: /rhea_ucm/utils/adaptive_behavior_engine.py
# ⌞ Tier: Sovereign · Glyphset: ♻🧠∆Φ⚔️⧊
# ⌞ Description: Unified Entropy-Calibrated Recursive Behavioral and Trust Engine + Φ Prediction Loop
# ════════════════════════════════════════════════════════════════

import os
import sys
import math
import random
import hashlib
import logging
import time
from collections import deque, defaultdict
from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.symbolic_memory_cache import SymbolicMemoryCache
from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.logging_setup import setup_logger
from rhea_ucm.interpreter import RHEAInterpreter

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

GLYPH_WHITELIST = {"♻", "☯", "⌞", "⚛", "🧠", "♇", "䷸", "☣"}
TRUST_DECAY_RATE = 0.08
RESEAL_TRIGGER_THRESHOLD = 0.65

class AdaptiveBehaviorEngine:
    def __init__(self, log_dir="logs"):
        self.sys_constants = get_latest_system_constants()
        self.learning_rate = 1.0 / max(self.sys_constants["speed_of_light"], 1e-8)
        self.max_recursion = int(self.sys_constants["event_horizon"] * 0.9)
        self.logger = setup_logger("adaptive_behavior_engine", log_dir)
        self.memory_log = []
        self.entropy_log = []
        self.learning_rate = 0.05
        self.target_mean = 0.8
        self.hash_memory = {"md5": set(), "sha1": set(), "sha256": set()}
        self.qmf = QuantumMemoryFabric(emergency_wipe_callback=None)
        self.symbolic_cache = SymbolicMemoryCache()
        self.model = QuantumAdversarialBayesianTrust()
        self.trust_threshold = 0.75
        self.history = []
        self.glyph_history = []
        self.reseal_trigger_threshold = RESEAL_TRIGGER_THRESHOLD
        glyph_log("phase_lock", "Adaptive Behavioral Engine Initialized", glyph="♇")
        self.logger.info(get_footer())

    def estimate_trust(self, delta, glyph=None):
        try:
            if glyph:
                self.glyph_history.append(glyph)
            modulation = -delta + 0.9
            trust_score = max(min(modulation, 1.0), 0.0)
            self.history.append(trust_score)
            glyph_log("trust_estimate", f"Trust Estimated: {trust_score:.4f} (Δ={delta:.4f})", glyph="Φ")
            return trust_score
        except Exception as e:
            glyph_log("error", f"Trust estimation failed: {e}", glyph="☣")
            return 0.0

    def predict_phi(self, psi, delta):
        trust = self.history[-1] if self.history else 0.5
        phi_pred = psi + delta * math.sin(trust) - (delta ** 2)
        glyph_log("predict", f"Φ Prediction: {phi_pred:.4f} (Ψ={psi:.4f}, Δ={delta:.4f})", glyph="Φ")
        return phi_pred

    def evaluate_trust(self, t, t_osc):
        trust_score = self.model.compute_entropy_score(t, t_osc)
        self.history.append(trust_score)
        if trust_score > self.trust_threshold:
            glyph_log("trust_gain", f"Trust Reinforced: Score={trust_score:.4f}", glyph="⚔️")
        else:
            glyph_log("trust_drop", f"Entropy Deviation Detected: Score={trust_score:.4f}", glyph="ϕ")
        return trust_score

    def bayes(self, value, mu=0.5, sigma=0.15):
        z = (value - mu) / (sigma or 1e-6)
        likelihood = math.exp(-0.5 * z ** 2)
        try:
            encrypted, _ = self.qmf.encrypt_in_use(f"bayes,{value:.4f},{likelihood:.4f}".encode("utf-8"))
        except Exception as e:
            glyph_log("error", f"Bayesian encryption failed: {e}", glyph="☣")
        glyph_log("bayesian", f"Bayes Eval: {value:.4f} → {likelihood:.4f}", glyph="⧊")
        self.logger.info(f"Bayesian Evaluation: Input={value:.4f}, Likelihood={likelihood:.4f}")
        return likelihood

    def delta(self, new_value):
        delta_val = abs(new_value - self.memory_log[-1]) if self.memory_log else 0.0
        self.memory_log.append(new_value)
        self.entropy_log.append(delta_val)
        try:
            encrypted, _ = self.qmf.encrypt_in_use(f"entropy,{delta_val:.4f}".encode("utf-8"))
        except Exception as e:
            glyph_log("error", f"Entropy delta encryption failed: {e}", glyph="☣")
        glyph_log("entropy", f"Δ Entropy: {delta_val:.4f}", glyph="∆")
        self.logger.info(f"Entropy Delta: {delta_val:.4f}")
        return delta_val

    def regulate(self, value):
        adjusted = value + (self.target_mean - value) * 0.4
        glyph_log("regulation", f"Regulate: Raw={value:.4f} → Adjusted={adjusted:.4f}", glyph="⟳")
        self.logger.info(f"Regulation Applied: Raw={value:.4f}, Adjusted={adjusted:.4f}")
        return adjusted

    def emergent(self):
        window = self.memory_log[-5:] if len(self.memory_log) >= 5 else self.memory_log
        emergent_val = sum(window) / len(window) if window else 0.0
        try:
            encrypted, _ = self.qmf.encrypt_in_use(f"emergent,{emergent_val:.4f}".encode("utf-8"))
        except Exception as e:
            glyph_log("error", f"Emergent encryption failed: {e}", glyph="☣")
        glyph_log("emergent", f"🧠 Emergent Value={emergent_val:.4f}", glyph="🧠")
        self.logger.info(f"Emergence Computed: Value={emergent_val:.4f}")
        return emergent_val

    def adaptive_learning(self, score):
        error = self.target_mean - score
        self.learning_rate += 0.02 * error
        self.learning_rate = min(max(self.learning_rate, 0.01), 1.0)
        try:
            encrypted, _ = self.qmf.encrypt_in_use(f"learn,{self.learning_rate:.4f}".encode("utf-8"))
        except Exception as e:
            glyph_log("error", f"Learning rate encryption failed: {e}", glyph="☣")
        glyph_log("adaptive", f"Learn: ∆Rate={self.learning_rate:.4f}, Error={error:.4f}", glyph="♻")
        self.logger.info(f"Learning Updated: Rate={self.learning_rate:.4f}, Error={error:.4f}")

    def link_reflector(self, reflector):
        self.reflector = reflector

    def compute_hashes(self, data):
        if isinstance(data, str):
            data = data.encode('utf-8')
        hashes = {
            'md5': hashlib.md5(data).hexdigest(),
            'sha1': hashlib.sha1(data).hexdigest(),
            'sha256': hashlib.sha256(data).hexdigest()
        }
        for alg, val in hashes.items():
            self.hash_memory[alg].add(val)
        try:
            encrypted, _ = self.qmf.encrypt_in_use(f"hash,{hashes['sha256']}".encode("utf-8"))
        except Exception as e:
            glyph_log("error", f"Hash encryption failed: {e}", glyph="☣")
        glyph_log("signal", f"Hashes: MD5={hashes['md5'][:6]}…", glyph="Ψ")
        self.logger.info(f"Hashes Computed: MD5={hashes['md5']} SHA1={hashes['sha1']} SHA256={hashes['sha256']}")
        return hashes

    def get_trust_history(self):
        return self.history

class BehavioralMonitor:
    def __init__(self, log_dir):
        self.logger = setup_logger("behavioral", log_dir)
        self.action_log = defaultdict(deque)
        self.pattern_history = {}
        self.rhea = RHEAInterpreter(log_dir)
        self.engine = AdaptiveBehaviorEngine(log_dir)
        self.window_size = 60
        glyph_log("recursive", "Behavioral Monitor Initialized", glyph="⌬")
        self.logger.info(get_footer())

    def record_action(self, entity_id, action_type, src_ip=None, vpn_flag=False, sig_match=False):
        timestamp = time.time()
        self.action_log[entity_id].append((timestamp, action_type))
        log_msg = f"Action from {entity_id} | Action: {action_type}"
        if src_ip:
            log_msg += f" | IP: {src_ip} | VPN: {vpn_flag} | Signature: {sig_match}"
        glyph_log("signal", log_msg, glyph="Ψ")

    def prune_old(self, entity_id):
        now = time.time()
        self.action_log[entity_id] = deque(
            [(t, a) for (t, a) in self.action_log[entity_id] if now - t < self.window_size],
            maxlen=100
        )

    def analyze_patterns(self, entity_id):
        self.prune_old(entity_id)
        recent_actions = [a for (_, a) in self.action_log[entity_id]]
        if not recent_actions:
            return 0.0
        pattern_score = len(set(recent_actions)) / len(recent_actions)
        score = 1.0 - pattern_score
        glyph_log("adaptive", f"Pattern Score for {entity_id}: {score:.4f}", glyph="♻")
        return score

    def compute_behavioral_entropy(self, entity_id):
        self.prune_old(entity_id)
        counts = defaultdict(int)
        for _, action in self.action_log[entity_id]:
            counts[action] += 1
        total = sum(counts.values())
        if total == 0:
            return 0.0
        entropy = -sum((c / total) * math.log2(c / total) for c in counts.values())
        glyph_log("entropy", f"Entropy for {entity_id}: {entropy:.4f}", glyph="Δ")
        return entropy

    def behavioral_threat_index(self, entity_id):
        pattern_score = self.analyze_patterns(entity_id)
        entropy = self.compute_behavioral_entropy(entity_id)
        rhea_score = self.rhea.psi()
        combined = (pattern_score + entropy + rhea_score) / 3.0
        glyph_log("bayesian", f"Threat Index for {entity_id}: {combined:.4f}", glyph="⧊")
        return combined

    def log_behavioral_event(self, entity_id, action, meta={}):
        self.record_action(
            entity_id,
            action,
            src_ip=meta.get("src"),
            vpn_flag=meta.get("vpn", False),
            sig_match=meta.get("match", False)
        )

class HeuristicScanner:
    def __init__(self):
        self.entity_scores = {}

    def scan_entity(self, entity_id, signal_entropy, delta, glyph):
        score = self.entity_scores.get(entity_id, 0.5)
        if glyph in GLYPH_WHITELIST:
            score += 0.05
        else:
            score -= TRUST_DECAY_RATE * delta
        score = min(max(score, 0.0), 1.0)
        self.entity_scores[entity_id] = score
        glyph_log("trust_gain" if score >= 0.5 else "trust_loss", f"Entity {entity_id} trust score: {score:.4f}")
        return score

    def get_trust(self, entity_id):
        return self.entity_scores.get(entity_id, 0.0)