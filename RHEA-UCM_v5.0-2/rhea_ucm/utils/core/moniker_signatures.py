# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: /rhea_ucm/utils/core/moniker_signatures.py                      ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404            ║
# ║ ⌬ Description: Symbolic Moniker Core · Glyph Logging Engine             ║
# ╚══════════════════════════════════════════════════════════════════════════╝

import os
import sys
import logging
from datetime import datetime
from rich.console import Console
from rich.text import Text

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


# ════════════════════════════════════════════════════════════════════════
# GLYPHSET — Symbol Definitions for Entropy, Trust, and Recursive States
# ════════════════════════════════════════════════════════════════════════

GLYPHSET = {
    "entropy": "Δ",
    "trust_gain": "⚖",
    "trust_loss": "⸸",
    "anomaly": "☣",
    "signal": "Ψ",
    "emergent": "🧠",
    "phase_lock": "♇",
    "regulation": "⟳",
    "adaptive": "♻",
    "recursive": "⌬",
    "bayesian": "⧊",
    "pluto_lock": "♇🜨",
    "fatal": "💥",
    "termination": "☯",
    "injection": "🦢",
    "introspect": "✫",
    "wipe": "⭸",
    "init": "Ψ",
    "error": "☣"
}

# ════════════════════════════════════════════════════════════════════════
# GLOBAL LOGGER INITIALIZATION
# ════════════════════════════════════════════════════════════════════════

LOG_PATH = "logs/interpreter.log"
os.makedirs("logs", exist_ok=True)

global_logger = logging.getLogger("interpreter")
global_logger.setLevel(logging.INFO)

if not global_logger.handlers:
    fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
    formatter = logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S")
    fh.setFormatter(formatter)
    global_logger.addHandler(fh)

console = Console()

# ════════════════════════════════════════════════════════════════════════
# LOGGING WRAPPER — Glyph-Based Logger
# ════════════════════════════════════════════════════════════════════════

def glyph_log(event_type: str, message, glyph: str = None, phase: str = "", color: str = None):
    """Log with symbolic prefix and glyph to console and file, styled per ZVLP standard.
    Handles any type of 'message', including dict, bool, or custom objects.
    """
    from json import dumps as _json_dumps

    symbol = GLYPHSET.get(event_type, glyph or "?")
    timestamp = datetime.now().strftime("%H:%M:%S")

    # Stringify 'message' robustly (JSON if dict, str if not)
    if isinstance(message, (dict, list, tuple)):
        try:
            msg_str = _json_dumps(message, default=str)
        except Exception:
            msg_str = str(message)
    elif isinstance(message, bool):
        msg_str = str(message)
    else:
        try:
            msg_str = str(message)
        except Exception:
            msg_str = repr(message)

    full_message = f"{timestamp} :: [{symbol}] ({event_type.upper()}) {msg_str} {phase}".strip()

    # ════════════════ ZVLP color map as before ═══════════════════
    color_map = {
        "entropy": "#00ffff", "signal": "#00ffff", "init": "#00ffff", "adaptive": "#00ffff",
        "introspect": "#00ffff", "recursive": "#00ffff", "regulation": "#00ffff", "emergent": "#00ffff",
        "phase_lock": "#00ff00", "trust_gain": "#33FF99", "trust_loss": "purple",
        "fatal": "#ff0033", "anomaly": "#ff6600", "error": "red", "bayesian": "#FFD700",
        "injection": "#66ccff", "termination": "#9999ff", "wipe": "#aaaaaa", "pluto_lock": "#cc66ff"
    }
    resolved_color = color_map.get(event_type.lower(), color or "#00ffff")

    # Styled terminal output
    try:
        styled = Text(full_message, style=resolved_color)
        console.print(styled)
    except Exception:
        print(full_message)

    # File logging
    try:
        global_logger.info(f"[{symbol}] ({event_type.upper()}) {msg_str}")
    except Exception as e:
        # If for ANY reason this fails, print the reason to stderr for diagnostics
        print(f"[✖ LOGGING ERROR] Failed to log entry: {e} | {repr(msg_str)}")

# ════════════════════════════════════════════════════════════════════════
# SIGNATURE BLOCK — Footer Moniker
# ════════════════════════════════════════════════════════════════════════

def get_footer():
    return (
        "\n"
        "█████████® 2025 PAUL M. ROE / ENIGMATICGLITCH ███████████████████████████\n"
        "█ LICENSED TIER: ZADEIAN-SOVEREIGN | PAT. PEND. #63/796,404               █\n"
        "█ SYMBOLIC INTERFACE ACTIVE | SFI · RUM · PMR · UWC · ADO               █\n"
        "█ ♇🧙‍♂️♏ Trust is not given. It is oscillated into being.               █\n"
        "▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀\n"
    )

# ════════════════════════════════════════════════════════════════════════
# SELF-TEST
# ════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    glyph_log("entropy", "Entropy spike detected at runtime", glyph="Δ", color="#ff00ff")
    glyph_log("phase_lock", "Phase-lock initialized successfully", glyph="♇", color="#00ff00")
    print(get_footer())
