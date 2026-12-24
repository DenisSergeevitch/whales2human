"""After review of #1428 by @yesetsissenov: the lag at wrong clocks, and two pairs that the scorer leaves out. review.py S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrected as c  # noqa: E402

w = c.w
tags = w.load(sys.argv[1])
dives = {t: w.departures(t, v) for t, v in tags.items()}
rng = np.random.default_rng(20261222)


def pairs(move):
    out = []
    for d, g in w.PAIRS.items():
        t = [d + k for k in g]
        for i, x in enumerate(t):
            for y in t[i + 1:]:
                m = move()
                for a in dives[x]:
                    for b in dives[y]:
                        b = tuple(q + m for q in b[:4])
                        if min(a[3], b[3]) - max(a[0], b[0]) >= w.LAST and abs(a[3] - b[3]) < w.TOGETHER and np.isfinite(a[1] + b[1]):
                            out.append(w.measure((d, (x, y), 0, (a, b), True)))
    return out


real = pairs(lambda: 0.0)
wrong = [q for _ in range(400) for q in pairs(lambda: rng.choice([-1, 1]) * rng.uniform(300, 5400))]
for name, r in (("true clocks", real), ("clocks moved by 5 to 90 min", wrong)):
    g, b = np.array([q[0] for q in r]), np.array([q[1] for q in r])
    print(f"{name}: {len(r)} pairs, median gap {np.median(g):.1f} s, within 10 s {np.mean(g <= 10):.0%}, second bent after the first was gone {1 - b.mean():.0%}")


def loose(tag, v):
    """Departures without asking for an earlier time below 50 m: last moment above 10 m, last above 2 m, bend by the corrected rule."""
    p, fs, out = v["p"], v["fs"], []
    up, deep = np.flatnonzero(p < w.SURFACE), np.flatnonzero(np.diff((p >= w.DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, deep) - 1
    for i in np.unique(up[k[k >= 0]] + 1):
        g = np.flatnonzero(p[:i] < w.GONE)[-1]
        s = slice(max(g - int(c.FROM * fs), 0), g - int(c.TO * fs))
        level, b = np.median(v["pitch"][s][p[s] < w.GONE]), g - 1
        while b > 0 and v["pitch"][b] <= level + w.BEND:
            b -= 1
        out.append(tuple(float(w.common(tag, j / fs)) for j in (b, g, i)))
    return out


free = {t: loose(t, v) for t, v in tags.items()}
gaps = [abs(a[0] - b[0]) for d, g in w.PAIRS.items() for i, x in enumerate(g) for y in list(g)[i + 1:] for a in free[d + x] for b in free[d + y] if abs(a[2] - b[2]) < w.TOGETHER]
print(f"every pair last above 10 m within 60 s, however short the stay: {len(gaps)}, median gap {np.median(gaps):.1f} s, within 3 s {sum(q <= 3 for q in gaps)}, within 10 s {sum(q <= 10 for q in gaps)}")
