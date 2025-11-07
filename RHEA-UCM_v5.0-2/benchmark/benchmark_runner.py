import time
import numpy as np
from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants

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
        return arr

    def benchmark_pulse_speed(self, iterations=1000):
        """
        Benchmark how fast RHEA can generate Ψ pulses.
        Returns numpy array of timings (seconds).
        """
        return self._profile(self.rhea.psi, iterations=iterations, label="Ψ Pulse Speed")

    def benchmark_entropy_reaction(self, iterations=1000):
        """
        Benchmark how fast RHEA can react to Δ entropy changes.
        Returns numpy array of timings (seconds).
        """
        pre_val = self.rhea.psi
        return self._profile(self.rhea.delta, pre_val_fn=pre_val, iterations=iterations, label="Δ Entropy Reaction Speed")

    def benchmark_regulation_speed(self, iterations=1000):
        """
        Benchmark how fast RHEA can perform regulation.
        Returns numpy array of timings (seconds).
        """
        pre_val = self.rhea.psi
        return self._profile(self.rhea.reg, pre_val_fn=pre_val, iterations=iterations, label="Regulation Speed")

    def adaptive_iterations(self):
        """
        Decide iteration count adaptively by system speed ("speed_of_light").
        Faster machines = more samples; slower = fewer.
        """
        c = self.sys_constants.get("speed_of_light", 1e7)
        if c > 2e7:
            return 2000
        elif c > 1e7:
            return 1000
        else:
            return 500

    def describe_benchmarks(self):
        """
        User-friendly descriptions for each benchmark.
        """
        return {
            "Ψ Pulse Speed": "✪ Measures how fast the system generates new Ψ signals (pulse events).",
            "Δ Entropy Reaction Speed": "⚡ Measures how fast the system reacts to entropy changes (self-stabilization).",
            "Regulation Speed": "♻️ Measures how quickly homeostatic corrections are applied.",
            "System Relativity": f"Machine: {self.sys_constants['platform']}, Cores: {self.sys_constants['cpu_cores']}, RAM: {self.sys_constants['ram_gb']} GB"
        }