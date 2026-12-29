"""Is the common course one whale swimming on? The check that broke T-2135 (../../discoveries/whales-or-instruments.md), for whales told apart by size. After all scores, no vote.

    python3 behind.py > behind.txt

One whale that swims on is heard next AHEAD of where it was last heard, on the side it was moving to. A later whale BEHIND it is another one, unless the first turned back.
If the likeness of whales of different size came from single whales read as two, it would sit in the pairs ahead only."""
import csv

import numpy as np

import sizes as Z
from both_ends import ENDS

wrap = lambda a: np.angle(np.exp(1j * a))


def by_runs(W, z, i, j, rng):
    c = np.cos(W.a[i] - W.a[j]) if W.what == "sideways" else np.ones(len(i))
    w = 1 / np.bincount(j, minlength=len(z))[j]
    day = (W.start[j] // 86400).astype(int)
    u = np.unique(day)
    run = np.cumsum(np.r_[0, np.diff(u) > 1])[np.searchsorted(u, day)]
    a, b = np.bincount(run, w * c * z[i] * z[j]), np.bincount(run, w * c * c * (z[i] ** 2 + z[j] ** 2) / 2)
    q = rng.integers(len(a), size=(Z.REPS, len(a)))
    return *np.percentile(a[q].sum(1) / b[q].sum(1), [2.5, 97.5]), len(a)


for what in ("sideways", "depth", "pace"):
    W, rng = Z.Whales(what, "ranged.csv"), np.random.default_rng(6)
    z = W.plain()
    r = [q for q in csv.DictReader(open("ranged.csv")) if q[what] and q["clear"] == "1"]
    g = {k: np.array([float(ENDS[int(q["row"])][k]) for q in r]) for k in ("x0", "y0", "x1", "y1")}
    b0, b1 = np.arctan2(g["y0"], g["x0"]), np.arctan2(g["y1"], g["x1"])
    side = np.array([float(q["sideways"] or "nan") for q in r])
    own = (np.sign(wrap(b1 - b0)) == np.sign(side))[np.isfinite(side)]
    way = 1 if own.mean() > .5 else -1
    print(f"{what}: sideways speed and the turn of the bearing in one track have {'one sign' if way > 0 else 'opposite signs'} in {max(own.mean(), 1 - own.mean()):.0%}")
    for kind in ("other", "same"):
        i, j = W.pairs(1, 45, kind)
        turn = np.degrees(wrap(b0[j] - b1[i])) * np.sign(side[i]) * way      # degrees from the end of the one to the start of the other, positive: ahead
        a, b = (turn > 5) & (turn < 90), (turn < -5) & (turn > -90)
        print(f"  {'different size' if kind == 'other' else 'one size'}: {a.sum()} pairs ahead, {b.sum()} behind. If every pair ahead that has no match behind were one whale: {max(a.sum() - b.sum(), 0) / (a.sum() + b.sum()):.0%} of them")
        for name, m in (("ahead, 5 to 90 degrees", a), ("behind, 5 to 90 degrees", b), ("behind, 12 to 90 degrees", (turn < -12) & (turn > -90))):
            print(f"    {name}: {Z.text(Z.likeness(W, z, i[m], j[m], rng))}")
            if kind == "other":                                              # C26 of our Codex agent: draw whole runs of dates anew and not single dates
                lo, hi, n = by_runs(W, z, i[m], j[m], np.random.default_rng(8))
                print(f"      whole runs of dates drawn anew: {lo:+.2f} to {hi:+.2f}, {n} runs")
