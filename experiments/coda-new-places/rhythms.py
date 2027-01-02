#!/usr/bin/env python3
"""Three rhythms as rules (g: the gaps of a coda in seconds)
 slows at the end       7 to 10 clicks; all gaps but the last three within 1.35 times of each other; m is the middle one of all but the last two; the last gap at least 1.5 m, the one before at least 1.1 m and shorter than the last; the third last at most 1.03 times the second last
 gets faster            6 clicks; first gap at least 1.7 times the smallest; down to the smallest gap none is more than 1.05 times the one before, so a small step up is allowed; the smallest is one of the last three and under 100 ms; last gap at most 1.6 times it
 even, pause, one more  5 to 7 clicks; all gaps but the last within 1.73 times of each other, then a pause at least 2.25 times the middle gap and at least 300 ms, then one click
A date is the day of the recording. DominicaCodas.csv writes the same day as 19/03/2015 and as 19-03-2015, so both are read as one.
   python3 rhythms.py [DominicaCodas.csv]    counts them in every table"""
import csv, sys, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
def slows(g): m = np.median(g[:-2]); return np.ptp(np.log(g[:-3])) < .3 and g[-1] / m >= 1.5 and g[-2] / m >= 1.1 and g[-1] > g[-2] > g[-3] * .97
def faster(g): k = g.argmin(); return k >= len(g) - 3 and k >= 2 and g[0] / g[k] > 1.7 and bool((np.diff(np.log(g[:k + 1])) < .05).all()) and g[-1] / g[k] < 1.6 and g[k] < .1
def pause(g): return np.ptp(np.log(g[:-1])) < .55 and g[-1] / np.median(g[:-1]) >= 2.25 and g[-1] >= .3
RULES = [("slows at the end", slows, (7, 8, 9, 10)), ("gets faster", faster, (6,)), ("even, pause, one more", pause, (5, 6, 7))]
def rows(path, place=None, date="date", grades=None):
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        n = int(r["nClicks"])
        if not 3 <= n <= 10 or grades and r["grade"] not in grades: continue
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
        if (g > 0).all(): yield place(r) if place else r["place"], n, g, (r[date][:10] or r["recording"][:8]).replace("/", "-")
def table(dominica=None):
    O = list(rows(HERE / "codas.csv")) + list(rows(HERE / "also-in-the-project.csv"))
    for s in ("gulf", "pacific"): O += rows(HERE.parent / f"coda-catalogue/codas-{s}.csv", date="utc")
    for r in csv.DictReader(open(HERE.parent / "caller-place/calls.csv")):
        g = np.diff([float(x) for x in r["times"].split()]); O.append(("Blake Escarpment, calls of T-3312", len(g) + 1, g, r["recording"][:8]))
    if dominica: O += rows(dominica, lambda r: "Dominica, clan " + r["Clan"], "Date")
    return O
def share(X, f, rng):
    D = collections.defaultdict(lambda: [0, 0])
    for _, n, g, d in X: D[d][0] += bool(f(g)); D[d][1] += 1
    A = np.array(list(D.values())); b = A[rng.integers(len(A), size=(4000, len(A)))].sum(1); q = 100 * b[:, 0] / b[:, 1]
    return A[:, 0].sum(), A[:, 1].sum(), np.quantile(q, .025), np.quantile(q, .975), (A[:, 0] > 0).sum(), len(A)
if __name__ == "__main__":
    O = table(sys.argv[1] if sys.argv[1:] else None); rng = np.random.default_rng(1)
    for name, f, ns in RULES:
        print(f"{name}, {min(ns)} to {max(ns)} clicks")
        for p in dict.fromkeys(o[0] for o in O):
            X = [o for o in O if o[0] == p and o[1] in ns]
            if len(X) < 15: continue
            k, n, a, b, d, e = share(X, f, rng); K = [o for o in X if f(o[2])]; print(f"  {p}: {k} of {n} = {100 * k / n:.1f} of 100 ({a:.1f} to {b:.1f} with the dates drawn again), on {d} of {e} dates; middle gap of these {1e3 * np.median([np.median(o[2]) for o in K]) if K else 0:.0f} ms; with a middle gap of 90 ms or more {sum(np.median(o[2]) >= .09 for o in K)} of {sum(np.median(o[2]) >= .09 for o in X)}")
    K = [o[2] for o in O if o[0] == "Blake Escarpment" and o[1] >= 7 and slows(o[2])]; print(f"slows at the end, Blake Escarpment: in {sum(np.ptp(np.log(g[:-2])) > np.log(1.35) for g in K)} of {len(K)} the third last gap, too, lies outside 1.35 times")
    K = [o[2] for o in O if o[0] == "Gulf of Mexico" and o[1] == 6 and faster(o[2])]; print(f"gets faster, Gulf: {sum(bool((np.diff(g[:g.argmin() + 1]) >= 0).any()) for g in K)} of {len(K)} have a small step up before the smallest gap")
    for n in (7, 8, 9, 10):
        K = [o[2] for o in O if o[0] == "Blake Escarpment" and o[1] == n and slows(o[2])]; print(f"Blake Escarpment, slows at the end, {n} clicks, {len(K)} codas, middle gaps in ms:", *np.round(1e3 * np.median(K, 0)).astype(int))
