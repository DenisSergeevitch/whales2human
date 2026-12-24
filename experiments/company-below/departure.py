"""Chosen after the score. Do hunts stop ending when the companion leaves the surface, or only when it clicks?

departure.py clall.txt S06_FOLDER   five dates with pressure for the companion"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

import company_below as m

clicks, folder, rng = m.cs.read(sys.argv[1]), Path(sys.argv[2]), np.random.default_rng(15)
known = {n.split("/")[-1]: h for h, n in (l.split() for l in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
rows, days, wait = [], [], []
for date, groups in m.GROUPS.items():
    if not date.startswith(("sw14", "sw15")):
        continue
    day, leave = m.Date(date, groups, clicks), {}
    for t in day.start:
        f = folder / f"{t}prh10.mat"
        if f.exists():
            assert hashlib.sha256(f.read_bytes()).hexdigest() == known[f.name], f.name
            q = loadmat(f, variable_names=["p", "fs"])
            p, fs = q["p"].ravel(), float(q["fs"].ravel()[0])
            leave[t] = np.flatnonzero((p[1:] >= 10) & (p[:-1] < 10)) / fs
    offset = [g for g in groups]
    new = []
    for a, d, age, b in day.case:
        g = next(g for g in offset if a in g and b in g)
        first = day.start[a][d] + age + g[a] - g[b]          # the companion's first click on its own clock
        if b in leave and (leave[b] < first).any():
            lag = first - leave[b][leave[b] < first][-1]
            if lag < 900:
                new.append((a, d, age, lag))
                wait.append(lag)
    day.case = new
    days.append(day)
print(f"{len(wait)} starts of a companion with pressure; from 10 m to its first click {np.median(wait) / 60:.1f} min in the middle case ({np.percentile(wait, 10) / 60:.1f} to {np.percentile(wait, 90) / 60:.1f})")


def tally(L, low, high):
    """low and high turn the lag into two ages relative to the first click"""
    seen = expected = 0
    for day, x in zip(days, L):
        for t, d, age, lag in day.case:
            a, b, own = max(age + low(lag), m.YOUNG), age + high(lag), x[t][d]
            if a < b and own > a:
                seen += own <= b
                at = x[t][(x[t] > a) & (x[t] <= min(b, own))]
                expected += sum(1 / (x[t] >= v).sum() for v in at)
    return np.array([seen, expected])


W = {"10 min before it left the surface": (lambda g: -g - 600, lambda g: -g), "from leaving to its first click": (lambda g: -g, lambda g: 0),
     "10 min from its first click": (lambda g: 0, lambda g: 600), "10 min from leaving": (lambda g: -g, lambda g: 600 - g)}
f = lambda L: np.array([tally(L, *w) for w in W.values()])
real, null = f([d.length for d in days]), np.array([f([d.dealt(rng) for d in days]) for _ in range(1999)])
for name, r, n in zip(W, real, null.swapaxes(0, 1)):
    print(f"   {name:34s} {r[0]:3.0f} hunts ended against {r[1]:5.1f}, p fewer {(1 + (n[:, 0] - n[:, 1] <= r[0] - r[1] + 1e-9).sum()) / 2000:.3f}")
