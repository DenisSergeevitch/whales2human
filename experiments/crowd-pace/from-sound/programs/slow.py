"""How many whales does the finder of experiments/adeon lose when everybody clicks more slowly? The idea of thin.py (experiments/crowd-pace, "time stretched"), here for Blake Escarpment.

    python3 slow.py ADEON BOX PART PARTS        ADEON: folder with lander.py, far.py, pace.py, neighbours.py. BOX: folder with 384.pkl, 705.pkl (unmixed.py) and the click tables c384/, c705/. Writes slow.PART.pkl

Unmixed recordings with at least one whale. The times of all clicks are multiplied by 0.9, 1, 1.1 and 1.2 and cut at 480 s, so that every version is equally long. Loudness and direction stay. No sound is needed."""
import os
import pickle
import sys
for k in ("OMP_NUM_THREADS", "NUMBA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ[k] = "1"
ADEON, BOX, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sys.path.insert(0, ADEON)
from pathlib import Path
import numpy as np
import far
import pace
F, out, box = (0.9, 1.0, 1.1, 1.2), [], f"slow.{a}.box"; os.makedirs(box, exist_ok=True)
for r in ("384", "705"):
    u = pickle.load(open(f"{BOX}/{r}.pkl", "rb")); cal = u["cal"]
    for n in sorted(n for n, v in u["rec"].items() if v["whales"])[a::b]:
        with np.load(f"{BOX}/c{r}/{n}.npz") as z: d, noise = z["d"].copy(), z["noise"][:480]
        row = []
        for f in F:
            e = d.copy(); e[:, 0] = d[:, 0].astype(float) * f; p = Path(f"{box}/{n}.npz"); np.savez(p, d=e[e[:, 0] < 480], noise=noise)
            w = far.one((p, cal))[1]; row.append(len(pace.one((p, cal, "ble" + n.split(".")[1][:8], w))) if w else 0); os.remove(p)
        out.append((r, n, row))
os.rmdir(box); pickle.dump(out, open(f"slow.{a}.pkl", "wb")); print(len(out), "recordings")
