# ╔════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Real-Time Loop Module                                                      ⌬
# ⌬ File: /rhea_ucm/utils/real_time_loop.py                                                                 ⌬
# ⌬ Tier: Sovereign · Glyphset: ΨΔΦ🧠♇🧙‍♂️                                                                   ⌬
# ╚════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import json
import time
import shutil
import threading
import math
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler

import numpy as np
import torch
from collections import deque

# ==== Adaptive Parameters from System Relativity ====
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

sys_constants = get_latest_system_constants()
ram_gb = sys_constants.get('ram_gb', 8)
cpu_cores = sys_constants.get('cpu_cores', 4)
speed_of_light = sys_constants.get('speed_of_light', 1e7)
event_horizon = sys_constants.get('event_horizon', 500)

ADAPT_HIST_LEN = min(2000, 200 + int(30 * ram_gb) + int(12 * cpu_cores))
ADAPT_ENTROPY_WINDOW = max(8, int(6 + (ram_gb / 2)))
ADAPT_SLEEP = max(0.25, 1.0 - (speed_of_light / 5e7))  # Faster system = shorter sleep
ADAPT_SYNTHETIC_AMP = 0.95 if ram_gb > 8 else 0.70

HIST_LEN = ADAPT_HIST_LEN
ENTROPY_WINDOW = ADAPT_ENTROPY_WINDOW

from rhea_ucm.utils.memory_manager import memory_manager
from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
from rhea_ucm.utils.core.fingerprint_oscillator import compute_fingerprint_vector
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.graphing import plot_entropy_threat
from rhea_ucm.utils.file_scanner import FileScanner
from rhea_ucm.utils.lorenz_sealer import lorenz_fingerprint
# -------------- FileGuard Integration --------------
from rhea_ucm.utils.file_guard import start_file_guard

try:
    import psutil
except ImportError:
    psutil = None

def get_settings_launcher():
    try:
        from gui.rts_settings_window import launch_rts_settings
        return launch_rts_settings
    except ImportError:
        glyph_log("error", "Failed to import RTS Settings GUI", glyph="☣")
        return lambda: None

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

TRUSTED_DIR = os.path.join(BASE_DIR, "scan", "signatures")
TRUSTED_FILE = os.path.join(TRUSTED_DIR, "trusted_hashes.jsonl")
CONFIG_PATH = os.path.join(BASE_DIR, "config", "scan_paths.json")

logger = logging.getLogger("TrustedHashLogger")
logger.setLevel(logging.INFO)
log_path = os.path.join(BASE_DIR, "logs", "trusted_hashes.log")
os.makedirs(os.path.dirname(log_path), exist_ok=True)
if not logger.handlers:
    handler = RotatingFileHandler(log_path, maxBytes=7000000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)

adaptive_engine = AdaptiveBehaviorEngine()

def load_scan_config():
    default_config = {
        "default_path": "C:\\",
        "include_paths": [],
        "exclude_paths": [
            "C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)",
            "C:\\ProgramData", "C:\\$Recycle.Bin"
        ],
        "include_extensions": [".exe", ".dll", ".py"],
        "exclude_extensions": [".log", ".tmp"]
    }
    backup_path = CONFIG_PATH + ".bak"

    def is_config_valid(cfg):
        try:
            return (
                isinstance(cfg, dict) and
                isinstance(cfg.get("default_path"), str) and
                isinstance(cfg.get("include_paths"), list) and
                isinstance(cfg.get("exclude_paths"), list) and
                isinstance(cfg.get("include_extensions"), list) and
                isinstance(cfg.get("exclude_extensions"), list)
            )
        except Exception:
            return False

    if not os.path.exists(CONFIG_PATH):
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        with open(CONFIG_PATH, "w") as f:
            json.dump(default_config, f, indent=2)
        shutil.copy(CONFIG_PATH, backup_path)
        logger.info("[CONFIG] Created default config and backup.")
        return default_config

    try:
        with open(CONFIG_PATH, "r") as f:
            config = json.load(f)
        if not is_config_valid(config):
            raise ValueError("Config is not valid: missing or bad keys.")
        shutil.copy(CONFIG_PATH, backup_path)
        return config
    except Exception as e:
        ts = time.strftime("%Y%m%d-%H%M%S")
        quarantine_path = CONFIG_PATH + f".quarantined.{ts}"
        shutil.move(CONFIG_PATH, quarantine_path)
        logger.error(f"[CONFIG] Corrupted config quarantined: {quarantine_path} ({e})")
        if os.path.exists(backup_path):
            shutil.copy(backup_path, CONFIG_PATH)
            logger.warning("[CONFIG] Restored config from backup.")
            with open(CONFIG_PATH, "r") as f:
                return json.load(f)
        else:
            with open(CONFIG_PATH, "w") as f:
                json.dump(default_config, f, indent=2)
            logger.warning("[CONFIG] Restored config from default.")
            return default_config

