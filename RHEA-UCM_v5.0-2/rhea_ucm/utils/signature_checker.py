# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel v5.0 — Polyphasic Signature Checker Module       ⌬
# ║ ⌬ File: /rhea_ucm/utils/signature_checker.py                            ⌬
# ║ ⌬ Features: Contextual Trust/Blacklist | Adaptive Pattern Hashing        ⌬
# ║ ⌬ Author: EnigmaticGlitch ♇🧙‍♂️♏ · © 2025 · All Rights Reserved         ⌬
# ╚════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import hashlib
import json
import logging
import threading
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.file_guard import start_file_guard

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

DEFAULT_SIGNATURE_FILE = os.path.join(BASE_DIR, "logs", "network", "net_signatures.json")
DEFAULT_SIGNATURE_DIR = os.path.join(BASE_DIR, "scan", "signatures")

SIG_LOG_PATH = os.path.join(BASE_DIR, "logs", "signatures.log")
os.makedirs(os.path.dirname(SIG_LOG_PATH), exist_ok=True)
logger = logging.getLogger("SignatureLogger")
logger.setLevel(logging.INFO)
if not logger.handlers:
    from logging.handlers import RotatingFileHandler
    handler = RotatingFileHandler(SIG_LOG_PATH, maxBytes=3000000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)

def _setup_file_guard_signature(files):
    files_to_protect = [os.path.abspath(f) for f in files if os.path.isfile(f)]
    if files_to_protect:
        glyph_log("guard", f"FileGuard watching {files_to_protect}", glyph="🧠")
        def fg_alert(event, file):
            glyph_log("guard_alert", f"FileGuard [{event}] -> {file}", glyph="⚖")
        return start_file_guard(files_to_protect, fg_alert)
    else:
        glyph_log("guard", "No files found for signature FileGuard", glyph="⚖")
        return None

def entropy_band(entropy: float):
    if entropy < 4: return 'L'
    elif entropy < 6: return 'M'
    else: return 'H'

def packet_pattern_tuple(pkt_dict: dict):
    src = pkt_dict.get("src", "")
    dst = pkt_dict.get("dst", "")
    proto = pkt_dict.get("proto", "").split(" ")[-1]
    length = str(pkt_dict.get("length", ""))
    eb = entropy_band(pkt_dict.get("entropy", 0))
    return (src, dst, proto, length, eb)

def pattern_hash(pattern_tuple):
    patstr = "|".join(str(x) for x in pattern_tuple)
    return hashlib.sha256(patstr.encode()).hexdigest()

