# reseal_validation_sim.py — ZADEIAN-RHEA Sentinel v5.0 Test Harness
# 🔐 Reseal Validation Simulation using interpreter_crypto.KyberWrapper

import os
import sys
from rhea_ucm.utils.interpreter_crypto import KyberWrapper

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def run_sentinel_reseal_validation_simulation(iterations=100):
    results = []
    k = KyberWrapper()

    for i in range(iterations):
        try:
            # Generate keypair
            pk, sk = k.keygen()

            # Simulate encapsulation and decapsulation
            ct, shared_secret_enc = k.encaps(pk)
            shared_secret_dec = k.decaps(ct, sk)

            # Verify
            match = shared_secret_enc == shared_secret_dec
            result = f"[{i + 1:03}] {'✅' if match else '❌'} Reseal Valid | Secret: {shared_secret_enc.hex()[:8]}"
            if not match:
                result += f" ≠ {shared_secret_dec.hex()[:8]}"
            results.append(result)

        except Exception as e:
            results.append(f"[{i + 1:03}] ❌ Error during simulation: {str(e)}")

    return results


if __name__ == "__main__":
    print("🔐 Running Sentinel Reseal Validation Sim (Kyber512)...\n")
    for line in run_sentinel_reseal_validation_simulation(100):
        print(line)
    print("\n✅ Simulation complete.")