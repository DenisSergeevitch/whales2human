"""Checks asked by @siriusfreak in review of #4020, all after the score. Run beside the table(s)."""
import numpy as np

from score import FAR, LATER, NEAR, Trains, across, draws, like, say

T = Trains()
z, bare = T.usual(T.y), T.usual(T.y, T.conditions())
near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
print("B with the conditions of C taken out")
say("  by weeks of a deployment", like(T, bare, near, later))
for name, unit in (("8 stations", np.unique(T.place, return_inverse=True)[1]), ("16 deployments", T.rec)):
    print(f"Drawing whole {name}")
    say("  A", like(T, z, near, unit=unit))
    say("  B", like(T, z, near, later, unit=unit))
    say("  C", like(T, bare, near, unit=unit))
    say("  B with the conditions of C taken out", like(T, bare, near, later, unit=unit))
print("Paces shuffled within deployment and day, 400 times")
day = np.unique(T.rec * 100000 + (T.h // 24).astype(int), return_inverse=True)[1]
o, rng, out = np.argsort(day, kind="stable"), np.random.default_rng(1), []
for _ in range(400):
    y = np.empty(len(T.y))
    y[o] = T.y[np.lexsort((rng.random(len(T.y)), day))]
    u = T.usual(y)
    out.append((like(T, u, near, reps=1)[0], like(T, u, near, later, reps=1)[0]))
for name, v in zip("AB", np.array(out).T):
    print(f"  {name} {v.mean():+.3f} ({np.percentile(v, 2.5):+.3f} to {np.percentile(v, 97.5):+.3f})")
print("Spacings below 7.0 ms only, as in the Gulf")
m = T.sp < 7.0
for name, p, q in (("A", near, None), ("B", near, later)):
    say("  " + name, like(T, z, tuple(x[m[p[0]] & m[p[1]]] for x in p), None if q is None else tuple(x[m[q[0]] & m[q[1]]] for x in q)))
U = Trains(sized=False)
u = U.usual(U.y)
print("Other stations, any size, by hours apart")
for lo, hi in ((-0.5, 0.5), (0.5, 3.1), (3.1, 24), (24, 240)):
    say(f"  {max(lo, 0)} to {hi} h", like(U, u, across(U, (lo, hi)), reps=1000))
print("Trains of one recording")
R = np.array([r for r in __import__("csv").DictReader(__import__("gzip").open("clear-trains.csv.gz", "rt"))])
ok = [r for r in R]
f = np.array([r["file"] for r in ok])
start, end = (np.array([float(r[k]) for r in ok]) for k in ("start", "end"))
assert len(f) == len(T.y) and np.allclose(np.log([float(r["pace"]) for r in ok]), T.y)
by = {}
for k, name in enumerate(f):
    by.setdefault(name, []).append(k)
apart, twin, drop = [], 0, set()
for g in by.values():
    for a, i in enumerate(g):
        for j in g[a + 1:]:
            if start[i] == start[j]:
                twin += 1
                drop.add(j)
            if end[i] < start[j] or end[j] < start[i]:
                apart.append((i, j))
apart = tuple(np.array(x) for x in zip(*apart))
differ = abs(T.sp[apart[0]] - T.sp[apart[1]]) >= FAR
print(f"  {len(differ)} pairs that do not overlap, {differ.mean():.0%} read 0.15 ms apart or more")
say("  their likeness", like(T, z, tuple(x[differ] for x in apart)))
keep = np.ones(len(T.y), bool)
keep[list(drop)] = False
print(f"  {twin} pairs share the recording and the start")
say("  A without the second of each", like(T, z, tuple(x[keep[near[0]] & keep[near[1]]] for x in near)))
