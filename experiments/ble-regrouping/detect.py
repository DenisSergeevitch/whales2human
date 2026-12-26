"""Extract local delay caches. Only the explicitly pinned detector function is called."""

import hashlib
import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
extractor = root / "clicks.py"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


if digest(extractor) != "bf4df8151d7db488dd6593e30a849fe96c64c831df9c585b60708d2c4680a5f4":
    raise ValueError("unexpected detector")
spec = importlib.util.spec_from_file_location("gusev", extractor)
detector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(detector)


def extract(line):
    expected, name = line.split()
    p = root / "audio" / name
    if digest(p) != expected:
        raise ValueError(name)
    x, rate = detector.load([str(p)])
    if rate != 16000 or x.shape[1] != 4:
        raise ValueError("wrong channel layout")
    t, delay, residual, *_ = detector.detect(x, rate)
    keep = residual < 25e-6
    if keep.sum() < 50:
        keep[:] = False
    arms = [0.488, 0.490, 0.499] if name.startswith("AMAR384.") else [0.487, 0.488, 0.504]
    u = -1500 * delay[:, [1, 2, 0]][keep] / arms
    n = np.linalg.norm(u, axis=1)
    good = np.abs(n - 1) < 0.15
    z = np.column_stack([np.rint(t[keep][good] * 1e6), u[good] / n[good, None]])
    np.save(root / "cache" / (name + ".npy"), z, allow_pickle=False)
    return name, len(z)


if __name__ == "__main__":
    (root / "cache").mkdir(exist_ok=True)
    lines = (root / "noaa.sha256").read_text().splitlines()
    if len(lines) != 166:
        raise ValueError("expected all 166 files")
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        for name, n in pool.map(extract, lines):
            print(name, n, flush=True)
