# ═════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v4.5 · Self-Reflection Introspective Monitor         
# ⌞ File: /rhea_ucm/utils/self_reflection.py                                   
# ⌞ Tier: Sovereign · Glyphset: ✫⚔️Ψ∆ϕ⌘                                       
# ⌞ Description: Recursive Glyphic Audit Logger + Introspective Memory Engine  
# ════════════════════════════════════════════════════════════════

import os
import sys
import time
import json
import math
import threading
from collections import deque
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
import matplotlib.pyplot as plt

# Handle frozen (compiled) paths properly
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class SelfReflection:
    def __init__(self, engine=None, maxlen=250):
        self.engine = engine
        self.qmf = QuantumMemoryFabric()
        self.audit_log = deque(maxlen=maxlen)
        self.last_logged_trust = None
        self._stop_event = threading.Event()
        glyph_log("phase_lock", "SelfReflection Initialized", glyph="⌘")

    def link_engine(self, engine):
        self.engine = engine

    def log_introspection(self, label="AUTO"):
        try:
            if not self.engine:
                glyph_log("anomaly", "SelfReflection missing engine context", glyph="☣")
                return

            trust_vector = self.engine.get_trust_history()[-1] if self.engine.get_trust_history() else 0.0
            delta = abs(trust_vector - self.last_logged_trust) if self.last_logged_trust else 0.0
            self.last_logged_trust = trust_vector

            payload = json.dumps({
                "trust": trust_vector,
                "delta": delta,
                "timestamp": time.time(),
                "label": label
            }).encode("utf-8")

            sealed, ref_key = self.qmf.encrypt_in_use(payload)
            if not sealed or not ref_key:
                glyph_log("error", "Encryption returned empty payload", glyph="☣")
                return

            if not ref_key or len(ref_key) < 8:
                glyph_log("anomaly", "Bypassing empty or malformed reference key", glyph="☣")
                return

            unsealed = self.qmf.decrypt_in_use(ref_key)
            if not unsealed:
                glyph_log("error", "Decryption returned empty payload", glyph="☣")
                return

            try:
                decoded = json.loads(unsealed.decode("utf-8"))
            except json.JSONDecodeError:
                glyph_log("error", "Decoded payload is not valid JSON", glyph="☣")
                return

            snapshot = {
                "timestamp": decoded.get("timestamp"),
                "label": decoded.get("label"),
                "trust": round(decoded.get("trust", 0.0), 4),
                "entropy_delta": round(decoded.get("delta", 0.0), 4),
                "glyph": self._generate_glyph(decoded.get("trust", 0.0), decoded.get("delta", 0.0))
            }

            self.audit_log.append(snapshot)
            glyph_log("introspect", f"[Ψ] {label} → Trust={snapshot['trust']:.4f}, Δ={snapshot['entropy_delta']:.4f}", glyph=snapshot["glyph"])

        except Exception as e:
            glyph_log("anomaly", f"SelfReflection Failure: {type(e).__name__} | {str(e)}", glyph="☣")

    def _generate_glyph(self, trust, delta):
        if trust > 0.85 and delta < 0.05:
            return "✫"
        elif trust < 0.4 and delta > 0.15:
            return "☣"
        elif delta > 0.1:
            return "∆"
        else:
            return "ϕ"

    def export_audit_log(self):
        return list(self.audit_log)

    def dump_json(self, path="self_reflection_audit.json"):
        try:
            with open(path, 'w') as f:
                json.dump(self.export_audit_log(), f, indent=2)
            glyph_log("signal", f"Self-reflection audit log exported: {path}", glyph="✅")
        except Exception as e:
            glyph_log("anomaly", f"Failed to export audit log: {str(e)}", glyph="☣")

    def start(self, interval=30):
        def loop():
            while not self._stop_event.is_set():
                try:
                    self.log_introspection()
                    time.sleep(interval)
                except Exception as e:
                    glyph_log("anomaly", f"Loop Failure: {type(e).__name__} | {str(e)}", glyph="☣")
        threading.Thread(target=loop, daemon=True).start()
        glyph_log("signal", "Self-reflection thread started", glyph="✫")

    def stop(self):
        self._stop_event.set()
        glyph_log("trust_loss", "Self-reflection thread stop requested", glyph="☨")

    def get_recent_memory(self, n=10):
        return list(self.audit_log)[-n:]

    def get_symbolic_trace(self, n=10):
        return [entry['glyph'] for entry in list(self.audit_log)[-n:]]

    def plot_audit_trace(self):
        try:
            times = [entry['timestamp'] for entry in self.audit_log]
            trust = [entry['trust'] for entry in self.audit_log]
            delta = [entry['entropy_delta'] for entry in self.audit_log]

            plt.figure(figsize=(10, 5))
            plt.plot(times, trust, label='Trust (Ψ)', linewidth=2)
            plt.plot(times, delta, label='Entropy Δ (∆)', linestyle='--', linewidth=1.5)
            plt.title("Self-Reflection Audit Trace")
            plt.xlabel("Time")
            plt.ylabel("Values")
            plt.legend()
            plt.tight_layout()
            plt.show()
        except Exception as e:
            glyph_log("error", f"Plot failure: {str(e)}", glyph="☣")