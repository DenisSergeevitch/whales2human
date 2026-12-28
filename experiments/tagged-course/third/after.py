"""Made after the score: attempts to break it, and whether the companions' course says something about the next two minutes.

    python3 after.py DATA           DATA also holds the S19A table as s19a.csv"""
import csv
import datetime as dt
import sys
from pathlib import Path

import numpy as np

import third as T
from third import C, NEW

W, rng = T.whales(sys.argv[1]), np.random.default_rng(2)
real = {n: T.with_all(W, n, c, 0) for n, c in NEW.items()}
mean = np.mean(list(real.values()))


def verdict(name, pools, value):
    null = T.draw(pools, rng)
    print(f"{name}: {value:+.3f}, chance {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {np.mean(null >= value):.4f}", flush=True)


# ---- 1. whales of other days at the same time of day
on = {}
for r in csv.DictReader(open(Path(sys.argv[1]) / "s19a.csv", encoding="utf-8")):
    t = next((k for k in W if k[:2] + k[5:] == r["Tag"]), None)
    if t and r["TagOnTime"]:
        on[t] = (dt.datetime.strptime(r["TagOnTime"], "%H:%M:%S") - dt.datetime(1900, 1, 1)).total_seconds()
for t in ("sw15_091a", "sw15_091b", "sw15_097a", "sw15_100a", "sw15_100b"):          # an hour short, #2023
    if t in on:
        on[t] += 3600
on["sw15_061a"], on["sw15_090c"] = 9 * 3600 + 56 * 60 + 43, 10 * 3600 + 14 * 60      # by the camera, #2858
if "sw15_078c" in on:
    on["sw15_078a"] = on["sw15_078c"] - 2466.9
on.pop("sw15_090b", None)
pools = []
for new, companions in NEW.items():
    names, pool = {W[c]["name"] for c in companions}, []
    for k, w in W.items():
        if k in on and w["date"] != W[new]["date"] and w["name"] not in names:
            v = np.array([T.with_all(W, k, companions, (on[k] - on[new]) / 60 + m) for m in range(-30, 31, 5)])
            if np.isfinite(v).any():
                pool.append(v[np.isfinite(v)])
    pools.append(pool)
verdict(f"others at the same time of day, give or take half an hour, {[len(p) for p in pools]} whales", pools, mean)

# ---- 2. the same day with the clock of the new whale moved
moves = [m for m in range(-300, 301) if abs(m) >= 30]
for n, c in NEW.items():
    v = np.array([T.with_all(W, n, c, m) for m in moves])
    v = v[np.isfinite(v)]
    print(f"{n} {real[n]:+.3f}, clock moved by 30 to 300 minutes: {v.mean():+.3f}, as high in {np.mean(v >= real[n]):.0%} of {len(v)} moves")

# ---- 3. one companion, deeper water, each half of the record
for i in (0, 1):
    one = {n: dict([list(c.items())[i]]) for n, c in NEW.items()}
    print(f"companion {'first' if i == 0 else 'second'} alone: {np.mean([T.with_all(W, n, c, 0) for n, c in one.items()]):+.3f}")
for deep in (50, 200, 300, 400):
    C.DEEP = deep
    print(f"minutes below {deep} m: {[round(float(T.with_all(W, n, c, 0)), 2) for n, c in NEW.items()]}")
C.DEEP = 100
C.NEED = 10
for name, part in (("first half", 0), ("second half", 1)):
    r = []
    for n, c in NEW.items():
        for k, s in c.items():
            x, y = C.aligned(dict(W[n], start=0), dict(W[k], start=s))
            g = np.flatnonzero(np.isfinite(x[:, 0]) & np.isfinite(y[:, 0]))
            g = g[len(g) // 2:] if part else g[:len(g) // 2]
            r.append(C.score(x[g], y[g])[0])
    print(f"{name} of the minutes, pair by pair: {np.round(r, 2)}")
C.NEED = 30

# ---- 4. where each whale points on average
for n, c in NEW.items():
    for k in (n, *c):
        v = C.windows(W[k])
        v = v[np.isfinite(v[:, 0])]
        m = v.sum(0)
        print(f"{k}: mean heading {np.degrees(np.arctan2(m[1], m[0])):.0f} degrees, keeps to it {np.hypot(*m) / np.hypot(*v.T).sum():.2f}")


# ---- 5. the next two minutes, by the program of T-1614
def ahead(late, who=None, older=False):
    sets, rest = [], []
    for n, c in NEW.items():
        for k, s in c.items():
            if who:
                n = who[list(NEW).index(n)] if n in NEW else n
            x, y = C.aligned(dict(W[n], start=0), dict(W[k], start=s - 60 * late))
            sets += [C.cases(y, x, False)]
            rest += [C.older(x, y)]
    c = np.concatenate(sets)
    return (C.partial(c, np.concatenate(rest)) if older else C.partial(c)) if len(c) > 30 else np.nan, len(c)


for older in (False, True):
    v, n = ahead(0, older=older)
    m = np.array([ahead(k, older=older)[0] for k in range(-180, 181) if abs(k) >= 30])
    m = m[np.isfinite(m)]
    print(f"next two minutes of the new whale, own last five {'and older course ' if older else ''}known: companion adds {v:+.3f} ({n} cases), clock moved {m.mean():+.3f}, 95% below {np.quantile(m, .95):+.3f}, as high in {np.mean(m >= v):.1%}")
