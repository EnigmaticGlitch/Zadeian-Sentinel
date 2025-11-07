import time
import numpy as np
import logging
import os
from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

# Setup logger
log_dir = os.path.join(os.getcwd(), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'benchmark_runner.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BenchmarkRunner:
    def __init__(self):
        self.rhea = RHEAInterpreter()
        self.sys_constants = get_latest_system_constants()

    def _profile(self, func, pre_val_fn=None, iterations=1000, label=None):
        times = []
        for _ in range(iterations):
            pre_val = pre_val_fn() if pre_val_fn else None
            start = time.perf_counter()
            func(pre_val) if pre_val is not None else func()
            times.append(time.perf_counter() - start)
        arr = np.array(times)
        logger.info(f"{label} - Mean: {arr.mean():.6f}s | Min: {arr.min():.6f}s | Max: {arr.max():.6f}s")
        return arr

    def benchmark_pulse_speed(self, iterations=1000):
        return self._profile(self.rhea.psi, iterations=iterations, label="Ψ Pulse Speed")

    def benchmark_entropy_reaction(self, iterations=1000):
        pre_val = self.rhea.psi
        return self._profile(self.rhea.delta, pre_val_fn=pre_val, iterations=iterations, label="Δ Entropy Reaction Speed")

    def benchmark_regulation_speed(self, iterations=1000):
        pre_val = self.rhea.psi
        return self._profile(self.rhea.reg, pre_val_fn=pre_val, iterations=iterations, label="Φ Regulation Speed")

    def adaptive_iterations(self):
        c = self.sys_constants.get("speed_of_light", 1e7)
        if c > 2e7:
            return 2000
        elif c > 1e7:
            return 1000
        else:
            return 500

    def describe_benchmarks(self):
        return {
            "Ψ Pulse Speed": "✪ Measures how fast the system generates new Ψ signals (pulse events).",
            "Δ Entropy Reaction Speed": "⚡ Measures how fast the system reacts to entropy changes (self-stabilization).",
            "Φ Regulation Speed": "♻️ Measures how quickly homeostatic corrections are applied.",
            "System Relativity": f"Machine: {self.sys_constants['platform']}, Cores: {self.sys_constants['cpu_cores']}, RAM: {self.sys_constants['ram_gb']} GB"
        }

if __name__ == '__main__':
    logger.info("======== RHEA-UCM Benchmark Diagnostic Initiated ========")
    runner = BenchmarkRunner()
    
    iter_count = runner.adaptive_iterations()
    logger.info(f"Adaptive Iteration Count: {iter_count}")
    
    descriptions = runner.describe_benchmarks()
    for key, desc in descriptions.items():
        logger.info(f"{key}: {desc}")

    runner.benchmark_pulse_speed(iter_count)
    runner.benchmark_entropy_reaction(iter_count)
    runner.benchmark_regulation_speed(iter_count)

    logger.info("======== Benchmarking Complete. Results saved to log. ========")