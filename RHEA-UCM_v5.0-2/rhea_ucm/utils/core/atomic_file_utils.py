# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Atomic File Write Utilities                   ⌬
# ⌬ File: /rhea_ucm/utils/core/atomic_file_utils.py                            ⌬
# ⌬ Desc: Safe atomic write/append for all critical files (config/trust/logs)  ⌬
# ╚══════════════════════════════════════════════════════════════════════════════╝

import os
import tempfile
import sys
import shutil

try:
    import portalocker  # pip install portalocker
    HAS_PORTALOCKER = True
except ImportError:
    HAS_PORTALOCKER = False
    def warn(*a, **kw): print("⚠ [atomic_file_utils] WARNING: portalocker not installed, atomic append is not guaranteed!", file=sys.stderr)
    warn()

def atomic_write(filepath, data, mode="w", encoding="utf-8"):
    """
    Atomically write (overwrite) a file.
    - Writes to a temp file, then moves into place.
    - Prevents data loss from crashes.
    """
    dir_name = os.path.dirname(filepath)
    with tempfile.NamedTemporaryFile(mode, dir=dir_name, delete=False, encoding=encoding) as tf:
        tf.write(data)
        tf.flush()
        os.fsync(tf.fileno())
        temp_name = tf.name
    os.replace(temp_name, filepath)

def atomic_append_line(filepath, line, encoding="utf-8"):
    """
    Atomically append a single line to a file using exclusive lock.
    - Uses portalocker if available, else normal append.
    """
    if HAS_PORTALOCKER:
        with open(filepath, "a", encoding=encoding) as f:
            portalocker.lock(f, portalocker.LOCK_EX)
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
            portalocker.unlock(f)
    else:
        with open(filepath, "a", encoding=encoding) as f:
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
        print("⚠ [atomic_file_utils] Non-atomic append used. Please install portalocker for full safety.", file=sys.stderr)

# Optional: atomic read (for completeness, not needed for append/overwrite)
def atomic_read_lines(filepath, encoding="utf-8"):
    """
    Safely read all lines from a file.
    """
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding=encoding) as f:
        return f.readlines()

def atomic_write_bytes(path, data):
    """Atomically write bytes to a file."""
    dir_name = os.path.dirname(path)
    os.makedirs(dir_name, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(dir=dir_name)
    try:
        with os.fdopen(fd, 'wb') as tmp_file:
            tmp_file.write(data)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        shutil.move(temp_path, path)
    except Exception:
        os.remove(temp_path)
        raise

def atomic_read_bytes(path):
    """Read all bytes from a file (atomic-safe for reads)."""
    with open(path, 'rb') as f:
        return f.read()

   # from rhea_ucm.utils.core.atomic_file_utils import atomic_write, atomic_append_line

   # atomic_write(CONFIG_PATH, json.dumps(default_config, indent=2))
   # atomic_append_line(TRUSTED_FILE, json.dumps(log_entry))