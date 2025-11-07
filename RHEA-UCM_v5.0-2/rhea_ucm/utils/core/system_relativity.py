# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 — System Relativity Benchmark                    ⌬
# ⌬ File: /rhea_ucm/utils/core/system_relativity.py                             ⌬
# ⌬ Benchmarks runtime “physics constants” for adaptive system calibration      ⌬
# ╚══════════════════════════════════════════════════════════════════════════════╝

import os
import sys
import time
import platform
import json
import multiprocessing
import psutil
import numpy as np
from datetime import datetime

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

LOGS_DIR = os.path.join(BASE_DIR, "logs")

def benchmark_speed_of_light():
    arr = np.zeros(10_000_000, dtype=np.float64)
    t0 = time.perf_counter()
    arr += 1
    t1 = time.perf_counter()
    elements_per_sec = 10_000_000 / max(t1 - t0, 1e-8)
    return elements_per_sec

def benchmark_gravitational_constant():
    temp_file = os.path.join(LOGS_DIR, "bench_grav.tmp")
    try:
        t0 = time.perf_counter()
        with open(temp_file, "wb") as f:
            f.write(b"0" * 10_000_000)
        t1 = time.perf_counter()
        io_speed = 10_000_000 / max(t1 - t0, 1e-8)
        return 1 / io_speed if io_speed > 0 else float('inf')
    finally:
        try:
            os.remove(temp_file)
        except Exception:
            pass

def benchmark_event_horizon():
    sys.setrecursionlimit(20000)
    def deep_call(n):
        if n == 0:
            return time.perf_counter()
        return deep_call(n-1)
    t0 = time.perf_counter()
    max_depth = 0
    try:
        for depth in range(1, 2000):
            t1 = deep_call(depth)
            if (t1 - t0) > 0.2:  # 200ms threshold
                max_depth = depth
                break
    except Exception:
        pass
    return max_depth

def gather_system_constants():
    constants = {
        "timestamp": datetime.now().isoformat(),
        "platform": platform.platform(),
        "cpu_cores": multiprocessing.cpu_count(),
        "ram_gb": round(psutil.virtual_memory().total / 1e9, 2),
        "speed_of_light": benchmark_speed_of_light(),
        "gravitational_constant": benchmark_gravitational_constant(),
        "event_horizon": benchmark_event_horizon(),
    }
    return constants

def log_system_constants():
    os.makedirs(LOGS_DIR, exist_ok=True)
    metrics = gather_system_constants()
    fname = f"system_constants_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    fpath = os.path.join(LOGS_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print(f"[SYSTEM-RELATIVITY] Logged system constants to {fpath}")
    return metrics

def get_latest_system_constants():
    """
    Returns the latest system constants as a dict.
    If no constants file is found, runs a benchmark.
    """
    files = sorted(
        [f for f in os.listdir(LOGS_DIR) if f.startswith("system_constants_") and f.endswith(".json")],
        reverse=True
    )
    if files:
        with open(os.path.join(LOGS_DIR, files[0]), "r", encoding="utf-8") as f:
            return json.load(f)
    # If not found, run a new benchmark
    return log_system_constants()

# Optional: run automatically if main
if __name__ == "__main__":
    log_system_constants()
