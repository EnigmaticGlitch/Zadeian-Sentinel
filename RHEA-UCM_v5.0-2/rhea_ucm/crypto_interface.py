# rhea_ucm/utils/crypto_interface.py

from kyber_py.kyber import Kyber512
import time

class KyberWrapper:
    def __init__(self):
        self.k = Kyber512()

    def keygen(self):
        return self.k.keygen()

    def encaps(self, pk):
        return self.k.encaps(pk)

    def decaps(self, ct, sk):
        return self.k.decaps(ct, sk)

    def benchmark(self, iterations=1000):
        pk, sk = self.keygen()

        t0 = time.perf_counter()
        for _ in range(iterations):
            self.keygen()
        t1 = time.perf_counter()

        t2 = time.perf_counter()
        for _ in range(iterations):
            _, ct = self.encaps(pk)
        t3 = time.perf_counter()

        _, ct = self.encaps(pk)
        t4 = time.perf_counter()
        for _ in range(iterations):
            _ = self.decaps(ct, sk)
        t5 = time.perf_counter()

        return {
            "KeyGen (ops/sec)": iterations / (t1 - t0),
            "Encaps (ops/sec)": iterations / (t3 - t2),
            "Decaps (ops/sec)": iterations / (t5 - t4),
        }