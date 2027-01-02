"""Looks chosen after the score. None of them changes a vote.

    python3 experiments/second-recorder/after.py"""
import csv, datetime, gzip, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt")))
key = lambda r: (r["recording"], round(float(r["begin"]), 2))
week = lambda n: (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7
B = rows(HERE.parent / "turn-to-starter/begin.csv.gz")


def load(folder):
    T = {k: [] for k in ("beginnings", "planted", "near")}
    for h in ("odd", "even"):
        for k in T: T[k] += rows(pathlib.Path(folder) / h / f"{k}.csv.gz")
    return T


def hit(X, limit=3.6, spot=5.0):
    return np.array([float(r["score"]) >= limit and float(r["off"]) <= spot for r in X], float)


for name, folder in (("VAC2018-510", HERE / "results"), ("BLE2018-384", HERE.parent / "turn-to-starter/results")):
    T = load(folder); K = {key(r): r for r in B if r["recorder"] == name}
    R = [r for r in T["beginnings"] if r["turned"] == "0"]; at = {key(r): i for i, r in enumerate(R)}
    N = [r for r in T["near"] if abs(int(r["degrees"])) in (12, 16)]; ni = np.array([at[key(r)] for r in N])
    W = np.array([week(r["recording"]) for r in R]); ws, wi = np.unique(W, return_inverse=True)
    g = np.random.default_rng(0); C = np.stack([np.bincount(d, minlength=len(ws)) for d in g.integers(len(ws), size=(4000, len(ws)))]).astype(float)
    pace = np.array([float(K[key(r)]["pace"]) for r in R]); rule = np.array([float(K[key(r)]["loud"]) >= 18 and K[key(r)]["before60"] == "0" for r in R])

    def corr(k, limit=3.6):
        f = hit(R, limit); c = np.bincount(ni, hit(N, limit), len(R)); n = np.bincount(ni, None, len(R))
        S = np.stack([np.bincount(wi[k], v[k], len(ws)) for v in (f, np.ones(len(R)), c, n)])
        st = lambda F, M, Cc, Nn: (F / M - Cc / Nn) / (1 - Cc / Nn)
        with np.errstate(all="ignore"):
            lo, hi = np.nanpercentile(st(*(C @ S.T).T), (2.5, 97.5))
        return f"{k.sum()}: raw {100 * f[k].mean():.1f}%, beside {100 * c[k].sum() / n[k].sum():.1f}%, corrected {100 * st(*S.sum(1)):.1f}% ({100 * lo:.1f} to {100 * hi:.1f})"

    print(name)
    every = np.ones(len(R), bool)
    for limit in (3.6, 5, 7, 10, 20):
        P = T["planted"]; a = hit([r for r in P if r["level"] == "5.8"], limit); b = hit([r for r in P if r["level"] == ""], limit)
        f = hit(R, limit)
        print(f"  score limit {limit}: planted 5.8 dB {int(a.sum())}/{len(a)}, nothing {int(b.sum())}/{len(b)}; {corr(every, limit)}; rule of use {100 * f[rule].mean():.1f}%, others {100 * f[~rule].mean():.1f}%")
    for a, z in ((0, .5), (.5, .7), (.7, 1.4)):
        print(f"  pace {a} to {z} s, {corr((pace >= a) & (pace < z))}")
    print(f"  rule of use, {corr(rule)}")
    print(f"  others, {corr(~rule)}")
    f = hit(R); sc = np.array([float(r["score"]) for r in R]); cl = np.array([int(r["clicks"]) for r in R])
    nf = hit(N) > 0
    print(f"  finds before beginnings: median score {np.median(sc[f > 0]):.1f}, median clicks {np.median(cl[f > 0]):.0f}; beside: median score {np.median([float(r['score']) for r, y in zip(N, nf) if y]):.1f}")
    empty = [r for r in T["planted"] if r["level"] == "" and hit([r])[0]]
    days = {}
    for r in empty: days[r["recording"][:8]] = days.get(r["recording"][:8], 0) + 1
    print(f"  finds with nothing planted: {len(empty)} on {len(days)} days, most on one day {max(days.values())}; {sum(int(r['clicks']) >= 20 for r in empty)} with 20 clicks or more; {sum(float(r['loudest']) == 0 for r in empty)} with no followed whale in that minute")