class RealTimeMonitor:
    def __init__(self):
        self.trusted_index = {}
        self.running = False
        self.thread = None
        self.last_signal = None
        self.psi_values = deque(maxlen=HIST_LEN)
        self.delta_values = deque(maxlen=HIST_LEN)
        self.phi_values = deque(maxlen=HIST_LEN)
        self.health_scores = deque(maxlen=HIST_LEN)
        self.entropy_history = deque(maxlen=ENTROPY_WINDOW)
        self.entropy_slope_history = deque(maxlen=ENTROPY_WINDOW)
        self.entropy_accel_history = deque(maxlen=ENTROPY_WINDOW)
        self.lorenz_fingerprint_history = deque(maxlen=HIST_LEN)
        self.lorenz_fp_norm_history = deque(maxlen=HIST_LEN)
        self.adaptive_thresh_history = deque(maxlen=HIST_LEN)
        self.alert_history = deque(maxlen=HIST_LEN)
        self.scan_config = load_scan_config()
        self.load_trusted_hashes()
        glyph_log("init", f"Real-Time Monitor initialized (Entropy + Trust Feedback Active). HIST_LEN={HIST_LEN}, ENTROPY_WINDOW={ENTROPY_WINDOW}", glyph="Ψ")

        # =========== FileGuard Integration ===========
        self.file_guard_observer = None
        self._setup_file_guard()

    def _setup_file_guard(self):
        try:
            files_to_protect = [
                TRUSTED_FILE,
                log_path,
                CONFIG_PATH
            ]
            files_to_protect = [f for f in files_to_protect if os.path.isfile(f)]
            if files_to_protect:
                glyph_log("guard", f"FileGuard watching {files_to_protect}", glyph="🧠")
                def fg_alert(event, file):
                    glyph_log("guard_alert", f"FileGuard [{event}] -> {file}", glyph="⚖")
                self.file_guard_observer = start_file_guard(files_to_protect, fg_alert)
            else:
                glyph_log("guard", "No core files found for FileGuard protection.", glyph="⚖")
        except Exception as e:
            glyph_log("guard", f"FileGuard integration failed: {e}", glyph="☣")

    def load_trusted_hashes(self):
        self.trusted_index = {}
        total, bad = 0, 0
        if os.path.exists(TRUSTED_FILE):
            with open(TRUSTED_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    total += 1
                    line = line.strip()
                    if not line or line.startswith("#") or line.startswith("ADMIN MOD") or line.startswith("REPLAY_GLYPH_"):
                        bad += 1
                        continue
                    try:
                        entry = json.loads(line)
                        if (
                            isinstance(entry, dict)
                            and set(entry.keys()).issuperset({"path", "sha256"})
                            and isinstance(entry["path"], str)
                            and isinstance(entry["sha256"], str)
                            and entry["sha256"] and entry["path"]
                        ):
                            self.trusted_index[entry["path"]] = entry["sha256"]
                        else:
                            bad += 1
                    except json.JSONDecodeError:
                        bad += 1
                        continue
            if total > 0 and bad / total > 0.2:
                quarantine_path = TRUSTED_FILE + ".quarantine"
                os.rename(TRUSTED_FILE, quarantine_path)
                glyph_log("fatal", f"Trusted hash file corrupted ({bad}/{total} bad lines). Quarantined as {quarantine_path}", glyph="☣")
                self.trusted_index = {}
            else:
                glyph_log("trust", f"Loaded {len(self.trusted_index)} trusted hashes ({bad} bad/ignored lines)", glyph="✔")
        else:
            glyph_log("signal", "No trusted hash file found. Will start from scratch.", glyph="⚠")

    def initialize_trusted_hashes(self):
        def background_scan():
            os.makedirs(TRUSTED_DIR, exist_ok=True)
            scanner = FileScanner()
            appended, skipped, malformed = 0, 0, 0
            for item in scanner.scan_directory(
                base_path=self.scan_config["default_path"],
                include_paths=self.scan_config["include_paths"],
                exclude_paths=self.scan_config["exclude_paths"],
                include_ext=self.scan_config["include_extensions"],
                exclude_ext=self.scan_config["exclude_extensions"]
            ):
                sha = item.get("hashes", {}).get("sha256")
                path = item.get("path")
                if not sha or not path:
                    malformed += 1
                    continue
                existing = self.trusted_index.get(path)
                if not existing:
                    log_entry = {
                        "path": path,
                        "sha256": sha,
                        "status": "trusted",
                        "timestamp": datetime.now().isoformat()
                    }
                    with open(TRUSTED_FILE, "a", encoding="utf-8") as out_f:
                        out_f.write(json.dumps(log_entry) + "\n")
                    logger.info(json.dumps(log_entry))
                    self.trusted_index[path] = sha
                    appended += 1
                else:
                    skipped += 1
            glyph_log("trust_gain", f"Trusted hash database initialized: {appended} new, {skipped} skipped, {malformed} malformed entries.", glyph="⚖")
        threading.Thread(target=background_scan, daemon=True).start()

    def generate_signal(self, t):
        noise = torch.normal(mean=0.0, std=0.025, size=(1,)).item()
        return 0.5 + 0.45 * np.sin(0.25 * t) + noise

    def compute_delta(self, new_val):
        delta = 0.0 if self.last_signal is None else abs(new_val - self.last_signal)
        self.last_signal = new_val
        return delta

    def compute_phi(self, val, trust):
        return val + (trust - val) * 0.4

    def compute_health_score(self, psi, delta, phi):
        return round((psi + (1 - delta) + phi) / 3, 4)

    def analyze_entropy(self, new_entropy):
        self.entropy_history.append(new_entropy)
        slope = None
        accel = None
        if len(self.entropy_history) >= 2:
            slope = self.entropy_history[-1] - self.entropy_history[-2]
            self.entropy_slope_history.append(slope)
        if len(self.entropy_history) >= 3:
            accel = self.entropy_history[-1] - 2*self.entropy_history[-2] + self.entropy_history[-3]
            self.entropy_accel_history.append(accel)
        adaptive_thresh = None
        alert = False
        if len(self.entropy_history) >= ENTROPY_WINDOW:
            arr = np.array(self.entropy_history)
            mean = arr.mean()
            sigma = arr.std()
            adaptive_thresh = mean - 3 * sigma
            alert = new_entropy < adaptive_thresh
            self.adaptive_thresh_history.append(adaptive_thresh)
            self.alert_history.append(alert)
        return slope, accel, adaptive_thresh, alert

    def diagnostics(self, t):
        if t % 10 == 0:
            try:
                import threading, gc
                thread_count = threading.active_count()
                psi_len = len(self.psi_values)
                mem_mb = 0
                if psutil:
                    mem_mb = psutil.Process(os.getpid()).memory_info().rss // (1024 * 1024)
                gc_collected = gc.collect()
                print(
                    f"[DIAG] t={t} | threads={thread_count} | psi_len={psi_len} | mem={mem_mb}MB | gc={gc_collected}"
                )
            except Exception as e:
                glyph_log("diag", f"Diagnostic error: {e}", glyph="⚠")

    def loop(self):
        t = 0
        trust = 1.0  # Initial trust score
        ALPHA, BETA, TRUST_MAX = 0.05, 0.01, 1.0

        while self.running:
            try:
                psi = self.generate_signal(t)
                delta = self.compute_delta(psi)
                trust_update = -ALPHA * psi + BETA * (TRUST_MAX - trust)
                trust += trust_update

                phi = self.compute_phi(psi, trust)
                score = self.compute_health_score(psi, delta, phi)

                self.psi_values.append(psi)
                self.delta_values.append(delta)
                self.phi_values.append(phi)
                self.health_scores.append(score)

                # Analyze entropy (psi is acting as our signal entropy)
                slope, accel, adaptive_thresh, alert = self.analyze_entropy(psi)

                # Lorenz fingerprinting (using psi and trust as composite seed)
                composite_seed = float(hash((psi, trust)))
                lorenz_fp = lorenz_fingerprint(composite_seed)
                lorenz_fp_norm = float(np.linalg.norm(lorenz_fp))
                self.lorenz_fingerprint_history.append(lorenz_fp)
                self.lorenz_fp_norm_history.append(lorenz_fp_norm)

                memory_manager.entropy.update(delta)
                memory_manager.secure_store(score)
                # Adaptive entropy oscillation (amplitude/system-aware)
                memory_manager.self_oscillate(threshold=None)

                fingerprint, glyph = compute_fingerprint_vector(psi, delta, phi, trust)

                payload = {
                    "psi": psi,
                    "delta": delta,
                    "phi": phi,
                    "trust": trust,
                    "health_score": score,
                    "entropy_slope": slope,
                    "entropy_acceleration": accel,
                    "adaptive_thresh": adaptive_thresh,
                    "entropy_alert": alert,
                    "lorenz_fp": tuple(map(float, lorenz_fp)),
                    "lorenz_fp_norm": lorenz_fp_norm,
                    "fingerprint": fingerprint,
                    "glyph": glyph,
                    "timestamp": datetime.now().isoformat()
                }
                glyph_log("signal", f"RTS metrics: {json.dumps(payload, default=str)}", glyph="🧬")

                if abs(fingerprint) > adaptive_engine.reseal_trigger_threshold:
                    adaptive_engine.symbolic_cache.store("auto_reseal_trigger", glyph)

                if alert:
                    glyph_log("alert", f"Entropy dropped below adaptive threshold! (psi={psi:.4f}, thresh={adaptive_thresh:.4f})", glyph="☣")

                if t % 10 == 0:
                    self.diagnostics(t)
                    try:
                        plot_entropy_threat(
                            psi_values=self.psi_values,
                            delta_values=self.delta_values,
                            phi_values=self.phi_values,
                            health_scores=self.health_scores,
                            entropy_slope=list(self.entropy_slope_history),
                            entropy_accel=list(self.entropy_accel_history),
                            adaptive_thresh=list(self.adaptive_thresh_history),
                            alert_history=list(self.alert_history),
                            lorenz_fp_norm=list(self.lorenz_fp_norm_history),
                        )
                    except Exception as plot_error:
                        glyph_log("error", f"RTS plot error: {plot_error}", glyph="☣")

                time.sleep(ADAPT_SLEEP)
                t += 1

            except Exception as e:
                glyph_log("error", f"RTS loop crash: {e}", glyph="☣")
                self.running = False

    def start(self):
        try:
            self.initialize_trusted_hashes()
            if not self.running:
                self.running = True
                self.thread = threading.Thread(target=self.loop, daemon=True)
                self.thread.start()
                glyph_log("start", "RTS Monitor Thread Started", glyph="Ψ")
            else:
                glyph_log("anomaly", "RTS Monitor already running", glyph="⸸")
        except Exception as e:
            glyph_log("fatal", f"Failed to start RTS Monitor: {e}", glyph="💥")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
            glyph_log("stop", "RTS Monitor Thread Stopped", glyph="Ψ")

# ==================== Monitor Singleton ====================
_monitor_instance = None

def get_monitor_instance():
    global _monitor_instance
    if _monitor_instance is None:
        _monitor_instance = RealTimeMonitor()
    return _monitor_instance