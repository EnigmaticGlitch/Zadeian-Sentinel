# ╔═════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ RHEA-UCM v5.0 · Crypto Benchmark Suite                                   ║
# ║ ⌬ File: /rhea_ucm/utils/benchmarking/crypto_benchmark.py                   ║
# ║ ⌬ Tier: Sovereign · Glyphset: ⛓⚡Δ🧠                                          ║
# ║ ⌬ Description: AES-256 EAX benchmark + entropy profiling                    ║
# ╚═════════════════════════════════════════════════════════════════════════════╝

import time
import psutil
import numpy as np
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from scipy.stats import entropy as scipy_entropy


def _system_entropy_snapshot():
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory().percent
    jitter = time.perf_counter() % 1
    entropy_vector = f"{cpu:.2f}-{mem:.2f}-{jitter:.8f}".encode()
    values, counts = np.unique(list(entropy_vector), return_counts=True)
    return round(scipy_entropy(counts, base=2), 5)


def benchmark_aes_eax(iterations=1000, payload_size=4096):
    key = get_random_bytes(32)  # AES-256
    total_time = 0.0

    for _ in range(iterations):
        cipher = AES.new(key, AES.MODE_EAX)
        data = get_random_bytes(payload_size)
        start = time.perf_counter()
        cipher.encrypt(data)
        total_time += time.perf_counter() - start

    ops_per_sec = iterations / total_time
    entropy_val = _system_entropy_snapshot()
    return {
        "label": "AES-256 EAX",
        "ops_per_sec": round(ops_per_sec, 2),
        "entropy_bits": entropy_val,
        "data_size": payload_size,
        "iterations": iterations
    }


def run_crypto_benchmarks():
    print("🔐 Running AES-256 EAX benchmark...")
    aes_result = benchmark_aes_eax()
    return aes_result


if __name__ == "__main__":
    result = run_crypto_benchmarks()
    for k, v in result.items():
        print(f"{k}: {v}")
