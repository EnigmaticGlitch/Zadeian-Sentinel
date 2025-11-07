# ╔══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.                                                              ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_4.5 (10)                                                                               ║
# ║ ⌬ File: /rhea_ucm/utils/trust_logic.py (Integrated into: sentinel_manager · evolution_window · real_time_loop)          ║
# ║ ⌬ Tier: Sovereign · Glyphset: 🧠♾⚖⸸ · Patent: US 63/796,404 · Copyright-Pending + Protected Framework Logic              ║
# ║ ⌬ Description: Recursive Bayesian Trust Logic + Quantum-Adaptive Entropy Harmonization + Glyph Feedback Integration      ║
# ╚══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import math
import threading
import json
from datetime import datetime

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class QuantumAdversarialBayesianTrust:
    def __init__(self):
        self.entropy_log = []
        self.memory_log = []
        self.trust_weight = 0.8

        # Thread safety
        self._lock = threading.Lock()
        self._factor_logfile = os.path.join(BASE_DIR, "logs", "trust_factors.log")
        os.makedirs(os.path.dirname(self._factor_logfile), exist_ok=True)

        self.factors = {
            "Glyph Modulation": 0.15,
            "Bayesian Adjustment": 0.12,
            "Hierarchy Scaling": 0.10,
            "Feedback Loop": 0.08,
            "Reinforcement": 0.07,
            "Homeostasis": 0.03,
            "Stability": 0.10,
            "Correction": 0.09,
            "Entropy Modulation": 0.13,
            "Multi-Scale": 0.14,
            "Long-Term Adaptation": 0.15,
            "Adversarial Mitigation": 0.16
        }

        self.last_factor_values = {k: 0.0 for k in self.factors.keys()}
        self.trust_threshold = 0.75

        # ---- Composite trusted fingerprint store ----
        # Modern fast lookup
        self.trusted_fingerprints = set()  # set of (ip, mac, hostname)
        # Legacy API for dashboards, etc.
        self.trusted = []  # list of dicts

        self.trusted_db_path = os.path.join(BASE_DIR, "scan", "signatures", "trusted_db.jsonl")
        self._load_trusted_sync()  # Load both APIs at init

    # === Trust Fingerprint Loading, Lookup, Sync ===

    def _load_trusted_sync(self):
        """Load trusted fingerprints from JSONL file, sync both set and list."""
        trusted = []
        trusted_fingerprints = set()
        if os.path.exists(self.trusted_db_path):
            with open(self.trusted_db_path, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        trusted.append(entry)
                        tpl = (
                            entry.get('src_ip', '') or entry.get('ip', ''),
                            entry.get('src_mac', '') or entry.get('mac', ''),
                            entry.get('hostname', '')
                        )
                        trusted_fingerprints.add(tpl)
                    except Exception:
                        continue
        self.trusted = trusted
        self.trusted_fingerprints = trusted_fingerprints

    def reload_trusted(self):
        """Reload trust lists from disk, update both APIs."""
        with self._lock:
            self._load_trusted_sync()

    def is_trusted(self, src_ip, src_mac, hostname):
        """Unified trust lookup — supports all calling code."""
        tpl = (src_ip, src_mac, hostname)
        if tpl in self.trusted_fingerprints:
            return True
        for entry in self.trusted:
            if (
                entry.get('src_ip', '') == src_ip and
                entry.get('src_mac', '') == src_mac and
                entry.get('hostname', '') == hostname
            ):
                return True
        return False

    def add_trusted(self, src_ip, src_mac, hostname):
        """Add composite fingerprint to both trust stores."""
        if not self.is_trusted(src_ip, src_mac, hostname):
            new_entry = {
                'src_ip': src_ip,
                'src_mac': src_mac,
                'hostname': hostname
            }
            with open(self.trusted_db_path, 'a') as f:
                f.write(json.dumps(new_entry) + "\n")
            self.trusted.append(new_entry)
            self.trusted_fingerprints.add((src_ip, src_mac, hostname))
            return True
        return False

    def remove_trusted(self, src_ip, src_mac, hostname):
        """Remove composite fingerprint from both trust stores."""
        new_trusted = []
        removed = False
        tpl = (src_ip, src_mac, hostname)
        for entry in self.trusted:
            if not (
                entry.get('src_ip', '') == src_ip and
                entry.get('src_mac', '') == src_mac and
                entry.get('hostname', '') == hostname
            ):
                new_trusted.append(entry)
            else:
                removed = True
        if removed:
            with open(self.trusted_db_path, 'w') as f:
                for entry in new_trusted:
                    f.write(json.dumps(entry) + "\n")
            self.trusted = new_trusted
            self.trusted_fingerprints.discard(tpl)
        return removed

    def add_many_trusted(self, fingerprints):
        """Bulk add to both APIs; accepts list of dicts (src_ip, src_mac, hostname)."""
        added = 0
        for fp in fingerprints:
            src_ip = fp.get('src_ip', '') or fp.get('src', '')
            src_mac = fp.get('src_mac', '')
            hostname = fp.get('hostname', '')
            if self.add_trusted(src_ip, src_mac, hostname):
                added += 1
        return added

    # === Fast-set API for new code (optional, if you want) ===
    def add_trusted_fingerprint(self, ip, mac, hostname):
        """Directly add tuple to set and dict to list+disk (modern API)."""
        return self.add_trusted(ip, mac, hostname)

    # === Bayesian Trust Logic / Factor Analysis (Unchanged) ===

    def entropy_drift(self, t):
        val = 0.85 * math.log(t + 1) * self.factors["Glyph Modulation"]
        self.last_factor_values["Glyph Modulation"] = val
        return val

    def oscillatory_entropy_feedback(self, t, t_osc):
        val = 0.75 * math.exp(-0.03 * t) * math.sin(2 * math.pi * (t - t_osc))
        self.last_factor_values["Feedback Loop"] = val
        return val

    def bayesian_security_adjustment(self, t):
        val = math.exp(-0.07 * t) * self.factors["Bayesian Adjustment"]
        self.last_factor_values["Bayesian Adjustment"] = val
        return val

    def homeostatic_baseline_correction(self, t):
        val = self.factors["Homeostasis"] * (1 + 0.03 * math.sin(t))
        self.last_factor_values["Homeostasis"] = val
        return val

    def hierarchical_trust_scaling(self, t):
        val = 0.1 * math.log(t + 1) * self.factors["Hierarchy Scaling"]
        self.last_factor_values["Hierarchy Scaling"] = val
        return val

    def recursive_feedback_adjustment(self, t):
        val = math.exp(-0.05 * t) * self.factors["Feedback Loop"]
        self.last_factor_values["Feedback Loop"] += val
        return val

    def reinforcement_correction(self, t):
        val = math.exp(-0.04 * t) * self.factors["Reinforcement"]
        self.last_factor_values["Reinforcement"] = val
        return val

    def stability_correction(self, t):
        val = 0.1 * math.exp(-0.02 * t) * self.factors["Stability"]
        self.last_factor_values["Stability"] = val
        return val

    def dynamic_correction(self, t):
        val = 0.09 * math.exp(-0.03 * t) * self.factors["Correction"]
        self.last_factor_values["Correction"] = val
        return val

    def entropy_modulation_adjustment(self, t):
        val = 0.13 * math.exp(-0.05 * t) * self.factors["Entropy Modulation"]
        self.last_factor_values["Entropy Modulation"] = val
        return val

    def multi_scale_entropy_correction(self, t):
        val = 0.14 * math.exp(-0.06 * t) * self.factors["Multi-Scale"]
        self.last_factor_values["Multi-Scale"] = val
        return val

    def long_term_adaptation_adjustment(self, t):
        val = 0.15 * math.exp(-0.07 * t) * self.factors["Long-Term Adaptation"]
        self.last_factor_values["Long-Term Adaptation"] = val
        return val

    def adversarial_mitigation_adjustment(self, t):
        val = 0.16 * math.exp(-0.08 * t) * self.factors["Adversarial Mitigation"]
        self.last_factor_values["Adversarial Mitigation"] = val
        return val

    def compute_entropy_score(self, t, t_osc):
        entropy_term = self.entropy_drift(t)
        oscillatory_term = self.oscillatory_entropy_feedback(t, t_osc)
        bayes_term = self.bayesian_security_adjustment(t)
        homeostasis_term = self.homeostatic_baseline_correction(t)
        hierarchical_term = self.hierarchical_trust_scaling(t)
        feedback_term = self.recursive_feedback_adjustment(t)
        reinforcement_term = self.reinforcement_correction(t)
        stability_term = self.stability_correction(t)
        correction_term = self.dynamic_correction(t)
        modulation_term = self.entropy_modulation_adjustment(t)
        multi_scale_term = self.multi_scale_entropy_correction(t)
        adaptation_term = self.long_term_adaptation_adjustment(t)
        mitigation_term = self.adversarial_mitigation_adjustment(t)

        total_score = (
            entropy_term + oscillatory_term + bayes_term + homeostasis_term +
            hierarchical_term + feedback_term + reinforcement_term + stability_term +
            correction_term + modulation_term + multi_scale_term + adaptation_term + mitigation_term
        )

        with self._lock:
            self.entropy_log.append(total_score)
            self._log_factor_values(t, total_score)

        return total_score

    def _log_factor_values(self, t, score):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "t": t,
            "score": score,
            "factors": dict(self.last_factor_values),
        }
        try:
            with open(self._factor_logfile, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            print("[TRUST LOG ERROR]", e, log_entry)
        if score < -1.0:
            print(f"[ALERT] Trust collapse detected at t={t}: score={score:.3f}")
            print("  Most recent factor contributions:", self.last_factor_values)

    def get_factors(self):
        return self.factors