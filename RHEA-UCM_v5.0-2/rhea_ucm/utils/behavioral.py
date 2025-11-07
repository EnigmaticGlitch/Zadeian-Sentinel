# ╔══════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v4.5                                                        ║
# ║ ⌬ File: /rhea_ucm/utils/behavioral.py                                                ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404                     ║
# ║ ⌬ Description: Behavioral Pattern Analysis and Entropy Scoring Core                  ║
# ╚══════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import time
import math
import logging
from collections import deque, defaultdict
from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.logging_setup import setup_logger

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class BehavioralMonitor:
    def __init__(self, log_dir):
        self.logger = setup_logger("behavioral", log_dir)
        self.action_log = defaultdict(lambda: deque(maxlen=300))
        self.pattern_history = {}
        self.rhea = RHEAInterpreter(log_dir)
        self.engine = AdaptiveBehaviorEngine(log_dir)
        self.window_size = 60
        self.weights = {"pattern": 0.3, "entropy": 0.4, "rhea": 0.3}  # Can be adjusted based on IDS/IPS policy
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
            maxlen=300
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

        weights = self.weights
        weighted_score = (
            weights["pattern"] * pattern_score +
            weights["entropy"] * entropy +
            weights["rhea"] * rhea_score
        )

        glyph_log(
            "bayesian",
            f"Threat Index for {entity_id}: {weighted_score:.4f} (Pattern={pattern_score:.4f}, Entropy={entropy:.4f}, RHEA={rhea_score:.4f})",
            glyph="⧊"
        )
        return weighted_score

    def log_behavioral_event(self, entity_id, action, meta={}):
        self.record_action(
            entity_id,
            action,
            src_ip=meta.get("src"),
            vpn_flag=meta.get("vpn", False),
            sig_match=meta.get("match", False)
        )
        glyph_log("event", f"Logged action [{action}] for entity {entity_id} with metadata: {meta}", glyph="🧠")
        self.logger.info(f"Behavioral event → {entity_id} :: {action} | META={meta}")


class HeuristicScanner:
    def __init__(self):
        self.entity_scores = defaultdict(lambda: 0.5)
        self.trust_decay_rate = 0.08
        self.whitelist = {"♻", "☯", "⌬", "⚛", "🧠", "♇", "䷘", "☣"}

    def scan_entity(self, entity_id, signal_entropy, delta, glyph):
        score = self.entity_scores[entity_id]

        if glyph in self.whitelist:
            score += 0.05
        else:
            score -= self.trust_decay_rate * delta

        score = max(0.0, min(score, 1.0))
        self.entity_scores[entity_id] = score

        glyph_log(
            "trust_gain" if score >= 0.5 else "trust_loss",
            f"Entity {entity_id} trust score: {score:.4f} | Δ={delta:.4f} | Glyph={glyph}",
            glyph=glyph
        )
        return score

    def get_trust(self, entity_id):
        return self.entity_scores.get(entity_id, 0.0)


if __name__ == "__main__":
    from rhea_ucm.utils.logging_setup import get_log_dir
    log_dir = get_log_dir()
    monitor = BehavioralMonitor(log_dir)
    monitor.log_behavioral_event("host123", "ping", {"src": "192.168.1.10", "vpn": True, "match": True})
    monitor.log_behavioral_event("host123", "dns_lookup")
    score = monitor.behavioral_threat_index("host123")
    print("Threat Index:", score)

    hs = HeuristicScanner()
    trust = hs.scan_entity("host123", 0.81, 0.07, "☣")
    print("Trust Level:", trust)
    print(get_footer())