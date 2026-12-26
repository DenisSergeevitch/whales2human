"""After an internal review: is the link an hour later left over from the frozen weights? And when was the pair near? review.py gps.csv of the Gulf of Mexico"""
import datetime
import sys

import numpy as np

import again as g

P = g.grid(g.load(sys.argv[1]))
R = g.parts(P)
own = tuple(np.linalg.lstsq(np.c_[np.ravel([r[3] for r in R]), np.ravel([r[4] for r in R])], np.ravel([r[2] for r in R]), rcond=None)[0])
rng = np.random.default_rng(12)
a, b = "2003GoM-Pma-00843", "2013GoM-Pma-00840"
names = [k for k in P if k.endswith("00843") or k.endswith("00840")]
print("whales of the pair:", sorted(names))
b, a = sorted(names, key=lambda k: k.endswith("00843"))
near = {q for q in P[a] if q in P[b] and np.hypot(*(P[a][q] - P[b][q])) < 5}


def agree(x, y):
    x, y = np.array(x), np.array(y)
    return (x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum())


for name, w in (("frozen", g.WEIGHTS), ("fitted here", own)):
    N = g.news(P, w)
    print(f"weights {name}: {w[0]:.3f}, {w[1]:.3f}")
    for lag in range(4):
        one = [(N[a][q], N[b][q + lag]) for q in N[a] if q in near and q + lag in N[b]]
        two = [(N[b][q], N[a][q + lag]) for q in N[b] if q in near and q + lag in N[a]]
        self_ = [(N[k][q], N[k][q + lag]) for k in (a, b) for q in N[k] if q in near and q + lag in N[k]]
        print(f"  {lag} h later: 00840 later {agree(*zip(*one)):+.2f}, 00843 later {agree(*zip(*two)):+.2f}, a whale with itself {agree(*zip(*self_)):+.2f} ({len(one)}, {len(two)} hours)")
N = g.news(P, g.WEIGHTS)
H = sorted(q for q in near if q in N[a] and q in N[b])
day = lambda q: datetime.datetime.fromtimestamp(q * 3600, datetime.timezone.utc)
D = sorted({day(q).date() for q in H})
print(f"{len(H)} scored hours within 5 km on {len(D)} dates from {D[0]} to {D[-1]}; longest break {max((y - x).days for x, y in zip(D, D[1:]))} days, after", max(zip(D, D[1:]), key=lambda z: z[1] - z[0])[0])
for m in (7, 8):
    q = [h for h in H if day(h).month == m]
    r, p, hi = g.test(np.array([N[a][h] for h in q]), np.array([N[b][h] for h in q]), np.array(q) // 6, rng)
    print(f"  month {m}: {r:+.2f}, p {p:.4f}, {len(q)} hours")
