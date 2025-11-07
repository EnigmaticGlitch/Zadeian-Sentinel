# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ®  2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.            ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: /rhea_ucm/utils/logging_setup.py                                ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏                                     ║
# ║ ⌬ Description: Centralized Logging System                               ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import json
import logging
import numpy as np
from datetime import datetime

# Frozen path compatibility (Nuitka, PyInstaller, etc.)
if getattr(sys, 'frozen', False):
    # Correct: Use the directory of the running executable!
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ════════════════════════════════════════════════════════════════════════════
# TIMESTAMPED SESSION LOG FOLDERS
# ════════════════════════════════════════════════════════════════════════════

def get_log_dir(base="logs", session_prefix="RTS"):
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = os.path.join(BASE_DIR, base, f"{session_prefix}_{now}")
    os.makedirs(log_dir, exist_ok=True)
    return log_dir

# ════════════════════════════════════════════════════════════════════════════
# LOGGER FACTORY — Per-module or session-based logger
# ════════════════════════════════════════════════════════════════════════════

def setup_logger(name, log_dir, logfile=None):
    if not logfile:
        logfile = name
    full_path = os.path.join(log_dir, f"{logfile}.log")
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers
    if any(isinstance(h, logging.FileHandler) and h.baseFilename == full_path for h in logger.handlers):
        return logger

    file_handler = logging.FileHandler(full_path, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(file_handler)

    return logger

# ════════════════════════════════════════════════════════════════════════════
# GLOBAL LOGGING INIT (MAIN EXECUTION ENTRY POINT)
# ════════════════════════════════════════════════════════════════════════════

def initialize_global_logging():
    """
    Used when `Zadeian-RHEA_Sentinel.py` is launched standalone.
    Creates a unique interpreter log and sets base logging level.
    """
    log_dir = os.path.join(BASE_DIR, "logs")
    os.makedirs(log_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = os.path.join(log_dir, f"interpreter_{timestamp}.log")

    logging.basicConfig(
        filename=log_file,
        filemode="a",
        format="%(asctime)s [%(levelname)s] %(message)s",
        level=logging.INFO
    )

    print(f"[INIT] Global logging initialized: {log_file}")
    logging.info("🌐 Global logging initialized by initialize_global_logging().")

THREAT_EVENT_LOG = os.path.join(BASE_DIR, "logs", "threat_events.jsonl")
os.makedirs(os.path.dirname(THREAT_EVENT_LOG), exist_ok=True)

def append_threat_event(event: dict):
    try:
        logger = setup_logger("threat_event", os.path.dirname(THREAT_EVENT_LOG))
        logger.info(f"ThreatEvent: {make_json_serializable(event)}")
        # Machine-readable .jsonl
        event_serializable = make_json_serializable(event)
        with open(THREAT_EVENT_LOG, "a", encoding="utf-8") as f:
            json.dump(event_serializable, f)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
    except Exception as e:
        try:
            from rhea_ucm.utils.core.moniker_signatures import glyph_log
            glyph_log("anomaly", f"Failed to append threat event: {e}", glyph="☣")
        except Exception:
            print(f"[ERROR] Failed to append threat event: {e}")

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