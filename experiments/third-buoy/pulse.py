"""Adapted from our #4624 links.py and probe.py (595c455a). All times local to one slice."""
from collections import Counter
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

_path = sys.path.copy()
try:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "past-noise"))
    from detector import FS, band, energy, lander, pick
finally:
    sys.path[:] = _path

CONE = np.cos(np.deg2rad(6))
EDGE = 2400  # 150 ms
START, STOP = 8 * FS, 232 * FS
CAL = {"T": np.eye(3) * (lander.EDGE * 1468) / (0.385 * lander.C)}


class Marks(NamedTuple):
    t: np.ndarray  # common clock
    u: np.ndarray  # local unit vector
    v: np.ndarray  # original delay fit

    def near(self, anchor, lo, hi):
        i = self.t.searchsorted(lo)
        j = self.t.searchsorted(hi, "right")
        return i + np.flatnonzero(self.u[i:j] @ self.u[anchor] >= CONE)


def detect(x, pad=0, spacing=128):
    if pad:
        x = np.pad(x, ((0, 0), (pad, 0)))
    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, pick
        d, _ = lander.detect(x, mind=spacing)
    finally:
        lander._band, lander._energy, lander._pick = old
    d, u = lander.directions(lander.usable(d).astype("f4"), CAL, 11.8)
    keep = d[:, 8] < 4.6
    t = np.rint(d[keep, 0].astype(float)*FS).astype(int) - pad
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
    # Entry 2 is only an identifier when transferring to D. Never match on it.
    A = seq[1]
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
    by_source = Counter(r[0][2] for r in trials)
    by_bracket = Counter(r[1][1:3] for r in trials)
    unique = [r for r in trials if by_source[r[0][2]] == by_bracket[r[1][1:3]] == 1]
    return len(trials), unique, by_source


def classify(target, a, b):
    return target.t[target.near(a, target.t[a] + EDGE, target.t[b] - EDGE)]


def predictions(w, t):
    _, A, M, B, _ = w
    p, a, b, n = t
    q = a + (b-a)*(M-A)/(B-A)
    h = (a+b)/2
    return dict(q=round(q), half=round(h), linear=round(h + ((a-p)-(n-b))/6),
                mirror=round(2*h-q), early=round(q-1920), late=round(q+1920))


def background(e):
    return np.median(e.reshape(-1, FS)[:, ::8], axis=1)


class Probe:
    def __init__(self, x):
        self.raw = x
        self.y = np.stack([band(channel, lander.SOS) for channel in x])
        self.noise = background(energy(self.y[:3], 8) / 3)
        self.e = energy(self.y, 8)
        self.gate = 15 * background(self.e)

    def below(self, q):
        j = q + np.arange(-64, 65)
        return int(np.all(self.e[j] <= self.gate[j // FS]))

    def score(self, center, v):
        lag = -FS * (lander.VERT @ v) / lander.C
        whole = np.floor(lag).astype(int)
        frac = (lag - whole)[:, None]
        j = center + whole[:, None] + np.arange(-76, 84)
        ch = np.arange(4)[:, None]
        sound = self.y[ch, j]*(1-frac) + self.y[ch, j+1]*frac
        beam = sound[:3].sum(axis=0)
        power = np.convolve(beam[8:-16]**2, np.ones(8)/24, "valid")
        # Search centers -64 through +64. Each uses [center-4, center+4).
        assert len(power) == 129
        k = int(power.argmax())
        t = center - 64 + k
        noise = self.noise[center // FS]
        ratio = power[k] / noise if noise > 0 else 0
        z = np.vstack((sound[:, k:k+32], beam[k:k+32]))
        norms = np.linalg.norm(z, axis=1)
        unit = z / np.where(norms > 0, norms, 1)[:, None]
        corr = unit @ unit.T
        low = min(corr[0, 1], corr[0, 2], corr[1, 2])
        held = corr[3, 4]
        clip = np.max(np.abs(self.raw[:, t-32:t+32])) >= 0.999
        hit = ratio >= 4 and low >= .35 and held >= .50 and not clip
        return int(hit), k-64, round(ratio, 4), round(low, 5), round(held, 5), int(clip)
