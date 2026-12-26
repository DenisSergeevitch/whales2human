"""Second program for both forecasts, sharing no code with company.py. Chance: the cue of another six-hour block of the same encounter. recount.py gps.csv"""
import sys

import numpy as np
import pandas as pd

ID = "individual-local-identifier"
d = pd.read_csv(sys.argv[1], dtype={ID: str})
d = d[(d["manually-marked-outlier"].astype(str).str.lower() != "true") & d["location-lat"].notna() & (d["gps:satellite-count"] >= 5)]
d["h"] = (pd.to_datetime(d["timestamp"]) - pd.Timestamp("2007-01-01")).dt.total_seconds() / 3600
d["x"] = (d["location-long"] + 111.5) * 111.195 * np.cos(np.radians(27.5))
d["y"] = (d["location-lat"] - 27.5) * 111.195
W = {}
for k, g in d.sort_values("h").groupby(ID):
    g = g[["h", "x", "y"]].drop_duplicates("h").to_numpy()
    while len(g) > 2:
        s = np.linalg.norm(np.diff(g[:, 1:], axis=0), axis=1) / np.maximum(np.diff(g[:, 0]), .1)
        b = [i for i in range(len(g)) if (i > 0 and s[i - 1] > 15) and (i < len(s) and s[i] > 15)]
        if not b:
            break
        g = np.delete(g, b[0], axis=0)
    W[k] = g
start = [pd.Timestamp(x) for x in ("2007-03-27", "2007-04-02", "2007-04-07 20:00", "2008-04-20", "2008-04-29 16:00", "2008-06-28")]
start = np.array([(s - pd.Timestamp("2007-01-01")).total_seconds() / 3600 for s in start])


def back(g, i, n):
    c = [j for j in range(i) if .65 * n <= g[i, 0] - g[j, 0] <= 1.7 * n]
    if not c:
        return None, -1
    j = min(c, key=lambda j: abs(g[i, 0] - g[j, 0] - n))
    return (g[i, 1:] - g[j, 1:]) / (g[i, 0] - g[j, 0]), j


out = {"course": [], "way": []}
for b, g in W.items():
    for i in range(2, len(g)):
        f = [k for k in range(i + 1, len(g)) if .65 <= g[k, 0] - g[i, 0] <= 1.7]
        v1, j1 = back(g, i, 1)
        if not f or v1 is None:
            continue
        k = min(f, key=lambda k: abs(g[k, 0] - g[i, 0] - 1))
        v3, j3 = back(g, i, 3)
        v6, v12 = back(g, i, 6)[0], back(g, i, 12)[0]
        best = {}
        for a, u in W.items():
            n = int((u[:, 0] <= g[i, 0]).sum()) - 1
            if a == b or n < 1 or g[i, 0] - u[n, 0] > .75:
                continue
            va = back(u, n, 1)[0]
            r = np.linalg.norm(u[n, 1:] - g[i, 1:])
            if va is None or r >= 5:
                continue
            free = [m for m in range(max(0, i - 6), i) if m not in (j1, j3) and abs(g[m, 0] - u[n, 0]) < .75]
            if "course" not in best or r < best["course"][0]:
                best["course"] = (r, va, va)
            if free and ("way" not in best or r < best["way"][0]):
                m = min(free, key=lambda m: abs(g[m, 0] - u[n, 0]))
                w = u[n, 1:] + va * (g[i, 0] - u[n, 0]) - g[m, 1:]
                best["way"] = (r, w / max(1, np.linalg.norm(w) / 5), va)
        y, z = (g[k, 1:] - g[i, 1:]) / (g[k, 0] - g[i, 0]), np.zeros(2)
        e = int((start <= g[i, 0]).sum())
        for q, (r, c, va) in best.items():
            base = [v1, v1 if v3 is None else v3] + ([z if v6 is None else v6, z if v12 is None else v12, va] if q == "way" else [])
            out[q].append((e, int(np.floor(g[i, 0] / 6)), y, base, c))


def score(e, y, base, c):
    F = np.concatenate([base, c[:, :, None]], 2)
    s = [0, 0]
    for o in np.unique(e):
        t = np.repeat(e != o, 2)
        for q, M in enumerate((F[:, :, :-1], F)):
            M = M.reshape(-1, M.shape[2])
            w = np.linalg.lstsq(M[t], y.reshape(-1)[t], rcond=None)[0]
            s[q] += ((y.reshape(-1)[~t] - M[~t] @ w) ** 2).sum()
    return 1 - s[1] / s[0], np.linalg.lstsq(F.reshape(-1, F.shape[2]), y.reshape(-1), rcond=None)[0][-1]


rng = np.random.default_rng(77)
for q, R in out.items():
    e, b = np.array([r[0] for r in R]), np.array([r[1] for r in R])
    y, base, c = np.array([r[2] for r in R]), np.array([np.array(r[3]).T for r in R]), np.array([r[4] for r in R])
    real, w = score(e, y, base, c)
    null = []
    for _ in range(400):
        z = np.empty_like(c)
        for o in np.unique(e):
            bs = np.unique(b[e == o])
            for h in bs:
                k, src = np.flatnonzero((e == o) & (b == h)), np.flatnonzero((e == o) & (b == rng.choice(bs)))
                z[k] = c[src[(np.arange(len(k)) + rng.integers(len(src))) % len(src)]]
        null.append(score(e, y, base, z)[0])
    null = np.array(null)
    print(f"{q}: {len(R)} moments, gain {real:+.2%}, weight {w:+.3f}; with the cue of another block {null.mean():+.2%}, p {(1 + (null >= real).sum()) / 401:.3f}")
