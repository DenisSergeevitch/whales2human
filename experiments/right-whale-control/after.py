"""Checks added after the score. python after.py INPUTS [MAURY_FILE]"""
import collections
import csv
import sys

import numpy as np

import right_whales as R
from right_whales import W

root = sys.argv[1]
d = R.sample(root)
y = np.array([x["struck"] for x in d])
g, year, v = (np.array([x[k] for x in d]) for k in ("ground", "year", "v"))
early = np.array([x["early"] for x in d]) == 1

print("A. each early voyage left out")
out = {k: R.estimate([x for x in d if x["v"] != k], y[v != k], draws=1000) for k in np.unique(v[early])}
lo, hi = min(out, key=lambda k: out[k][0]), max(out, key=lambda k: out[k][0])
for name, k in (("lowest", lo), ("highest", hi)):
    print("  ", name, k, int((early & (v == k)).sum()), "early days", round(out[k][0], 3), np.round(out[k][1], 3))
print("   of", len(out), "intervals above 0:", sum(o[1][0] > 0 for o in out.values()), "; b at least 0.37:", sum(o[0] >= R.HALF for o in out.values()))

print("B. calendar years held one by one, and as one straight line")


def fine(rows, line, terms=("ground",)):
    X = R.matrix(rows, terms)
    yy = np.array([x["year"] for x in rows])
    extra = [(yy - 1845) / 10] if line else [(yy == k).astype(float) for k in np.unique(yy)[1:]]
    return np.column_stack([X, *extra])


def boot(X, s, unit, draws=2000, seed=R.SEED):
    first = W.fit(X, s)
    b, _ = W.boot(X, s, unit, draws, np.random.default_rng(seed), first)
    return round(first[1], 3), np.round(np.percentile(b, [2.5, 97.5]), 3)


for line in (False, True):
    print("  ", "line" if line else "single years", *boot(fine(d, line), y, v))

print("C. ground-years drawn in place of voyages")
print("   years held", *boot(R.matrix(d, R.MAIN), y, np.array([f"{a}{b}" for a, b in zip(g, year)])), "  years free", *boot(R.matrix(d, ("ground",)), y, np.array([f"{a}{b}" for a, b in zip(g, year)])))

print("D. other grounds sizes and early limits, years free")
for km in (500, 1000, 2000):
    q = R.sample(root, km=km)
    R.show(f"   {km} km, years free", q, terms=("ground",), draws=1000)
a = [x for x in W.lags(R.days(root)) if 30 < x["lat"] < 61 and not x["silent"]]
for lo, hi in ((0, 1), (1, 2.4), (2.4, 5)):
    R.show(f"   years {lo} to {hi} against 5 to 26, years free", [dict(x, early=float(x["lag"] < hi)) for x in a if lo <= x["lag"] < hi or 5 <= x["lag"] < 26], terms=("ground",), draws=1000)
first = [x for x in a if x["lag"] < 1]
print("   first year:", {k: (len(z), len({x['v'] for x in z}), round(np.mean([x['struck'] for x in z]), 2)) for k in R.GROUNDS for z in [[x for x in first if x["ground"] == k]] if z})

print("   years free, other choices")
free = ("ground",)
R.show("   'Whale' counted as right whale, north of 40 N", R.sample(root, ("Right", "Whale"), lat=(40, 61)), terms=free, draws=1000)
R.show("   right whales north of 40 N", R.sample(root, lat=(40, 61)), terms=free, draws=1000)
R.show("   10 to 50 N", R.sample(root, lat=(10, 50)), terms=free, draws=1000)
R.show("   days with any strike", d, (y > 0).astype(float), terms=free, draws=1000)
R.show("   silent voyages kept", R.sample(root, silent=True), terms=free, draws=1000)
R.show("   years 5 to 7.4 against 7.4 to 26", [dict(x, early=float(x["lag"] < 7.4)) for x in a if 5 <= x["lag"] < 26], terms=free, draws=1000)
for name, c in (("Maury", 0), ("Census", 1)):
    for terms in (free, R.MAIN):
        R.show(f"   {name} only, {'+'.join(terms)}", [x for x in d if x["coml"] == c], terms=terms, draws=1000)
