"""Chosen after the score: which half carries it, and who calls first. after.py clall.txt retag.csv. Counts only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hush as h  # noqa: E402

rng = np.random.default_rng(20261222)
clicks, codas = h.load(sys.argv[1], sys.argv[2], h.NEW)
r = h.rows(clicks, codas)
n = 19999
draw = {"before": np.zeros(n, int), "after": np.zeros(n, int)}
for t, _, _ in r:
    c = codas[t][:, 0]
    d = rng.uniform(c[0] - 600, c[-1] + 600, n)
    draw["before"] += np.searchsorted(c, d - 30, "right") > np.searchsorted(c, d - 150, "right")
    draw["after"] += np.searchsorted(c, d + 150, "right") > np.searchsorted(c, d + 30, "right")
b, a = sum(x[1] for x in r), sum(x[2] for x in r)
print(f"after: {a} of {len(r)}, at random times {draw['after'].mean():.1f}, as many p {(1 + (draw['after'] >= a).sum()) / (n + 1):.4f}")
print(f"before: {b} of {len(r)}, at random times {draw['before'].mean():.1f}, as few p {(1 + (draw['before'] <= b).sum()) / (n + 1):.4f}")
first = []
for t in clicks:
    c = codas[t]
    for d in h.dives(t, clicks[t]):
        k = c[(c[:, 0] > d + 30) & (c[:, 0] <= d + 150)]
        if len(k) and c[0, 0] - 600 <= d <= c[-1, 0] + 600:
            first.append((k[0, 1] == 1, len(k)))
print(f"first coda after the dive: by the wearer in {sum(w for w, _ in first)} of {len(first)}; codas in these windows, median {np.median([k for _, k in first]):.0f}")
