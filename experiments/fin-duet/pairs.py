"""More checks chosen AFTER the score of duet.py: who carries the pull, and does it follow the travel time of sound?

usage: python3 -I pairs.py NOTES_CSV
"""
import os, sys, warnings
from datetime import datetime, timezone
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duet

np.seterr(all="ignore")
warnings.simplefilter("ignore")
size = lambda P, E: np.hypot(*duet.pull(P, E))
tr = duet.load(sys.argv[1])
own, T = {}, {}
for i, j in duet.overlaps(tr):
    z = duet.table(tr, [(i, j)], own)
    if z:
        T[i, j] = z
P = np.concatenate([z[0] for z in T.values()])
E = np.concatenate([z[1] for z in T.values()])
two = np.concatenate([np.full(len(z[0]), k) for k, z in enumerate({q: T[q] for q in T}.values())])
keys = list(T)
name = {}
for k, (i, j) in enumerate(keys):
    name.setdefault((min(i, j), max(i, j)), []).append(k)
print(f"all: {len(P)} intervals, {len(name)} pairs, pull {size(P, E):.3f} s")

out = sorted((size(P[~np.isin(two, k)], E[~np.isin(two, k)]), q) for q, k in name.items())
print("without one pair: lowest", " ".join(f"{a:.3f}" for a, _ in out[:5]), "highest", f"{out[-1][0]:.3f}")
gone = np.concatenate([name[q] for _, q in out[:5]])
print(f"without the five pairs that carry most: {size(P[~np.isin(two, gone)], E[~np.isin(two, gone)]):.3f} s, {(~np.isin(two, gone)).sum()} intervals")
who = sorted((size(P[[i not in keys[k] for k in two]], E[[i not in keys[k] for k in two]]), i) for i in {i for q in keys for i in q})
print("without one singer: lowest", " ".join(f"{a:.3f}" for a, _ in who[:5]))

# does each pair lean the same way as the rest? its slope on the wave fitted to all the others
S = np.zeros((len(name), 3))
for m, (q, k) in enumerate(name.items()):
    g = np.isin(two, k)
    c, s = duet.pull(P[~g], E[~g])
    h = np.hypot(c, s)
    w = (c * np.cos(2 * np.pi * P[g]) + s * np.sin(2 * np.pi * P[g])) / h
    w = w - w.mean()
    S[m] = (w * E[g]).sum(), (w * w).sum(), g.sum()
g = S[:, 2] >= 30
print(f"pairs with 30 intervals or more: {g.sum()}, leaning the way of the others {(S[g, 0] > 0).sum()}; "
      f"slope on the wave of the others {S[:, 0].sum() / S[:, 1].sum():.3f} s")

print("pull if the sound is given another travel time (times the true one; 0 is the moment of singing):")
true = duet.C
for f in (-2, -1, -.5, 0, .25, .5, .75, 1, 1.25, 1.5, 2, 3):
    duet.C = true / f if f else 1e9
    row = []
    for lo, hi in ((3, 40), (3, 12), (12, 40)):
        z = duet.table(tr, duet.overlaps(tr, 120), own, lo=lo, hi=hi)
        row.append(f"{lo} to {hi} km {size(z[0], z[1]):.3f}")
    print(f"  {f:5.2f}: " + ", ".join(row))
duet.C = true
print("starting day, intervals, pull of the days with 200 or more:")
D = np.concatenate([z[2] for z in T.values()])
for q in np.unique(D):
    g = D == q
    if g.sum() >= 200:
        b = duet.pull(P[g], E[g])
        print(f"  {datetime.fromtimestamp(q * 86400, timezone.utc).date()} {g.sum():5d}  cos {b[0]:+.3f} sin {b[1]:+.3f}")

print("singers 12 to 40 km apart, pull at the moment of singing (nobody has heard anything yet) and at the arrival; real, then 200 made-up worlds of each kind:")
import after


def far(t):
    r = []
    for c in (1e9, true):
        duet.C = c
        z = duet.table(t, duet.overlaps(t, 120), lo=12)
        r.append(size(z[0], z[1]))
    duet.C = true
    return r


real = far(tr)
print(f"  real: singing {real[0]:.3f}, arrival {real[1]:.3f}")
for name in ("no link", "measured loss", "twice", "3 times", "reaction up to 0.2", "reaction up to 0.3"):
    rng = np.random.default_rng([12, *name.encode()])
    B = np.array([far(after.world(tr, name, rng)) for _ in range(200)])
    print(f"  {name}: singing {B[:, 0].mean():.3f} (at least the real one in {(B[:, 0] >= real[0]).mean():.3f}), "
          f"arrival {B[:, 1].mean():.3f} ({(B[:, 1] >= real[1]).mean():.3f})", flush=True)
