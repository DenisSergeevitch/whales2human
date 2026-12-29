"""Post hoc broad upper-tail check. Supply cases.json from score.py privately."""
import json
import sys
from collections import Counter

import numpy as np

with open(sys.argv[1], encoding="utf-8") as f:
    rows = [r for r in json.load(f)["cases"]["broad"]
            if r["p"] is not None and len(set(r["labels"])) >= 2]

rng = np.random.default_rng(3993)
p = np.array([r["p"] for r in rows])
raw = np.array([r["labels"][r["pos"]] for r in rows])
observed = np.array([r["y"] for r in rows])
freq = np.array([[r["labels"].count(k) / len(r["labels"])
                  for k in range(p.shape[1])] for r in rows])
i = np.arange(len(rows))
ep = (freq * p).sum(axis=1)
mp = p[i, raw]


def weights(mask):
    counts = Counter(r["group"] for r, keep in zip(rows, mask) if keep)
    return np.array([1 / (len(counts) * counts[r["group"]]) if keep else 0
                     for r, keep in zip(rows, mask)])


full = weights(np.ones(len(rows), dtype=bool))
# The component spans the most distinct source dates in these cases.
days = {}
for r in rows:
    days.setdefault(r["component"], set()).add(r["day"])
largest = max(days, key=lambda c: len(days[c]))
without = weights(np.array([r["component"] != largest for r in rows]))


def contrast(y, w):
    return (((y == raw) - mp - freq[i, y] + ep) * w).sum(axis=-1)


for label, w in (("full", full), ("without largest linked component", without)):
    print(label, "targets", int((w > 0).sum()), "observed D pp",
          round(float(100 * contrast(observed, w)), 4))
    for odds in (.5, .8, .9):
        q = p.copy()
        q[i, raw] *= odds
        q /= q.sum(axis=1, keepdims=True)
        cdf = q.cumsum(axis=1)
        hits = 0
        for _ in range(40):
            u = rng.random((100, len(rows), 1))
            y = np.minimum((cdf[None, :, :] <= u).sum(axis=2), p.shape[1] - 1)
            hits += int((contrast(y, w) >= contrast(observed, w) - 1e-12).sum())
        print("odds", odds, "upper tail", hits, "/ 4000")