class SignatureChecker:
    def __init__(self, signature_path=DEFAULT_SIGNATURE_FILE, signature_dir=DEFAULT_SIGNATURE_DIR):
        self.signature_path = os.path.abspath(signature_path)
        self.signature_dir = os.path.abspath(signature_dir)
        self.trusted_path = os.path.join(self.signature_dir, "trusted_db.jsonl")
        self.blacklist_path = os.path.join(self.signature_dir, "blacklist_db.jsonl")

        self.trusted_patterns = set()
        self.blacklist_patterns = set()
        self.trusted_hashes = set()   # Only for file scans
        self.blacklist_hashes = set() # Only for file scans
        self.baseline_patterns = set()
        self._lock = threading.Lock()

        _setup_file_guard_signature([self.signature_path, self.trusted_path, self.blacklist_path])
        self._ensure_signature_file()
        self._load_trusted_and_blacklist()

    def _ensure_signature_file(self):
        folder = os.path.dirname(self.signature_path)
        os.makedirs(folder, exist_ok=True)
        if not os.path.isfile(self.signature_path):
            with open(self.signature_path, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2)
            glyph_log("init", f"Created new runtime signature file → {self.signature_path}", glyph="♻")
            logger.info(f"Created new runtime signature file → {self.signature_path}")

    def _load_trusted_and_blacklist(self):
        self.trusted_patterns.clear()
        self.trusted_hashes.clear()
        self.blacklist_patterns.clear()
        self.blacklist_hashes.clear()
        self.baseline_patterns.clear()
        # Trusted patterns (network) & hashes (file)
        if os.path.exists(self.trusted_path):
            with open(self.trusted_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line.strip())
                        if "pattern" in obj:
                            self.trusted_patterns.add(obj["pattern"])
                            if obj.get("baseline"):
                                self.baseline_patterns.add(obj["pattern"])
                        elif "sha256" in obj:
                            self.trusted_hashes.add(obj["sha256"])
                    except Exception:
                        continue
        # Blacklist (patterns and hashes)
        if os.path.exists(self.blacklist_path):
            with open(self.blacklist_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line.strip())
                        if "pattern" in obj:
                            self.blacklist_patterns.add(obj["pattern"])
                        elif "sha256" in obj:
                            self.blacklist_hashes.add(obj["sha256"])
                    except Exception:
                        continue
        glyph_log("signal", f"Loaded {len(self.trusted_patterns)} trusted patterns, "
                            f"{len(self.trusted_hashes)} trusted hashes, "
                            f"{len(self.blacklist_patterns)} blacklisted patterns, "
                            f"{len(self.blacklist_hashes)} blacklisted hashes.", glyph="📖")
        logger.info(f"Loaded trust/blacklist: {len(self.trusted_patterns)} patterns, {len(self.trusted_hashes)} hashes, "
                    f"{len(self.blacklist_patterns)} bl patterns, {len(self.blacklist_hashes)} bl hashes.")

    def _save_jsonl_set(self, path, item_set, key_name, baseline_set=None):
        with open(path, "w", encoding="utf-8") as f:
            for v in sorted(item_set):
                entry = {key_name: v}
                if baseline_set is not None and v in baseline_set:
                    entry["baseline"] = True
                f.write(json.dumps(entry) + "\n")

    def check_signature(self, raw_bytes: bytes, pkt_dict: dict = None, is_file=False) -> dict:
        digest = hashlib.sha256(raw_bytes).hexdigest()
        # Default: network path (not file) → trust/blacklist by pattern only
        pattern_status = "unknown"
        pattern_val = None
        pattern_baseline = False
        if pkt_dict is not None:
            pat = pattern_hash(packet_pattern_tuple(pkt_dict))
            if pat in self.trusted_patterns:
                pattern_status = "trusted"
                pattern_val = pat
                pattern_baseline = pat in self.baseline_patterns
            elif pat in self.blacklist_patterns:
                pattern_status = "blacklisted"
                pattern_val = pat

        sha_status = "unknown"
        if is_file:
            if digest in self.trusted_hashes:
                sha_status = "trusted"
            elif digest in self.blacklist_hashes:
                sha_status = "blacklisted"

        return {
            "sha_status": sha_status,
            "pattern_status": pattern_status,
            "pattern_baseline": pattern_baseline,
            "sha256": digest,
            "pattern": pattern_val
        }

    def trust_pattern(self, pkt_dict, baseline=False):
        pat = pattern_hash(packet_pattern_tuple(pkt_dict))
        with self._lock:
            self.trusted_patterns.add(pat)
            if baseline:
                self.baseline_patterns.add(pat)
            self._save_jsonl_set(self.trusted_path, self.trusted_patterns, "pattern", self.baseline_patterns)
            glyph_log("trust_gain", f"Pattern {pat[:12]}... → now trusted{' (baseline)' if baseline else ''}", glyph="✔")
            logger.info(f"Pattern {pat[:12]}... → now trusted{' (baseline)' if baseline else ''}")

    def blacklist_pattern(self, pkt_dict):
        pat = pattern_hash(packet_pattern_tuple(pkt_dict))
        with self._lock:
            self.blacklist_patterns.add(pat)
            self._save_jsonl_set(self.blacklist_path, self.blacklist_patterns, "pattern")
            glyph_log("trust_loss", f"Pattern {pat[:12]}... → blacklisted", glyph="☣")
            logger.info(f"Pattern {pat[:12]}... → blacklisted")

    # SHA256 trust/blacklist: file mode only!
    def trust_sha(self, sha, baseline=False):
        with self._lock:
            self.trusted_hashes.add(sha)
            self._save_jsonl_set(self.trusted_path, self.trusted_hashes, "sha256")
            glyph_log("trust_gain", f"SHA {sha[:12]}... → now trusted", glyph="✔")
            logger.info(f"SHA {sha[:12]}... → now trusted")

    def blacklist_sha(self, sha):
        with self._lock:
            self.blacklist_hashes.add(sha)
            self._save_jsonl_set(self.blacklist_path, self.blacklist_hashes, "sha256")
            glyph_log("trust_loss", f"SHA {sha[:12]}... → blacklisted", glyph="☣")
            logger.info(f"SHA {sha[:12]}... → blacklisted")

    def clear(self):
        with self._lock:
            self.trusted_patterns.clear()
            self.trusted_hashes.clear()
            self.blacklist_patterns.clear()
            self.blacklist_hashes.clear()
            self.baseline_patterns.clear()
            self._save_jsonl_set(self.trusted_path, [], "pattern")
            self._save_jsonl_set(self.blacklist_path, [], "pattern")
        glyph_log("anomaly", "Signature sets cleared", glyph="♻")
        logger.warning("Signature sets cleared")

    @staticmethod
    def hash_variants(raw_bytes: bytes) -> dict:
        return {
            "md5": hashlib.md5(raw_bytes).hexdigest(),
            "sha1": hashlib.sha1(raw_bytes).hexdigest(),
            "sha256": hashlib.sha256(raw_bytes).hexdigest()
        }

    @classmethod
    def from_bytes(cls, raw_bytes: bytes, path=DEFAULT_SIGNATURE_FILE, is_file=False):
        checker = cls(path)
        return checker.check_signature(raw_bytes, is_file=is_file)

    # === Baseline trust for network: pattern only ===
    def baseline_trust(self, pkt_dict):
        """Add only pattern as baseline trusted for network traffic."""
        self.trust_pattern(pkt_dict, baseline=True)
        glyph_log("baseline", f"Baseline trust: pattern {packet_pattern_tuple(pkt_dict)}", glyph="⚡")