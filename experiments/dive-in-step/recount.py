"""Second program for dive_in_step.py, from plan.md by the same agent, sharing no code. recount.py S06"""
import random
import sys
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat

CLOCK = {"known": [[("14_119a", 0), ("14_119b", 1870.17)], [("15_061b", 0), ("15_061c", 3833.84)],
                   [("15_078a", 0), ("15_078b", 1224.22), ("15_078c", 2466.84)], [("15_090a", 0), ("15_090b", 1449.8)],
                   [("15_091a", 0), ("15_091b", 2011.47)]],
         "unused": [[("14_106a", 0), ("14_106b", 12898)], [("14_114a", 0), ("14_114b", 4286)], [("15_100a", 0), ("15_100b", 2751)]]}


def load(tag, offset):
    m = loadmat(list(Path(sys.argv[1]).glob(f"sw{tag}prh*.mat"))[0])
    fs, bins = float(m["fs"][0][0]), {}
    for i, p in enumerate(m["p"][:, 0].tolist()):
        if p == p:
            bins.setdefault(int((i / fs + offset) / 60), []).append(p)
    depth = {k: median(v) for k, v in bins.items()}
    down = [k for k in depth if depth[k] > 50]
    return min(down), [int(depth.get(k, 0) >= 200) for k in range(min(down), max(down) + 1)]


def corr(one, two, i=0, j=0):
    (s, x), (t, y) = one, two
    ks = range(max(s, t), min(s + len(x), t + len(y)))
    n = len(ks)
    if n < 90:
        return None
    u, v = [x[(k - s - i) % len(x)] for k in ks], [y[(k - t - j) % len(y)] for k in ks]
    a, b, both = sum(u), sum(v), sum(p & q for p, q in zip(u, v))
    spread = (a * (n - a) * b * (n - b)) ** .5
    return (n * both - a * b) / spread if spread else None


def total(dates, rng=None):
    days = []
    for g in dates:
        r = []
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                r.append(corr(g[i], g[j], *((rng.randrange(len(g[i][1])), rng.randrange(len(g[j][1]))) if rng else (0, 0))))
        r = [q for q in r if q is not None]
        if r:
            days.append(mean(r))
    return mean(days)


for name, dates in CLOCK.items():
    loaded, rng = [[load(*t) for t in g] for g in dates], random.Random(5)
    got = total(loaded)
    print(f"{name}: {got:+.3f}, turned records as high {sum(total(loaded, rng) >= got for _ in range(999))} of 999")
