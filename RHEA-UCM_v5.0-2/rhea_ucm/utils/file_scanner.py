# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0                                              ⌬
# ║ ⌬ File: /rhea_ucm/utils/file_scanner.py                                   ⌬
# ║ ⌬ Tier: Sovereign · Glyphset: ⚖ΔΨ⸸                                        ⌬
# ║ ⌬ Description: Real-Time File Signature & Entropy Scanner Module          ⌬
# ╚════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import hashlib
import math
import numpy as np
import json
import threading
import concurrent.futures

from datetime import datetime
from collections import deque

from rhea_ucm.utils.signature_checker import SignatureChecker
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.adaptive_behavior_engine import HeuristicScanner, BehavioralMonitor
from rhea_ucm.utils.logging_setup import append_threat_event

# === NEW: FileGuard + Logging Integration (from real_time_loop.py) ===
from rhea_ucm.utils.file_guard import start_file_guard
import logging

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

MAX_LIGHT_HASH_MB = 100      # Only "light scan" files > this size (MB)
CHUNK_SIZE = 1024 * 1024     # 1MB
MAX_ENTROPY_BYTES = 16*1024*1024  # 16MB max for entropy check

TRUSTED_HASHES_PATH = os.path.join(BASE_DIR, "scan", "signatures", "trusted_hashes.jsonl")
LOG_PATH = os.path.join(BASE_DIR, "logs", "trusted_hashes.log")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
HASH_LOCK = threading.Lock()

# === FileGuard Setup ===
def _setup_file_guard_for_scanner(files_to_protect):
    files_to_protect = [f for f in files_to_protect if os.path.isfile(f)]
    if files_to_protect:
        glyph_log("guard", f"FileGuard watching {files_to_protect}", glyph="🧠")
        def fg_alert(event, file):
            glyph_log("guard_alert", f"FileGuard [{event}] -> {file}", glyph="⚖")
        return start_file_guard(files_to_protect, fg_alert)
    else:
        glyph_log("guard", "No core files found for FileGuard protection (scanner)", glyph="⚖")
        return None

# Activate FileGuard on trusted_hashes.jsonl and log file
file_guard_observer = _setup_file_guard_for_scanner([TRUSTED_HASHES_PATH, LOG_PATH])

# === Logging Handler (same as in real_time_loop.py) ===
logger = logging.getLogger("TrustedHashLogger")
logger.setLevel(logging.INFO)
if not logger.handlers:
    from logging.handlers import RotatingFileHandler
    handler = RotatingFileHandler(LOG_PATH, maxBytes=7000000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)

class TrustedHashCache:
    def __init__(self, path=TRUSTED_HASHES_PATH):
        self.path = path
        self.hash_index = {}  # sha256 -> path
        self._load_existing_hashes()

    # Updated: Enforce quarantine logic (from real_time_loop.py)
    def _load_existing_hashes(self):
        self.hash_index = {}
        total, bad = 0, 0
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                for line in f:
                    total += 1
                    line = line.strip()
                    if not line or line.startswith("#") or line.startswith("ADMIN MOD") or line.startswith("REPLAY_GLYPH_"):
                        bad += 1
                        continue
                    try:
                        rec = json.loads(line)
                        if (
                            isinstance(rec, dict) and
                            set(rec.keys()).issuperset({"path", "sha256"}) and
                            isinstance(rec["path"], str) and
                            isinstance(rec["sha256"], str) and
                            rec["sha256"] and rec["path"]
                        ):
                            self.hash_index[rec["sha256"]] = rec["path"]
                        else:
                            bad += 1
                    except Exception:
                        bad += 1
                        continue
            if total > 0 and bad / total > 0.2:
                quarantine_path = self.path + ".quarantine"
                os.rename(self.path, quarantine_path)
                glyph_log("fatal", f"Trusted hash file corrupted ({bad}/{total} bad lines). Quarantined as {quarantine_path}", glyph="☣")
                self.hash_index = {}
            else:
                glyph_log("trust", f"Loaded {len(self.hash_index)} trusted hashes ({bad} bad/ignored lines)", glyph="✔")
        else:
            glyph_log("signal", "No trusted hash file found. Will start from scratch.", glyph="⚠")

    def is_known(self, sha256, path):
        return self.hash_index.get(sha256) == path

    def add(self, sha256, path, status="trusted"):
        with HASH_LOCK:
            now = datetime.utcnow().isoformat()
            rec = {"path": path, "sha256": sha256, "status": status, "timestamp": now}
            try:
                with open(self.path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec) + "\n")
                logger.info(json.dumps(rec))  # === New: Log every trusted hash entry
                self.hash_index[sha256] = path
            except Exception as e:
                glyph_log("anomaly", f"Failed writing to trusted cache: {e}", glyph="☠")