out = [W.fit(R.matrix([x for x in d if x["v"] != k], free), y[v != k])[1] for k in np.unique(v[early])]
print("   each early voyage left out, years free", round(min(out), 3), "to", round(max(out), 3))
b, i, without, word = R.decide(d, y, 5000, free)
print("   the planned rule without years would say:", word, round(b, 3), np.round(i, 3), np.round(without, 3))
print("   made-up trials for single years: planted b, mean estimate, SD, interval above 0")
rng, X = np.random.default_rng(5), fine(d, False)
for world in ("none", "published"):
    z = [boot(X, R.made_up(d, world, rng).astype(float), v, 100, 1) for _ in range(150)]
    print("     ", world, round(np.mean([q[0] for q in z]), 2), round(np.std([q[0] for q in z]), 2), round(np.mean([q[1][0] > 0 for q in z]), 2))
print("E. the paper's curve, k((1 - f)/f + exp(-lag/c)), one point per year of lag, weight root of the days")


def curve(rows, end=26):
    n, s = np.zeros(end), np.zeros(end)
    for x in rows:
        if x["lag"] < end:
            n[int(x["lag"])] += 1
            s[int(x["lag"])] += x["struck"]
    at = np.arange(end)[n > 0]
    p, w = s[n > 0] / n[n > 0], np.sqrt(n[n > 0])
    best = None
    for c in np.geomspace(.05, 1000, 400):
        Z = np.column_stack([np.ones(len(at)), np.exp(-at / c)])
        k, *_ = np.linalg.lstsq(Z * np.sqrt(w)[:, None], p * np.sqrt(w), rcond=None)
        sse = (w * (p - Z @ k) ** 2).sum()
        if best is None or sse < best[0]:
            best = sse, c, k
    flat = (w * (p - np.average(p, weights=w)) ** 2).sum()
    return best[1], best[2][1] / best[2].sum(), 1 - best[0] / flat


for name, rows in (("sperm, all voyages, 10 to 50 N", W.lags(W.load(root)[0])), ("right, all voyages, 30 to 61 N", [x for x in W.lags(R.days(root)) if 30 < x["lat"] < 61]),
                   ("right, silent left out, 30 to 61 N", a), ("right, all voyages, 10 to 50 N", W.lags([x for x in R.days(root) if x["lat"] < 50]))):
    c, f, r2 = curve(rows)
    u, rng, many = sorted({x["v"] for x in rows}), np.random.default_rng(R.SEED), []
    by = collections.defaultdict(list)
    for x in rows:
        by[x["v"]].append(x)
    for _ in range(300):
        many.append(curve([x for k in rng.choice(u, len(u)) for x in by[k]])[:2])
    m = np.percentile(many, [2.5, 97.5], axis=0)
    print(f"   {name:36} fall {f:.0%} ({m[0][1]:.0%} to {m[1][1]:.0%}), scale {c:.1f} years ({m[0][0]:.1f} to {m[1][0]:.0f}), R2 {r2:.2f}")

if len(sys.argv) > 2:
    print("F. were fewer whales in sight later? Maury's file says one whale or more than one")
    size = {}
    with open(sys.argv[2], encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["Species"] == "Right" and r["Number_Whales"]:
                key = (r["VoyageID"], int(r["Year"]), int(r["Month"]), int(r["Day"]))
                size[key] = max(size.get(key, 0), 2 if ">" in r["Number_Whales"] else min(2, int(float(r["Number_Whales"]))))
    full = collections.defaultdict(list)
    for r in W.rows(root):
        full[r["VIDYearSSeq"].split(":")[0], float(r["Jul"])] = (int(float(r["Year"])), int(float(r["Month"])), int(float(r["Day"])))
    name = lambda x: x["v"] if x["v"].startswith("AV") else f"AV{int(float(x['v'])):05d}"
    m = np.array([size.get((name(x), *full[x["v"], x["t"]]), 0) for x in d])
    for e in (True, False):
        z = m[(early == e) & (m > 0)]
        print("  ", "early" if e else "late", "days with a number", len(z), "of", int((early == e).sum()), "more than one", round(np.mean(z == 2), 3), "struck a day: one", round(y[(early == e) & (m == 1)].mean(), 3), "more", round(y[(early == e) & (m == 2)].mean(), 3))
    k = m > 0
    q = [x for x, z in zip(d, k) if z]
    for terms in (R.MAIN, ("ground",)):
        X = R.matrix(q, terms)
        print("  ", "+".join(terms), "same days", *boot(X, y[k], v[k]), " number of whales held", *boot(np.column_stack([X, m[k] == 2]).astype(float), y[k], v[k]))
