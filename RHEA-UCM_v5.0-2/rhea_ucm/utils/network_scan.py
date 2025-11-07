# ╔════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0 — Network Packet Scanner                ⌬
# ║ ⌬ File: /rhea_ucm/utils/network_scan.py                              ⌬
# ║ ⌬ Features: Signature+Entropy+Volatility Analysis | JSONL Logging    ⌬
# ║ ⌬ Author: EnigmaticGlitch · © 2025 · All Rights Reserved            ⌬
# ╚════════════════════════════════════════════════════════════════════════╝

import os
import sys
import queue
import json
import hashlib
import threading
import logging
import scapy.all as scapy
import requests
import numpy as np
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from rhea_ucm.utils.signature_checker import SignatureChecker
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.file_guard import start_file_guard
from rhea_ucm.utils.thread_governor import ThreadGovernor
from rhea_ucm.utils.logging_setup import append_threat_event
from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

# ====== SYSTEM CONSTANTS/SETTINGS =======
sys_constants = get_latest_system_constants()
ram_gb = sys_constants.get('ram_gb', 8)
cpu_cores = sys_constants.get('cpu_cores', 4)
speed_of_light = sys_constants.get('speed_of_light', 1e7)
event_horizon = sys_constants.get('event_horizon', 500)

ADAPT_ENTROPY_WINDOW = max(15, int(10 + 2 * ram_gb + cpu_cores))
ADAPT_MAX_LOG_MB = min(768, int(192 + 24 * ram_gb))
ADAPT_THREADPOOL_MAX = max(2, min(cpu_cores + int(speed_of_light // 2e7), 12))
ADAPT_PACKET_QUEUE_LEN = max(500, int(150 * ram_gb + 50 * cpu_cores))
ADAPT_ALERT_K = 3 + int(cpu_cores // 4)

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ====== PATHS ======
SCAN_DIR = os.path.join(BASE_DIR, "logs", "network")
SIGNATURE_FILE = os.path.join(SCAN_DIR, "net_signatures.txt")
LOG_BASE = os.path.join(SCAN_DIR, "net_scan_logs")
MAX_LOG_MB = ADAPT_MAX_LOG_MB

# ====== NEW: Trusted Network Cache / Master File ======
NETWORK_TRUSTED_PATH = os.path.join(BASE_DIR, "scan", "signatures", "trusted_network_hashes.jsonl")
NETWORK_LOG_PATH = os.path.join(BASE_DIR, "logs", "network_scan.log")
os.makedirs(os.path.dirname(NETWORK_LOG_PATH), exist_ok=True)
NETWORK_HASH_LOCK = threading.Lock()

class TrustedNetworkCache:
    def __init__(self, path=NETWORK_TRUSTED_PATH):
        self.path = path
        self.trusted_index = set()  # (src_ip, src_mac, hostname)
        self._load_existing_trusted()

    def _load_existing_trusted(self):
        self.trusted_index = set()
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        tpl = (
                            str(rec.get("src_ip", "")),
                            str(rec.get("src_mac", "")),
                            str(rec.get("hostname", ""))
                        )
                        if all(tpl):
                            self.trusted_index.add(tpl)
                    except Exception:
                        continue

    def is_trusted(self, src_ip, src_mac, hostname):
        tpl = (str(src_ip), str(src_mac), str(hostname))
        return tpl in self.trusted_index

    def add(self, src_ip, src_mac, hostname, context=None):
        with NETWORK_HASH_LOCK:
            tpl = (str(src_ip), str(src_mac), str(hostname))
            if not all(tpl) or tpl in self.trusted_index:
                return False
            rec = {
                "src_ip": src_ip,
                "src_mac": src_mac,
                "hostname": hostname,
                "context": context,
                "timestamp": datetime.utcnow().isoformat()
            }
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            network_logger.info(json.dumps(rec))
            self.trusted_index.add(tpl)
            return True

trusted_network_cache = TrustedNetworkCache()

# ====== NEW: Logging handler for master/temporary network log ======
network_logger = logging.getLogger("TrustedNetworkLogger")
network_logger.setLevel(logging.INFO)
if not network_logger.handlers:
    from logging.handlers import RotatingFileHandler
    handler = RotatingFileHandler(NETWORK_LOG_PATH, maxBytes=7000000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    network_logger.addHandler(handler)

# ====== FileGuard setup for both logs (optional but strongly advised) ======
file_guard_observer = start_file_guard([NETWORK_TRUSTED_PATH, NETWORK_LOG_PATH], lambda evt, f: glyph_log("guard_alert", f"FileGuard [{evt}] -> {f}", glyph="⚖"))

# ====== END NEW BLOCKS ======

baseline_mode = False

def shannon_entropy(data):
    if not data:
        return 0.0
    if isinstance(data, bytes):
        data = list(data)
    counts = np.bincount(data)
    probs = counts[np.nonzero(counts)] / float(len(data))
    entropy = -np.sum(probs * np.log2(probs))
    return round(float(entropy), 5)

def make_json_serializable(obj):
    if isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(v) for v in obj]
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, (np.integer, int)):
        return int(obj)
    elif isinstance(obj, (np.floating, float)):
        return float(obj)
    else:
        return obj

class NetworkAnalyzer:
    def __init__(self, packet_callback, log_dir, entropy_window=ADAPT_ENTROPY_WINDOW, thresh_k=ADAPT_ALERT_K):
        self.logger = network_logger  # CHANGED: Use new network_logger
        self.packet_callback = packet_callback
        self.packet_queue = queue.Queue(maxsize=ADAPT_PACKET_QUEUE_LEN)
        self._stop_event = threading.Event()
        self._lock = threading.RLock()

        self.scan_dir = os.path.join(log_dir, "network")
        self.signature_file = os.path.join(self.scan_dir, "net_signatures.txt")
        self.log_base = os.path.join(self.scan_dir, "net_scan_logs")
        self.vpn_cache = {}

        self.sig_checker = SignatureChecker(signature_path=self.signature_file)
        self._executor = ThreadPoolExecutor(max_workers=ADAPT_THREADPOOL_MAX)
        self._sniff_thread = None

        self.thread_governor = ThreadGovernor(adjust_function=self.set_thread_count)
        self.entropy_history = deque(maxlen=entropy_window)
        self.slope_history = deque(maxlen=entropy_window)
        self.accel_history = deque(maxlen=entropy_window)
        self.adaptive_thresh_history = deque(maxlen=entropy_window)
        self.alert_history = deque(maxlen=entropy_window)
        self.entropy_window = entropy_window
        self.thresh_k = thresh_k

        self.trust_logic = QuantumAdversarialBayesianTrust()

        self.ensure_env()
        self.logger.info(f"🌐 NetworkAnalyzer initialized (ENTROPY_WINDOW={entropy_window}, THREADPOOL_MAX={ADAPT_THREADPOOL_MAX}, K={thresh_k})")

    def ensure_env(self):
        os.makedirs(self.scan_dir, exist_ok=True)
        if not os.path.exists(self.signature_file):
            with open(self.signature_file, "w") as f:
                f.write("# Placeholder for network signature hex patterns\n")

    def log_entry(self, entry: dict):
        # CHANGED: Single log entry point (rotating log, not used for trust/master records anymore)
        entry["timestamp"] = datetime.now().isoformat()
        try:
            entry_serializable = make_json_serializable(entry)
            self.logger.info(json.dumps(entry_serializable))
        except Exception as e:
            self.logger.error(f"[✖ LOGGING ERROR] Failed to log entry: {e} | Entry: {entry}")
            glyph_log("anomaly", f"Failed logging network entry: {e}", glyph="☣")

    def is_vpn_ip(self, ip):
        if ip.startswith(("192.168.", "10.", "172.")):
            return False
        if ip in self.vpn_cache:
            return self.vpn_cache[ip]
        try:
            response = requests.get(f"http://ip-api.com/json/{ip}", timeout=3)
            data = response.json()
            vpn_status = (
                data.get("proxy", False)
                or data.get("hosting", False)
                or "VPN" in data.get("org", "").upper()
            )
            self.vpn_cache[ip] = vpn_status
            return vpn_status
        except Exception as e:
            self.logger.warning(f"[WHOIS] VPN check failed for {ip}: {e}")
            return False

    def start_scan(self, iface=None):
        with self._lock:
            if self._sniff_thread and self._sniff_thread.is_alive():
                raise RuntimeError("Scan already running.")
            self._stop_event.clear()
            self._sniff_thread = threading.Thread(target=self.sniff_packets, args=(iface,), daemon=True)
            self._sniff_thread.start()
            self.logger.info("[RTS] Packet sniffing started.")

    def stop_scan(self):
        with self._lock:
            self._stop_event.set()
            self.logger.info("[RTS] Packet sniffing requested to stop.")
            self.join_sniff_thread()
            self.thread_governor.stop()

    def join_sniff_thread(self):
        if self._sniff_thread and self._sniff_thread.is_alive():
            self._sniff_thread.join(timeout=2)
            self.logger.info("[RTS] Packet sniffing thread joined.")
        self._executor.shutdown(wait=False)

    def set_thread_count(self, thread_count):
        thread_count = max(1, min(thread_count, ADAPT_THREADPOOL_MAX))
        self.logger.info(f"[🧠 Governor] Adjusting thread pool → {thread_count}")
        try:
            self._executor.shutdown(wait=True)
        except Exception:
            pass
        self._executor = ThreadPoolExecutor(max_workers=thread_count)

    def sniff_packets(self, iface):
        global baseline_mode

        def process(packet):
            if self._stop_event.is_set():
                return
            if not packet.haslayer(scapy.IP):
                return
            try:
                ip_layer = packet[scapy.IP]
                raw_bytes = bytes(packet)
                entropy = shannon_entropy(raw_bytes)
                self.entropy_history.append(entropy)
                slope, accel, adaptive_thresh, alert = None, None, None, False

                sha256 = hashlib.sha256(raw_bytes).hexdigest()
                src = ip_layer.src
                dst = ip_layer.dst
                length = len(raw_bytes)
                whois = ""
                try:
                    response = requests.get(f"https://ipinfo.io/{src}/json", timeout=2)
                    whois = response.json().get("org", "")
                except Exception:
                    whois = ""
                context = "default"

                if len(self.entropy_history) >= 2:
                    slope = self.entropy_history[-1] - self.entropy_history[-2]
                    self.slope_history.append(slope)
                if len(self.entropy_history) >= 3:
                    accel = self.entropy_history[-1] - 2 * self.entropy_history[-2] + self.entropy_history[-3]
                    self.accel_history.append(accel)
                if len(self.entropy_history) >= self.entropy_window:
                    arr = np.array(self.entropy_history)
                    mean = arr.mean()
                    sigma = arr.std()
                    adaptive_thresh = mean - self.thresh_k * sigma
                    self.adaptive_thresh_history.append(adaptive_thresh)
                    alert = entropy < adaptive_thresh
                    self.alert_history.append(alert)
                    if alert:
                        self.logger.warning(
                            f"[⚡️ ALERT] Packet entropy anomaly: {entropy:.4f} < threshold {adaptive_thresh:.4f}"
                        )
                        glyph_log("alert", f"Packet entropy anomaly: {entropy:.4f} < threshold {adaptive_thresh:.4f}", glyph="⚡")

                src_ip = src
                src_mac = ""    # Can extract actual MAC if needed
                hostname = ""   # Can extract actual hostname if available

                summary = {
                    "src": src,
                    "dst": dst,
                    "vpn": self.is_vpn_ip(src),
                    "proto": packet.summary(),
                    "length": length,
                    "entropy": entropy,
                    "entropy_slope": slope,
                    "entropy_acceleration": accel,
                    "adaptive_thresh": adaptive_thresh,
                    "entropy_alert": alert,
                    "sha256": sha256,
                    "whois": whois,
                    "context": context,
                    "src_ip": src_ip,
                    "src_mac": src_mac,
                    "hostname": hostname,
                }
                match_result = self.sig_checker.check_signature(raw_bytes, summary)
                summary["match"] = match_result
                summary["pattern"] = match_result.get("pattern") if isinstance(match_result, dict) else None

                if baseline_mode:
                    if match_result.get("pattern_status") == "unknown" and match_result.get("pattern"):
                        self.sig_checker.trust_pattern(summary, baseline=True)
                        glyph_log("baseline", f"Baselined pattern: {match_result['pattern'][:12]}...", glyph="⏳")
                        self.logger.info(f"[BASELINE] Pattern trusted: {match_result['pattern']}")

                self.packet_queue.put(summary)
                self.log_entry(summary)

                # ==== TRUSTED NETWORK LOGGING: ADD TO MASTER IF NEW ====
                is_trusted = trusted_network_cache.is_trusted(src_ip, src_mac, hostname)
                if (match_result.get("pattern_status") == "trusted") and not is_trusted:
                    added = trusted_network_cache.add(src_ip, src_mac, hostname, context="auto")
                    if added:
                        glyph_log("trust", f"Added trusted network tuple: {src_ip}/{src_mac}/{hostname}", glyph="✔")

                threat_status = (match_result.get("pattern_status") if isinstance(match_result, dict) else None) or "unknown"

                threat_event = {
                    "timestamp": datetime.now().isoformat(),
                    "event_type": "network",
                    "src": src,
                    "dst": dst,
                    "sha256": sha256,
                    "pattern": str(summary.get("pattern")),
                    "whois": whois,
                    "vpn": summary["vpn"],
                    "match": threat_status,
                    "severity": "critical" if (alert or threat_status not in ["trusted", "scanned"]) else "info",
                    "entropy": entropy,
                    "alert": alert,
                    "description": f"Network packet {src}->{dst} proto={summary['proto']} context={context}",
                    "src_ip": src_ip,
                    "src_mac": src_mac,
                    "hostname": hostname,
                }
                should_log_threat = (
                    not is_trusted or alert or (threat_status not in ["trusted", "scanned"])
                )
                if should_log_threat:
                    append_threat_event(threat_event)

                if summary["vpn"] or threat_status != "trusted" or alert:
                    self.logger.warning(
                        f"[⚠️ DETECTED] Src: {src} | VPN: {summary['vpn']} | Match: {threat_status} | Entropy_Alert: {alert}"
                    )
                    glyph_log(
                        "trust_loss",
                        f"Network threat detected: Src: {src} | VPN: {summary['vpn']} | Match: {threat_status} | Entropy_Alert: {alert}",
                        glyph="⸸"
                    )
            except Exception as e:
                self.logger.error(f"[✖] Packet processing failed: {e}")
                glyph_log("anomaly", f"Packet processing failed: {e}", glyph="☣")

        while not self._stop_event.is_set():
            try:
                scapy.sniff(
                    iface=iface,
                    prn=process,
                    store=False,
                    filter="ip",
                    timeout=1
                )
            except Exception as e:
                self.logger.error(f"[✖] Sniffing error: {e}")
                glyph_log("anomaly", f"Sniffing error: {e}", glyph="☣")
                break

    def process_pending_packets(self):
        packets = []
        while not self.packet_queue.empty():
            try:
                packets.append(self.packet_queue.get_nowait())
            except queue.Empty:
                break
        if packets:
            for pkt in packets:
                self._executor.submit(self.packet_callback, pkt)