# Init behavioral/heuristic engines globally
heuristics = HeuristicScanner()
behavior_monitor = BehavioralMonitor(log_dir="logs")
trusted_cache = TrustedHashCache()

def hash_file_by_chunks(path, chunk_size=CHUNK_SIZE):
    """SHA256 hash for any size file, RAM-safe."""
    h = hashlib.sha256()
    total_read = 0
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                h.update(chunk)
                total_read += len(chunk)
        return h.hexdigest(), total_read
    except Exception as e:
        glyph_log("error", f"Failed hashing {path}: {e}", glyph="☣")
        return None, 0

def shannon_entropy_chunks(path, chunk_size=CHUNK_SIZE, max_bytes=MAX_ENTROPY_BYTES):
    """RAM-safe entropy calculation: Only first max_bytes of file."""
    data = bytearray()
    try:
        with open(path, "rb") as f:
            while len(data) < max_bytes:
                chunk = f.read(min(chunk_size, max_bytes - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
        if not data:
            return 0.0
        counts = np.bincount(data)
        probs = counts[np.nonzero(counts)] / float(len(data))
        entropy = -np.sum(probs * np.log2(probs))
        return round(float(entropy), 5)
    except Exception as e:
        glyph_log("error", f"Entropy error {path}: {e}", glyph="☣")
        return 0.0

class FileScanner:
    def __init__(self, signature_checker=None, entropy_window=10, thresh_k=3):
        self.checker = signature_checker or SignatureChecker()
        self.entropy_history = deque(maxlen=entropy_window)
        self.slope_history = deque(maxlen=entropy_window)
        self.accel_history = deque(maxlen=entropy_window)
        self.adaptive_thresh_history = deque(maxlen=entropy_window)
        self.alert_history = deque(maxlen=entropy_window)
        self.entropy_window = entropy_window
        self.thresh_k = thresh_k

    def scan_file(self, file_path, deep=False):
        try:
            file_size = os.path.getsize(file_path)
            meta = {
                "size": file_size,
                "sha256": None,
                "file_path": file_path
            }
            if not deep and file_size > MAX_LIGHT_HASH_MB * 1024 * 1024:
                glyph_log("alert", f"Skipped heavy scan (> {MAX_LIGHT_HASH_MB} MB): {file_path}", glyph="⏭")
                return False, meta, None, 0.0, 0.0
            glyph_log("signal", f"START scan {'deep' if deep else 'light'}: {file_path} ({file_size//1024//1024}MB)", glyph="Ψ")
            sha, _ = hash_file_by_chunks(file_path)
            entropy = shannon_entropy_chunks(file_path)
            # --- Real-time trust cache check and update ---
            in_cache = trusted_cache.is_known(sha, file_path) if sha else False
            # Signature detection
            is_known = in_cache or (
                self.checker.check_signature_by_path(file_path)
                if hasattr(self.checker, "check_signature_by_path") else False
            )
            # Write to cache if new hash
            if not in_cache and sha:
                trusted_cache.add(sha, file_path, status="trusted" if is_known else "untrusted")
            hash_set = {"sha256": sha, "size": file_size}
            # Heuristics/Behavioral trust (add per file path)
            heur_score = heuristics.scan_entity(
                entity_id=file_path,
                signal_entropy=entropy or 0.0,
                delta=0.0,
                glyph="Ψ"
            )
            behavior_monitor.log_behavioral_event(
                entity_id=file_path,
                action="scan_deep" if deep else "scan_light",
                meta={"entropy": entropy, "known": is_known, "size": file_size}
            )
            threat_idx = behavior_monitor.behavioral_threat_index(file_path)
            # Make sure 'alert' is always defined for logging (default to False if not calculated yet)
            alert = False

            glyph_log(
                "trust" if is_known else "alert",
                f"Scan ⧊ {os.path.basename(file_path)} | SHA256: {(sha or '?')[:12]}... | Entropy={entropy:.3f} | Size={file_size//1024//1024}MB | Heur={heur_score:.2f} | Behav={threat_idx:.2f} | Known={is_known} | Cache={in_cache}",
                glyph="✔" if is_known else "☣"
            )
              
            # Log the threat event for the Threat Dashboard
            threat_event = {
                "timestamp": datetime.now().isoformat(),
                "event_type": "file",
                "src": file_path,  # For dashboard display
                "path": file_path, # For legacy/compat display
                "sha256": sha,
                "known": is_known,
                "severity": "critical" if not is_known else "info",
                "entropy": entropy,
                "alert": alert,
                "description": f"File scan: {os.path.basename(file_path)}"
            }
            append_threat_event(threat_event)
            return is_known, hash_set, entropy, heur_score, threat_idx

        except Exception as e:
            glyph_log("anomaly", f"Error reading file {file_path}: {e}", glyph="☠")
            return False, {}, 0.0, 0.0, 0.0

    def scan_directory(self, base_path, include_paths=None, exclude_paths=None,
                      include_ext=None, exclude_ext=None, deep_pass=False):
        files_to_scan = []
        total_files = 0
        for root, _, files in os.walk(base_path):
            if exclude_paths and any(os.path.abspath(root).startswith(os.path.abspath(p)) for p in exclude_paths):
                glyph_log("signal", f"Skipping directory: {root}", glyph="⏭")
                continue
            for name in files:
                full_path = os.path.join(root, name)
                glyph_log("signal", f"Found file: {full_path}", glyph="Ψ")
                if include_ext and not any(name.lower().endswith(ext) for ext in include_ext):
                    continue
                if exclude_ext and any(name.lower().endswith(ext) for ext in exclude_ext):
                    continue
                files_to_scan.append(full_path)
                total_files += 1

        glyph_log("signal", f"Total files queued for scan: {total_files}", glyph="Ψ")

        max_workers = max(2, os.cpu_count() or 4)
        suspicious = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            for path, result in zip(files_to_scan, executor.map(lambda fp: self.scan_file(fp, deep=deep_pass), files_to_scan)):
                is_known, hashes, entropy, heur_score, threat_idx = result
                file_size = hashes.get("size", 0)
                self.entropy_history.append(entropy or 0.0)
                slope, accel, adaptive_thresh, alert = None, None, None, False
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
                    alert = (entropy or 0.0) < adaptive_thresh
                    self.alert_history.append(alert)
                    if alert:
                        glyph_log("alert", f"Entropy anomaly in {path}: {entropy:.4f} < thresh {adaptive_thresh:.4f}", glyph="⚡")
                yield {
                    "path": path,
                    "known": is_known,
                    "hashes": hashes,
                    "entropy": entropy,
                    "heuristics_trust": heur_score,
                    "behavioral_threat": threat_idx,
                    "entropy_slope": slope,
                    "entropy_acceleration": accel,
                    "adaptive_thresh": adaptive_thresh,
                    "entropy_alert": alert,
                    "deep_scan": deep_pass
                }
                if not deep_pass and (hashes.get("sha256") is None) and file_size > MAX_LIGHT_HASH_MB * 1024 * 1024:
                    suspicious.append(path)

        glyph_log("debug", f"Completed directory scan (streamed): {len(files_to_scan)} files processed.", glyph="Ψ")

        # Deep scan pass if requested (for flagged files only, one at a time to avoid RAM build-up)
        if not deep_pass and suspicious:
            glyph_log("alert", f"Initiating deep scan on {len(suspicious)} large files.", glyph="⚠")
            for path in suspicious:
                result = self.scan_file(path, deep=True)
                is_known, hashes, entropy, heur_score, threat_idx = result
                yield {
                    "path": path,
                    "known": is_known,
                    "hashes": hashes,
                    "entropy": entropy,
                    "heuristics_trust": heur_score,
                    "behavioral_threat": threat_idx,
                    "deep_scan": True
                }

# Standalone invocation test
if __name__ == "__main__":
    import sys
    scanner = FileScanner()
    base = sys.argv[1] if len(sys.argv) > 1 else "C:\\"
    print(f"Scanning: {base}")
    total = 0
    for result in scanner.scan_directory(
        base_path=base,
        include_paths=[],
        exclude_paths=[
            "C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)",
            "C:\\ProgramData", "C:\\$Recycle.Bin", "C:\\Users\\south\\AppData"
        ],
        include_ext=[".exe", ".dll", ".py"],
        exclude_ext=[".log", ".tmp"]
    ):
        print(result)
        total += 1
    print(f"Completed! {total} files scanned.")