"""Readings after the score, none of them planned.   python3 -I after.py pieces.csv [../pacific-pace-hour/pieces.csv]"""
import csv
import datetime as dt
import importlib.util
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).resolve().parent / "score.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
np.seterr(invalid="ignore")


class Part(C.Table):
    """the table cut to some pieces, so that means and weights are those of the cut"""

    def __init__(self, T, m):
        for k, v in vars(T).items():
            setattr(self, k, v[m] if isinstance(v, np.ndarray) else v)
        self.rec = np.unique(self.dep, return_inverse=True)[1]
        self.week = np.unique(self.week, return_inverse=True)[1]


def both(name, T, y=None, c=()):
    z = T.usual(T.y if y is None else y, c)
    p, q = T.pairs(C.NEAR), T.pairs(C.DAYS)
    if len(set(T.week[p[0]])) < 5:
        return print(f"{name:58s} too few: {len(p[0])} pairs in {len(set(T.week[p[0]]))} weeks")
    a, b = C.like(T, z, p), C.like(T, z, p, q)
    print(f"{name:58s} A {a[0]:+.2f} ({a[1]:+.2f} to {a[2]:+.2f})  B {b[0]:+.2f} ({b[1]:+.2f} to {b[2]:+.2f})  {len(p[0])} pairs, {len(set(T.week[p[0]]))} weeks")
    return a


T = C.Table(sys.argv[1])
fast, others = T.y < np.log(.8), T.sounds - T.clicks
F, S = Part(T, fast), Part(T, ~fast)
print("1. Who is there? Slow clickers (0.8 s or more) and the rest, each against its own mean")
both("all", T)
both("only whether slow or not", T, (~fast).astype(float))
both("slow or not taken out", T, c=[(~fast).astype(float)])
both("paces below 0.8 s", F)
both("paces of 0.8 s and more", S)

print("2. The crowd. A slow whale makes fewer sounds itself, so C took out part of the pace. Here only the sounds of others")
crowd = lambda t: [np.log(t.sounds - t.clicks + 3)]
rest = lambda t: t.conditions()[1:3] + t.conditions()[4:]
both("others' sounds taken out", T, c=crowd(T))
both("others' sounds, noise, loudness and hour taken out", T, c=crowd(T) + rest(T))
both("the same, paces below 0.8 s", F, c=crowd(F) + rest(F))

print("3. One whale again? Alone it is likely, in company less so. Paces below 0.8 s")
for name, lo, hi in (("fewer than 5 sounds of others in both", -99, 5), ("5 to 20", 5, 20), ("20 and more", 20, 999), ("40 and more", 40, 999)):
    o = F.sounds - F.clicks
    both("   " + name, Part(F, (o >= lo) & (o < hi)))

print("4. How far does it reach? Paces below 0.8 s, slow or not taken out by the cut")
z = F.usual(F.y)
for lo, hi in ((.15, .4), (.4, .9), (.9, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240)):
    C.say(F, f"   {lo} to {hi} h apart", z, F.pairs((lo, hi)))

print("5. Better or fewer pieces")
both("15 clicks or more", Part(T, T.clicks >= 15))
R = [r for r in csv.DictReader(open(sys.argv[1])) if r["pace"]]
first = {(r["deployment"], r["utc"]) for r in R if r["second_pass"] == "0"}
stamp = [(d, (C.START + dt.timedelta(seconds=round(h * 3600))).isoformat(timespec="seconds")) for d, h in zip(T.dep, T.h)]
both("half-hour looks only, without the second pass", Part(T, np.array([s in first for s in stamp])))
rank = np.argsort(np.argsort(T.y)) / len(T.y)
both("ranks in place of paces", T, rank)
visit = np.r_[0, np.cumsum((np.diff(T.h) > 12) | (np.diff(T.rec) != 0))]
p = T.pairs(C.NEAR)
Z = T.usual(T.y)
V = np.unique(visit[p[0]])
r = []
for v in V:
    m = visit[p[0]] == v
    r.append(((Z[p[0][m]] * Z[p[1][m]]).mean(), ((Z[p[0][m]] ** 2 + Z[p[1][m]] ** 2) / 2).mean()))
r = np.array(r)
rng = np.random.default_rng(0)
B = [(lambda k: r[k, 0].sum() / r[k, 1].sum())(rng.integers(len(r), size=len(r))) for _ in range(4000)]
print(f"every visit alike (visits: gaps of 12 h or more)           A {r[:, 0].sum() / r[:, 1].sum():+.2f} ({np.percentile(B, 2.5):+.2f} to {np.percentile(B, 97.5):+.2f})  {len(r)} visits")
w = [C.like(T, Z, tuple(v[T.week[p[0]] != k] for v in p), reps=2)[0] for k in np.unique(T.week[p[0]])]
print(f"any one week left out: A {min(w):+.2f} to {max(w):+.2f}")

print("6. As a forecast that looks only back: the mean of the pieces 0.9 to 3.1 h before, weight from the other places")
for name, t in (("all", T), ("paces below 0.8 s", F)):
    y = np.empty(len(t.y))                                   # value against the mean of the EARLIER pieces of the deployment
    n = np.zeros(len(t.y), int)
    for g in range(t.rec.max() + 1):
        k = np.flatnonzero(t.rec == g)
        for a, i in enumerate(k):
            e = k[:a][t.h[k[:a]] < t.h[i] - 3.1]
            n[i], y[i] = len(e), t.y[e].mean() if len(e) else np.nan
    q = t.pairs(C.NEAR)
    late = np.unique(q[1])
    late = late[n[late] >= 10]
    m = np.array([t.y[q[0][q[1] == i]].mean() - y[i] for i in late])
    d = t.y[late] - y[late]
    f = np.zeros(len(late))
    for g in np.unique(t.place[late]):
        o = t.place[late] == g
        f[o] = m[o] * (m[~o] @ d[~o]) / (m[~o] @ m[~o])
    W = np.unique(t.week[late], return_inverse=True)[1]
    D = rng.multinomial(W.max() + 1, np.ones(W.max() + 1) / (W.max() + 1), size=4000)
    s0, s1 = np.bincount(W, (d - f) ** 2), np.bincount(W, d ** 2)
    x = 100 * ((D @ s0) / (D @ s1) - 1)
    print(f"   {name}: squared error {100 * (s0.sum() / s1.sum() - 1):+.1f}% ({np.percentile(x, 2.5):+.1f} to {np.percentile(x, 97.5):+.1f}), {len(late)} pieces, {W.max() + 1} weeks")

if len(sys.argv) > 2:
    print("7. The four places of T-2636 by the measure of this page (same program for the pace, six looks a day)")
    C.EAST.update(kauai=-159.5, phr=-175.6, wake=166.6, saipan=145.3)
    rows, path = list(csv.DictReader(open(sys.argv[2]))), Path("/tmp/t2636.csv")
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow("deployment utc sounds noise pace clicks unevenness level spacing peak second clear".split())
        w.writerows([r["deployment"].replace("pipan_", ""), r["utc"], r["sounds"], r["noise"], r["pace"], r["clicks"], r["unevenness"], r["level"], "", "", "", 0] for r in rows)
    U = C.Table(path)
    both("all", U)
    both("paces below 0.8 s", Part(U, U.y < np.log(.8)))
