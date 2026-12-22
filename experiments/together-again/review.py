"""After the comment on #1565 by @tutaf: the pair that leans one way, and the zero of the depth sensors. review.py DIR"""
import sys
from itertools import combinations

import numpy as np

import together_again as g
from tags import dives, load

LO = g.TAGGED + 3 * g.HOUR
SKIP = {"4405841", "4405963"}


def joint(go, move, near, skip):
    """as together_again.joint, with one pair left out if skip"""
    n = 0
    for x, y in combinations(sorted(go), 2):
        if skip and {x, y} == SKIP:
            continue
        a = go[x][(go[x] >= LO) & (go[x] < g.STOP)]
        b = go[y] + (move[y] - move[x] if move else 0)
        n += (abs(a[:, None] - b[None, :]).min(1) <= near).sum()
    return n


def line(name, go, near, skip=False, n=9999):
    rng = np.random.default_rng(1)
    real = joint(go, None, near, skip)
    null = np.array([joint(go, {t: rng.uniform(-g.SHIFT, g.SHIFT) for t in go}, near, skip) for _ in range(n)])
    print(f"  {name:52s} {real}, by chance {null.mean():.1f}, p {(1 + (null >= real).sum()) / (n + 1):.4f}")


d = {w: v for w, v in load(sys.argv[1]).items() if w in g.GROUP}
zero = {}
for w, (t, z) in d.items():                                           # commonest depth near the surface, in steps of 0.1 m
    q = z[(z > -5) & (z < 5)]
    h, e = np.histogram(q, np.arange(-5, 5.05, .1))
    zero[w] = round(float(e[h.argmax()] + .05), 2)
print("commonest reading near the surface, m:", zero)
raw = {w: dives(*v) for w, v in d.items()}
fix = {w: dives(t, z - zero[w]) for w, (t, z) in d.items()}
for k, what in enumerate(("departures", "arrivals")):
    a, b = raw["4405841"][:, k], raw["4405963"][:, k]
    a = a[(a >= LO) & (a < g.STOP)]
    lag = (b[None, :] - a[:, None])[np.arange(len(a)), abs(b[None, :] - a[:, None]).argmin(1)]
    print(f"4405963 against 4405841, nearest {what} within 120 s: follows {((lag > 0) & (lag <= 120)).sum()}, leads {((lag < 0) & (lag >= -120)).sum()}")
for name, x in (("as read", raw), ("sensor zero corrected", fix)):
    print(name)
    go, up = {w: v[:, 0] for w, v in x.items()}, {w: v[:, 1] for w, v in x.items()}
    line("departures within 60 s", go, 60)
    line("departures within 120 s", go, 120)
    line("departures within 120 s, without 4405841-4405963", go, 120, True)
    line("arrivals within 60 s", up, 60)
    line("arrivals within 60 s, without 4405841-4405963", up, 60, True)
