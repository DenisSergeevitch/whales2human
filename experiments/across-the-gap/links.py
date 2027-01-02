"""Build four-flank links before counting detections inside the target bracket."""
from collections import Counter
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

_path = sys.path.copy()
try:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "past-noise"))
    from detector import FS, band, calibration, energy, lander, pick
finally:
    sys.path[:] = _path

CONE = np.cos(np.deg2rad(6))
EDGE = 2400  # 150 ms
START, STOP = 8 * FS, 172 * FS


class Marks(NamedTuple):
    t: np.ndarray  # common clock
    u: np.ndarray  # local unit vector
    v: np.ndarray  # original delay fit

    def near(self, anchor, lo, hi):
        i = self.t.searchsorted(lo)
        j = self.t.searchsorted(hi, "right")
        return i + np.flatnonzero(self.u[i:j] @ self.u[anchor] >= CONE)


def detect(x, cal, origin, pad=0, spacing=128):
    if pad:
        x = np.pad(x, ((0, 0), (pad, 0)))
    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, pick
        d, _ = lander.detect(x, mind=spacing)
    finally:
        lander._band, lander._energy, lander._pick = old
    d, u = lander.directions(lander.usable(d).astype("f4"), cal, 11.8)
    keep = d[:, 8] < 4.6
    t = np.rint(d[keep, 0].astype(float)*FS).astype(int) - pad + origin
    return Marks(t, u[keep], d[keep, 2:5].astype(float))


def trains(w):
    for a in range(*w.t.searchsorted([START, STOP])):
        t = w.t[a]
        indices = w.near(a, t - 19200, t + 3*19200)
        times = w.t[indices]
        i = times.searchsorted(t - EDGE, "right")
        if not i:
            continue
        seq = [indices[i - 1], a]
        for _ in range(3):
            j = times.searchsorted(w.t[seq[-1]] + EDGE)
            if j == len(indices):
                break
            seq.append(indices[j])
        if len(seq) == 5:
            gaps = np.diff(w.t[seq])
            med = np.median(gaps)
            if gaps.min() >= 5600 and gaps.max() <= 19200 and max(abs(gaps - med))*5 <= med:
                yield w.t[seq]


def interior(t, left, right):
    return t[t.searchsorted(left + EDGE):t.searchsorted(right - EDGE, "right")]


def candidates(seq, target, shift):
    P, A, M, B, N = seq
    lo = max(START, A + (shift-2)*FS)
    hi = min(STOP-1, A + (shift+2)*FS)
    for a in range(target.t.searchsorted(lo), target.t.searchsorted(hi, "right")):
        anchor = target.t[a]
        centers = seq[[0, 3, 4]] + (anchor - A)
        ids = target.near(a, centers[0] - 96, centers[2] + 96)
        local = target.t[ids]
        j = local.searchsorted(centers - 96)
        if not np.all(local.searchsorted(centers + 96, "right") - j == 1):
            continue
        p, b, n = local[j]
        if len(interior(local, p, anchor)) or len(interior(local, b, n)):
            continue
        yield tuple(seq), (p, anchor, b, n), a, ids[j[1]]


def link(sequences, target, shift=0):
    trials = [r for seq in sequences for r in candidates(seq, target, shift)]
    by_middle = Counter(r[0][2] for r in trials)
    by_bracket = Counter(r[1][1:3] for r in trials)
    unique = [r for r in trials if by_middle[r[0][2]] == by_bracket[r[1][1:3]] == 1]
    return len(trials), unique


def classify(target, a, b):
    return target.t[target.near(a, target.t[a] + EDGE, target.t[b] - EDGE)]


def predictions(w, t):
    _, A, M, B, _ = w
    p, a, b, n = t
    q = a + (b-a)*(M-A)/(B-A)
    h = (a+b)/2
    return dict(q=round(q), half=round(h), linear=round(h + ((a-p)-(n-b))/6),
                mirror=round(2*h-q), early=round(q-1920), late=round(q+1920))
