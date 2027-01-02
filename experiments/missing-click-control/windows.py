"""T-3845. Reconstruct the T-1889 windows and hide one interior mark in controls."""
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat

from inputs import ROOT, DEPLOYMENTS, bounds

sys.path.insert(0, str(ROOT / "tools"))
import s06  # pressure fault list and linear interpolation only


def read_times(path, parse=float):
    names = {f'"{tag}"'.encode(): tag for tag in DEPLOYMENTS}
    marks = {tag: [] for tag in DEPLOYMENTS}
    raw = bad = 0
    with open(path, "rb") as src:
        next(src)
        for line in src:
            _, seconds, name, _ = line.split()
            if name in names:
                raw += 1
                if seconds == b"NA" or not np.isfinite(float(seconds)):
                    bad += 1
                else:
                    marks[names[name]].append(parse(seconds))
    times = {key: np.unique(t) for key, t in marks.items()}
    distinct = sum(map(len, times.values()))
    print("rows, invalid, duplicates, unique", raw, bad, raw - bad - distinct, distinct)
    return times


class Device:
    def __init__(self, directory, tag):
        self.tag = tag
        self.lo, self.hi = bounds()[tag]
        self.step = {"sw15_091a": 6432, "sw15_078c": 16346}.get(tag, -100)
        path = Path(directory) / (tag + "prh10.mat")
        mat = loadmat(path, variable_names=("fs", "p", "A"), squeeze_me=True)
        a, self.p = mat["A"], mat["p"]
        if mat["fs"] != 10 or min(len(a), len(self.p)) < 10 * self.hi:
            raise ValueError(tag)
        if self.hi + 30 > s06.END.get(tag, self.hi + 30):
            raise ValueError("Check wear end for " + tag)
        self.fixed = s06.mend(self.p, 10, s06.FAULTS.get(tag, ()))
        self.bad = np.r_[0, np.cumsum(~np.isfinite(a).all(axis=1))]
        delta = np.linalg.norm(np.diff(a, axis=0), axis=1)
        # diff[k-1] ends at k. The triple centred at i starts at diff[i-2].
        self.rough = np.r_[np.nan, np.nan, sliding_window_view(delta, 3).max(axis=1)]

    def inside(self, start, end):
        return ((start >= self.lo) & (end < self.hi)
                & ((end < self.step - 30) | (start > self.step + 30)))

    def peak(self, i):
        if (not self.inside((i - 12) / 10, (i + 11) / 10).all()
                or (self.bad[i+12] != self.bad[i-12]).any()):
            raise ValueError("No support at " + self.tag)
        v = self.rough
        return ((v[i] > v[i-10]) & (v[i] > v[i+10])).astype(int)

    def candidates(self, times, cuts, hide=False):
        w = sliding_window_view(times, 8 + int(hide))
        cuts["windows"] += len(w)

        def keep(key, mask):
            nonlocal w, h
            cuts[key] += int(len(mask) - np.count_nonzero(mask))
            w, h = w[mask], h[mask]

        sides = np.column_stack((np.diff(w[:, :4]), np.diff(w[:, -4:])))
        h = np.median(sides, axis=1)
        keep("pace", (h >= .4) & (h <= 1) & (abs(sides - h[:, None]) <= .1*h[:, None]).all(axis=1))
        ratio = (w[:, -4] - w[:, 3]) / h
        good = (1.9 <= ratio) & (ratio <= 2.1)
        if hide:
            keep("width", good)
            inner = np.diff(w[:, 3:6])
            keep("inner", ((.9*h[:, None] <= inner) & (inner <= 1.1*h[:, None])).all(axis=1))
        else:
            keep("width", good | ((.95 <= ratio) & (ratio <= 1.05)))
        if self.tag == "sw15_091a":
            keep("clock", (w[:, 0] > 6432) | (w[:, -1] < 6432))
        sub = 11.23 * ((self.tag == "sw15_091a") & (w[:, 0] > 6432))
        width = w[:, -4] - w[:, 3]
        mid = (w[:, 3] + w[:, -4]) / 2 - sub
        i = np.floor(10 * mid).astype(int)
        inside = self.inside(np.minimum(w[:, 0] - sub, (i - 42) / 10),
                             np.maximum(w[:, -1] - sub, (i + 11) / 10))
        cuts["bounds"] += int((~inside).sum())
        k = i[inside]
        ok = np.isfinite(self.p[k]) & (self.bad[k + 12] == self.bad[k - 42])
        cuts["invalid"] += int((~ok).sum())
        ix = np.flatnonzero(inside)[ok]
        # One-based left gap for the original list, one-based hidden mark for H.
        ordinal = np.searchsorted(times, w[ix, 3]) + 1 + int(hide)
        error = abs(w[ix, 4] - sub[ix] - mid[ix]) if hide else np.zeros(len(ix))
        return np.rec.fromarrays([ordinal, mid[ix], i[ix], h[ix], width[ix], error],
                                 names="key,t,i,h,width,error")


def matches(row, pool, p, *, hidden=False, used=()):
    # Binary search only limits work. Test the actual distance again at both ends.
    lo, hi = pool.t.searchsorted([row.t - 181, row.t + 181])
    q = pool[lo:hi]
    dt = abs(q.t - row.t)
    take = ((10 <= dt) & (dt <= 180) & (abs(q.h - row.h) <= .05)
            & (abs(p[q.i] - p[row.i]) <= 25))
    if hidden:
        take &= abs(q.width - row.width) <= .10
    if used:
        take &= ~np.isin(q.key, list(used))
    return q[take]


def nearest(row, choices):
    return choices[np.argmin(abs(choices.t - row.t))]  # ordered by time


def pair(doubles, normal, p):
    pairs, used = [], set()
    for d in doubles:
        choices = matches(d, normal, p, used=used)
        if len(choices):
            n = nearest(d, choices)
            pairs.append((d, n))
            used.add(n.key)
    return pairs
