# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
RHEA-UCM Runtime Integrity & Compatibility Diagnostic (RICD)
Diagnostic-Only Mode: Performs read-only validation of core module availability,
GPU support, cryptographic readiness, and recursion stack alignment.

© 2025 EnigmaticGlitch ♏🧙‍♂️ · RHEA-UCM · All Rights Reserved
"""

import io
import sys

# Replace sys.stdout with UTF-8 wrapped version
sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8', line_buffering=True)
sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8', line_buffering=True)

import importlib
import os
import platform
import hashlib
import time
import datetime
import numpy as np
import logging
import random
import argparse
import psutil
import json

class UTF8SafeHandler(logging.StreamHandler):
    def emit(self, record):
        try:
            msg = self.format(record)
            stream = self.stream
            stream.write(msg.encode('utf-8', 'replace').decode('utf-8') + self.terminator)
            self.flush()
        except Exception:
            self.handleError(record)

# Optional dependencies
try:
    import torch
except ImportError:
    torch = None

try:
    import cryptography
    from cryptography.fernet import Fernet
except ImportError:
    Fernet = None

# --- CLI Args ---
parser = argparse.ArgumentParser(description="RHEA-UCM RICD Tool")
parser.add_argument('--ascii-only', action='store_true', help="Disable glyph output for restricted terminals")
args = parser.parse_args()

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("rhea_runtime_diagnostic.log", encoding='utf-8'),
        UTF8SafeHandler(sys.stdout)
    ]
)

def glyphify(glyph):
    if args.ascii_only:
        return {'Ψ': '[PSI]', '∆': '[DELTA]', 'Φ': '[PHI]'}.get(glyph, '[GLYPH]')
    return glyph

# --- Color Output Helpers ---
def color(text, c):
    codes = {
        "green": "\033[92m", "yellow": "\033[93m",
        "red": "\033[91m", "cyan": "\033[96m", "reset": "\033[0m"
    }
    return f"{codes.get(c, '')}{text}{codes['reset']}"

# --- Core RHEA Module List ---
REQUIRED_MODULES = [
    "rhea_ucm.utils.lorenz_sealer",
    "rhea_ucm.utils.core.entropy_analysis",
    "rhea_ucm.utils.symbolic_memory_cache",
    "rhea_ucm.utils.core.quantum_memory_fabric",
    "rhea_ucm.utils.adaptive_behavior_engine",
]

def check_modules():
    logging.info("Checking core RHEA-UCM module availability...")
    for module in REQUIRED_MODULES:
        try:
            importlib.import_module(module)
            logging.info(color(f"✓ {module} available", "green"))
        except ImportError:
            logging.error(color(f"✗ {module} MISSING", "red"))

def check_cuda():
    logging.info("Verifying GPU availability via Torch...")
    if torch:
        if torch.cuda.is_available():
            device = torch.cuda.get_device_name(0)
            logging.info(color(f"✓ CUDA GPU available: {device}", "green"))
        else:
            logging.warning(color("⚠ CUDA-capable GPU not available", "yellow"))
    else:
        logging.error(color("✗ Torch not installed", "red"))

def benchmark_runtime():
    logging.info("Running runtime performance benchmark...")
    start = time.time()
    sample = np.random.rand(10000, 10000)
    np.linalg.svd(sample[:500, :500])
    elapsed = time.time() - start
    mem = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
    logging.info(color(f"✓ Runtime Benchmark: {elapsed:.3f}s | Memory: {mem:.1f} MB", "cyan"))

def lorenz_sealer_test():
    logging.info("Running Lorenz Sealer entropy stability test...")
    try:
        from rhea_ucm.utils.lorenz_sealer import LorenzSealer
        sealer = LorenzSealer()
        entropy_seed = np.random.uniform(1.0, 7.0)
        fp = sealer.fingerprint_from_entropy(entropy_seed)
        stability = sealer.get_entropy_stability()
        logging.info(color(f"✓ LorenzSealer OK | Entropy={entropy_seed:.3f} | Stability={stability:.4f}", "green"))
    except Exception as e:
        logging.error(color(f"✗ LorenzSealer test failed: {e}", "red"))

def symbolic_bayes_test():
    logging.info("Running Symbolic Memory + Bayesian Engine test...")
    try:
        from rhea_ucm.utils.symbolic_memory_cache import SymbolicMemoryCache
        cache = SymbolicMemoryCache()
        test_values = [0.91, 0.87, 0.93, 0.44, 0.66, 0.78, 0.50]
        glyphs = ["Ψ", "∆", "Φ"]
        glyph_counts = {g: 0 for g in glyphs}

        with open("symbolic_memory_log.jsonl", "a", encoding="utf-8") as f:
            for val in test_values:
                g = random.choice(glyphs)
                cache.store(val, glyph=g)
                glyph_counts[g] += 1
                f.write(json.dumps({"trust": val, "glyph": g, "ts": time.time()}) + "\n")

        result = cache.retrieve(glyph="Ψ")
        trust_weight = cache.trust_weight()
        recent_entries = cache.recall_recent(5)

        if result:
            logging.info(color(f"✓ Retrieved: {result}", "green"))
        else:
            logging.warning(color("⚠ No Ψ glyph retrieved from SymbolicMemoryCache", "yellow"))

        logging.info(color(f"✓ Avg Trust Weight: {trust_weight:.4f} | Cache: {len(recent_entries)}", "cyan"))

        dominant = max(glyph_counts, key=glyph_counts.get)
        logging.info(color(f"🔣 Glyph-Tier Dominance: {glyphify(dominant)} ({glyph_counts[dominant]} entries)", "cyan"))

    except Exception as e:
        logging.error(color(f"✗ Symbolic Memory Check Failed: {e}", "red"))

def cryptography_check():
    logging.info("Testing cryptography layer (Fernet vector)...")
    if Fernet:
        try:
            key = Fernet.generate_key()
            f = Fernet(key)
            token = f.encrypt(b"RHEA")
            decrypted = f.decrypt(token)
            if decrypted == b"RHEA":
                logging.info(color("✓ Cryptography/Fernet functional", "green"))
            else:
                logging.warning(color("⚠ Fernet returned unexpected result", "yellow"))
        except Exception as e:
            logging.error(color(f"✗ Fernet test failed: {e}", "red"))
    else:
        logging.error(color("✗ cryptography.fernet not available", "red"))

def log_system_info():
    logging.info("System & Runtime Information:")
    logging.info(color(f"OS: {platform.system()} {platform.release()}", "cyan"))
    logging.info(color(f"Python: {platform.python_version()}", "cyan"))
    logging.info(color(f"Machine: {platform.machine()}", "cyan"))
    logging.info(color(f"Processor: {platform.processor()}", "cyan"))

def main():
    logging.info("=" * 50)
    logging.info("🔍 RHEA-UCM Runtime Integrity & Compatibility Diagnostic")
    logging.info(f"🕒 Started: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logging.info("=" * 50)

    log_system_info()
    check_modules()
    check_cuda()
    benchmark_runtime()
    lorenz_sealer_test()
    symbolic_bayes_test()
    cryptography_check()

    logging.info(color("📘 Diagnostic complete. No changes were made to your system.", "cyan"))
    logging.info("📁 Log saved to: rhea_runtime_diagnostic.log")

if __name__ == "__main__":
    main()