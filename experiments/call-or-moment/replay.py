#!/usr/bin/env python3
"""The two counts once more from the published tables alone, written apart from score.py. Needs numpy.   python3 replay.py [first]

Without a word the mended counts (third part of plan.md), with "first" the first ones."""
import csv, gzip, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).parent; END = "" if sys.argv[1:] == ["first"] else "-mended"
X = "way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3".split()
def rows(name):
    with gzip.open(HERE / name, "rt") as f: return list(csv.DictReader(f))
pool = [r for r in rows(f"pool-moments{END}.csv.gz") if r["marked"] == "0"]; calls = rows(f"call-moments{END}.csv.gz")
vec = lambda R: np.array([[float(r[k]) for k in X] for r in R])
A, y = vec(pool), np.array([float(r["after"]) for r in pool]); sites = sorted({r["place"] for r in pool}); W = np.linalg.pinv(np.cov(A.T))
design = lambda R, V: np.hstack([V, np.array([[float(r["place"] == s) for s in sites] for r in R])])
beta = np.linalg.lstsq(design(pool, A), y, rcond=None)[0]; guess = design(pool, A) @ beta
hour = lambda c: c / 3600 % 24; season = lambda c: c / 86400 % 365.25
def apart(a, b, n): d = abs(a - b); return min(d, n - d)
by = {}
for i, r in enumerate(pool): by.setdefault((r["place"], r["ascent"]), []).append(i)
out = []
for r in calls:
    c = float(r["clock"]); v = vec([r])[0]; k = [i for i in by.get((r["place"], r["ascent"]), []) for q in [float(pool[i]["clock"])] if apart(hour(q), hour(c), 24) <= 4 and apart(season(q), season(c), 365.25) <= 60 and q // 86400 != c // 86400]
    k.sort(key=lambda i: float((A[i] - v) @ W @ (A[i] - v))); taken, blocks = [], set()
    for i in k:
        if pool[i]["block"] not in blocks: blocks.add(pool[i]["block"]); taken.append(i)
        if len(taken) == 8: break
    if len(taken) >= 5: g = float((design([r], v[None]) @ beta)[0]); out.append((r["kind"], r["ascent"], int(c // 86400), float(r["after"]) - np.mean([y[i] + g - guess[i] for i in taken])))
def tell(name, R):
    d = {}
    for r in R: d.setdefault(r[2], []).append(r[3])
    s = np.array([[sum(v), len(v)] for v in d.values()]); g = np.random.default_rng(8); m = s[g.integers(0, len(s), (20000, len(s)))].sum(1); m = m[:, 0] / m[:, 1]; print(f"{name}: {len(R)} calls on {len(d)} dates, {np.mean([r[3] for r in R]):+.3f} ({np.percentile(m, 2.5):+.3f} to {np.percentile(m, 97.5):+.3f})")
print("Call less like moments. Limits from the dates of the calls alone, so a little narrower than in the full counts")
tell("old calls after an ascent (first count)", [r for r in out if r[0] == "old" and r[1] == "1"]); tell("all old calls", [r for r in out if r[0] == "old"]); tell("fresh calls (second count)", [r for r in out if r[0] == "fresh"]); tell("together", out)
