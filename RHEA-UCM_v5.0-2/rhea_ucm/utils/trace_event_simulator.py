# ╔═══════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel — Trace Event Simulator                      ⌬
# ║ ⌬ File: /rhea_ucm/utils/trace_event_simulator.py                     ⌬
# ║ ⌬ Author: EnigmaticGlitch · © 2025 · All Rights Reserved            ⌬
# ╚═══════════════════════════════════════════════════════════════════════╝

import os
import time
import random
from rhea_ucm.utils.network_scan import NetworkAnalyzer
from rhea_ucm.utils.signature_checker import SignatureChecker
from rhea_ucm.utils.core.moniker_signatures import glyph_log

def dummy_packet_callback(pkt):
    print(f"[TRACE] Processed Packet: {pkt}")

def simulate_exfiltration_event(analyzer, log_file_path=None):
    import datetime

    # Example log helper
    def log_both(msg):
        print(msg)
        if log_file_path:
            with open(log_file_path, "a", encoding="utf-8") as f:
                f.write(f"{datetime.datetime.now().isoformat()} :: {msg}\n")

    log_both("[TRACE] --- Starting Data Exfiltration Simulation ---")
    # Normal packets
    for i in range(3):
        pkt = {
            "src": f"10.0.0.{i+1}",
            "dst": "192.168.0.100",
            "vpn": False,
            "match": "trusted",
            "proto": "TCP",
            "length": 150,
            "entropy": 5.5,
            "entropy_slope": None,
            "entropy_acceleration": None,
            "adaptive_thresh": None,
            "entropy_alert": False,
            "timestamp": datetime.datetime.now().isoformat(),
        }
        log_both(f"[TRACE] Normal Packet {i+1}: Entropy={pkt['entropy']}")
        analyzer.packet_callback(pkt)
    # Simulate exfil
    exfil_pkt = {
        "src": "10.0.0.42",
        "dst": "192.168.0.99",
        "vpn": True,
        "match": "unknown",
        "proto": "TCP exfil",
        "length": 300,
        "entropy": 8.0,
        "entropy_slope": 2.5,
        "entropy_acceleration": 1.5,
        "adaptive_thresh": 6.0,
        "entropy_alert": True,
        "timestamp": datetime.datetime.now().isoformat(),
    }
    log_both("[TRACE] Injecting simulated exfiltration packet!")
    analyzer.packet_callback(exfil_pkt)
    log_both(f"[TRACE] Exfiltration Packet: ALERT triggered. Auto-block/rollback engaged.")
    log_both("[TRACE] RHEA Recovery: Rolling back affected state (simulated).")
    log_both("[TRACE] --- End Simulation ---")

if __name__ == "__main__":
    # You would typically pass in your real NetworkAnalyzer instance
    analyzer = NetworkAnalyzer(dummy_packet_callback, log_dir="logs/network")
    simulate_exfiltration_event(analyzer)

