"""Tracks whose own two ends lie farther apart than a whale can swim. Asked by @weals-theater on #3784 (row 2695 of ends.csv.gz). Made after all scores, no vote.

    python3 own_ends.py          # own-ends.txt

Such a track has a wrong distance at one end, or two whales in it. How many are there, and what is left of the rule by distance ("sure" in again.py) without them?"""
import numpy as np

import again as G
import more as M

A = G.A
g = {k: np.array([float(q[k]) for q in G.ROWS]) for k in ("x0", "y0", "from0", "x1", "y1", "till1", "range")}
over = np.hypot(g["x1"] - g["x0"], g["y1"] - g["y0"]) - G.FAST * (g["till1"] - g["from0"] + 1)
season = np.array([next(s for s, v in A.SEASONS.items() if q["deployment"] in v) for q in G.ROWS])
print("row 2695 of the table:", f"{over[2694]:.0f} m too far")
for s in ("test", "development"):
    for lo, hi in ((0, 2000), (2000, 3000), (3000, 4000)):
        m = (season == s) & (g["range"] >= lo) & (g["range"] < hi)
        band = G.SURE[s][np.digitize(g["range"][m], [2000, 2500, 3000, 3500])]
        print(f"  {s}, {lo} to {hi} m away: {m.sum()} tracks, own ends too far apart {np.mean(over[m] > 0):.1%}, by more than 300 m {np.mean(over[m] > 300):.1%}, by more than the spare way of the rule {np.mean(over[m] > band):.1%}")
print("likeness by the rule of the second step, test seasons, whole days drawn again")
rng = np.random.default_rng(11)
for what in ("depth", "sideways", "pace"):
    P, y, e = M.values("test", what, "sure") if what != "depth" else (lambda Q: (Q, Q.W.plain(), np.ones(len(Q.i))))(G.Later("test", "sure"))
    bad = over[season == "test"] > 0
    good = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
    for say, m in (("all", good), ("without tracks whose own ends lie too far apart", good & ~bad[P.i] & ~bad[P.j])):
        w = 1 / np.maximum(np.bincount(P.j[m], minlength=len(y)), 1)[P.j[m]]
        n = len(P.names)
        a, b = np.bincount(P.day[m], w * e[m] * y[P.i[m]] * y[P.j[m]], n), np.bincount(P.day[m], w * e[m] ** 2 * (y[P.i[m]] ** 2 + y[P.j[m]] ** 2) / 2, n)
        a, b = a[b > 0], b[b > 0]
        k = rng.integers(len(a), size=(A.REPS, len(a)))
        lo, hi = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
        t = np.mean(rng.choice([-1.0, 1.0], (20000, len(a))) @ a >= a.sum() - 1e-9)
        print(f"  {what}, {say}: {a.sum() / b.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {m.sum()} pairs, {len(set(P.j[m]))} later whales, {len(a)} days, days turned as high {t:.4f}")
