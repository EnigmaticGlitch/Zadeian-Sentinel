# ╔═════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ RHEA-UCM v5.0 — Entropy + AES Benchmark Module                            ║
# ║ ⌬ File: /rhea_ucm/benchmark/entropy_benchmark.py                            ║
# ║ ⌬ Tier: Sovereign · Glyphset: ⛓⚡Δ🧠                                          ║
# ║ ⌬ Description: System entropy profiling + AES-256 EAX benchmark             ║
# ╚═════════════════════════════════════════════════════════════════════════════╝

import time
import hashlib
import psutil
import numpy as np
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from scipy.stats import entropy as scipy_entropy

def system_entropy_sample():
    """Estimate entropy using CPU %, memory %, and high-res jitter."""
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory().percent
    jitter = time.perf_counter() % 1
    sample = f"{cpu:.2f}{mem:.2f}{jitter:.8f}".encode()
    values, counts = np.unique(list(sample), return_counts=True)
    return round(scipy_entropy(counts, base=2), 5)

def benchmark_aes_eax(iterations=1000, data_size=4096):
    key = get_random_bytes(32)  # AES-256
    total_time = 0.0

    for _ in range(iterations):
        cipher = AES.new(key, AES.MODE_EAX)
        data = get_random_bytes(data_size)
        start = time.perf_counter()
        cipher.encrypt(data)
        total_time += time.perf_counter() - start

    ops_per_sec = iterations / total_time
    entropy = system_entropy_sample()
    return {
        "label": "AES-256 EAX",
        "ops_per_sec": round(ops_per_sec, 2),
        "entropy_bits": entropy,
        "data_size": data_size,
        "iterations": iterations
    }

def run_entropy_benchmark_suite():
    results = []
    results.append(benchmark_aes_eax())
    return results

# Optional CLI run
if __name__ == "__main__":
    for result in run_entropy_benchmark_suite():
        print(result)
