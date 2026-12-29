"""Three noise histories in the same lander detector. Kernels follow #4442."""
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
RULES = ("current", "last", "three")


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


def history(nf, rule):
    out = nf.copy()
    if rule == "last":
        out[1:] = nf[:-1]
    elif rule == "three":
        out[3:] = np.median(np.stack([nf[:-3], nf[1:-2], nf[2:-1]]), axis=0)
    else:
        assert rule == "current"
    return out


def calibration(row):
    # Same axes as T-3615. The absolute compass frame is irrelevant here.
    corner = int(row["corner"]) - 1
    ends = [h for h in (1, 2, 3) if h != corner] + [0]
    arms = np.array([float(row[k])/100 for k in ("x_cm", "y_cm", "up_cm")])
    return {"T": (lander.VERT[ends] - lander.VERT[corner]) / arms[:, None]}


def detect(wave, cal, rule, pad=0):
    if pad:
        wave = np.pad(wave, ((0, 0), (pad, 0)))
    # Replacing nf in place changes both the initial gate and the reported SNR.
    def gate(e, nf, thr, mind):
        nf[:] = history(nf, rule)
        return pick(e, nf, thr, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, gate
        d, noise = lander.detect(wave)
    finally:
        lander._band, lander._energy, lander._pick = old
    d, u = lander.directions(lander.usable(d).astype("f4"), cal, 11.8)
    times = np.rint(d[:, 0].astype(float)*FS).astype(int) - 4*FS - pad
    keep = (times >= 0) & (times < 120*FS) & (d[:, 8] < 4.6)
    return (times[keep], u[keep]), np.median(noise[4:124])


def matched(reference, candidate):
    t, u = reference
    s, v = candidate
    if len(s) == 0:
        return np.zeros(len(t), bool)
    j = np.clip(s.searchsorted(t), 0, len(s)-1)
    i = np.maximum(j-1, 0)
    k = np.where(abs(t-s[i]) <= abs(t-s[j]), i, j)
    return (abs(t-s[k]) <= 16) & ((u*v[k]).sum(axis=1) >= np.cos(np.pi/60))
