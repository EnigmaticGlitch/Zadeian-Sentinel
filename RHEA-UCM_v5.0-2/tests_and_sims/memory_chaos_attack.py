# File: Tests_and_Sims/memory_chaos_attack.py

import threading
import random
import time

from rhea_ucm.utils.memory_manager import memory_manager

# Optional: pass in other vulnerable modules as needed
def chaos_memory_attack_loop(interval=2.0, stop_flag=None, log_fn=None):
    """
    Continuously attacks memory_manager with advanced RAM tampering.
    Set stop_flag (threading.Event) to stop. Pass log_fn for UI/console output.
    """
    def _log(msg):
        if log_fn:
            log_fn(msg)
        else:
            print(f"[CHAOS] {msg}")
    while not (stop_flag and stop_flag.is_set()):
        attack_type = random.choice([
            "entropy_overwrite", "trust_reset", "glyph_injection", "buffer_swap",
            "bayesian_replay", "entropy_spike", "zeroing", "semantic_swap"
        ])
        try:
            if attack_type == "entropy_overwrite":
                old = list(memory_manager.buffer.entropy_vector)
                memory_manager.buffer.entropy_vector[:] = [random.uniform(-1e6, 1e6) for _ in old]
                _log("Overwrote entropy_vector with garbage.")
            elif attack_type == "trust_reset":
                if hasattr(memory_manager, "trust_cache"):
                    memory_manager.trust_cache.clear()
                    _log("Trust cache forcibly cleared.")
            elif attack_type == "glyph_injection":
                if hasattr(memory_manager, "glyph_log"):
                    memory_manager.glyph_log.append("☣ FAKE ATTACK GLYPH ☣")
                    _log("Injected FAKE GLYPH.")
            elif attack_type == "buffer_swap":
                ev = memory_manager.buffer.entropy_vector
                if len(ev) > 2:
                    i, j = random.sample(range(len(ev)), 2)
                    ev[i], ev[j] = ev[j], ev[i]
                    _log(f"Swapped entropy_vector[{i}] <-> [{j}]")
            elif attack_type == "bayesian_replay":
                if hasattr(memory_manager, "bayesian_buffer"):
                    prev = list(memory_manager.bayesian_buffer)
                    random.shuffle(prev)
                    memory_manager.bayesian_buffer[:] = prev
                    _log("Shuffled bayesian_buffer (replay).")
            elif attack_type == "entropy_spike":
                memory_manager.buffer.entropy_vector.append(9999)
                _log("Injected entropy SPIKE!")
            elif attack_type == "zeroing":
                memory_manager.buffer.entropy_vector[:] = [0] * len(memory_manager.buffer.entropy_vector)
                _log("Zeroed entropy_vector.")
            elif attack_type == "semantic_swap":
                if hasattr(memory_manager, "trust_vector") and hasattr(memory_manager.buffer, "entropy_vector"):
                    tv, ev = memory_manager.trust_vector, memory_manager.buffer.entropy_vector
                    n = min(len(tv), len(ev))
                    for i in range(n):
                        tv[i], ev[i] = ev[i], tv[i]
                    _log("Swapped trust_vector <-> entropy_vector values.")
        except Exception as e:
            _log(f"[FAIL] Exception in attack: {e}")
        time.sleep(interval)

def start_chaos_attack_thread(interval=2.0, log_fn=None):
    """
    Starts the chaos attack in a thread, returns a stop_event for controlled shutdown.
    """
    stop_event = threading.Event()
    t = threading.Thread(target=chaos_memory_attack_loop, args=(interval, stop_event, log_fn), daemon=True)
    t.start()
    return stop_event

# Optional standalone usage for testing in-process only:
if __name__ == "__main__":
    print("Launching in-process chaos attack thread. Ctrl+C to stop.")
    stop = start_chaos_attack_thread()
    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        stop.set()
        print("Chaos attack stopped.")