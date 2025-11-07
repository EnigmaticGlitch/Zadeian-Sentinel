import sys
import os

# ✅ Must go *before* any import from rhea_ucm
root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_path not in sys.path:
    sys.path.insert(0, root_path)

# Now safe to import
from rhea_ucm.interpreter_crypto import KyberWrapper
from Crypto.Cipher import AES
import time, hashlib

def hkdf_sha256(key, salt, info, length=32):
    return hashlib.pbkdf2_hmac('sha256', key, salt + info, 100000, dklen=length)

def aes_encrypt_decrypt(aes_key, data):
    nonce = os.urandom(12)
    cipher = AES.new(aes_key, AES.MODE_EAX, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    cipher2 = AES.new(aes_key, AES.MODE_EAX, nonce=nonce)
    plaintext = cipher2.decrypt_and_verify(ciphertext, tag)
    return ciphertext, plaintext

def simulate_rhea(payload: bytes, use_hkdf=True):
    wrapper = KyberWrapper()
    pk, sk = wrapper.keygen()
    print(f"[DEBUG] Public Key Length: {len(pk)}")
    ct, ss_enc = wrapper.encaps(pk)

    # 🔍 Sanity check
    assert isinstance(ct, bytes), "[KyberWrapper] ✗ Ciphertext is not bytes"
    assert len(ct) == 768, f"[KyberWrapper] ✗ Ciphertext malformed: {len(ct)} bytes"

    ss_dec = wrapper.decaps(ct, sk)

    assert ss_enc == ss_dec, "Shared secret mismatch"

    key = hkdf_sha256(ss_enc, b"salt", b"RHEA") if use_hkdf else ss_enc[:32]

    start = time.perf_counter()
    ciphertext, plaintext = aes_encrypt_decrypt(key, payload)
    end = time.perf_counter()

    return {
        "match": plaintext == payload,
        "cipher_len": len(ciphertext),
        "elapsed_ms": round((end - start) * 1000, 3)
    }

# 🔐 Run Sim
msg = "Zadeian Sentinel Phase Lock — Trust Vector Ψ = 0.991"
data = msg.encode("utf-8")

print("→ HKDF Path:", simulate_rhea(data, use_hkdf=True))
print("→ Direct Key Path:", simulate_rhea(data, use_hkdf=False))
