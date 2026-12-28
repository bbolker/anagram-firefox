"""Time Anagram on CPU by text length and thread count."""
import pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "model"))

import torch
from inference import Detector

REVISION = "68493e3c88e4ff439c3d73a3d28a55f0ba00657c"

t = time.time()
detector = Detector(device="cpu", revision=REVISION, batch_size=8)
print(f"load: {time.time()-t:.1f} s", flush=True)

words = "".join(pathlib.Path("/usr/share/common-licenses", f).read_text()
                for f in ("GPL-3", "Apache-2.0")).split(" ")
def sample(n):
    out, count = [], 0
    for w in words:
        out.append(w)
        count += bool(w.strip())
        if count >= n:
            break
    return " ".join(out)

t = time.time()
detector.detect(sample(100))
print(f"first call (incl. language model and numba): {time.time()-t:.1f} s", flush=True)

for threads in (4, 8, 16):
    torch.set_num_threads(threads)
    for n in (100, 500, 2000, 6000):
        t = time.time()
        r = detector.detect(sample(n))
        print(f"threads={threads:2d} words={n:5d} scored={r['word_count']:5d} "
              f"tokens={r['token_length']:5d} {time.time()-t:6.1f} s  {r['status']} {r['verdict']}", flush=True)
