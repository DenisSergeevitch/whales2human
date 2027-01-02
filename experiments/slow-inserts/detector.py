"""Use lander.detect, supplying vectorised kernels and optionally a clean noise floor."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
try:
    import numba
except ImportError:
    # lander decorates several functions even when we only use the NumPy path.
    sys.modules["numba"] = SimpleNamespace(njit=lambda **kw: lambda f: f)
import lander

FS = lander.FS
cal = json.loads((HERE.parent / "slow-listeners" / "array.json").read_text())["2022"]
CAL = {k: np.array(v) for k, v in cal.items()}


def band(x, sos):
    return sosfilt(sos, x).astype("f4")


def energy(y, w):
    p = np.square(y, dtype="f8").sum(axis=0)
    e = np.convolve(p, np.ones(w) / w, "full")[w//2-1:w//2-1+len(p)].copy()
    e[1-w//2:] = 0
    return e


def pick(e, nf, thr, mind):
    peaks = 1 + np.flatnonzero((e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:]))
    kept = []
    for i in peaks[e[peaks] > thr * nf[peaks // FS]]:
        if not kept or i - kept[-1] >= mind:
            kept.append(i)
        elif e[i] > e[kept[-1]]:
            kept[-1] = i
    return np.array(kept, dtype=np.int64)


def detect(x, fixed=None):
    # The same nf array also determines SNR in lander.detect. Restore after each call.
    def gate(e, nf, thr, mind):
        if fixed is not None:
            nf[:] = fixed
        return pick(e, nf, thr, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, gate
        d, noise = lander.detect(x)
    finally:
        lander._band, lander._energy, lander._pick = old
    d, u = lander.directions(lander.usable(d).astype("f4"), CAL, 11.8)
    return (np.rint(d[:, 0].astype(float) * FS).astype(int),
            lander.azel(u, CAL["up"])[0], d[:, 1], d[:, 9]), noise
