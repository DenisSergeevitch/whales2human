"""Separately written recount for experiments/heard-coda-surfacing-plan.md.

Rebuilds every decision point with pandas and vectorized arrays, refits the
two logistic models with scipy L-BFGS instead of Newton steps, and recomputes
the equal-date gain, the per-date signs, a smaller rotation null and the
verdict. Shares no code with heard_coda_surfacing.py.

    python3 -I experiments/heard_coda_surfacing_check.py RETAG.csv S06_DIR [draws]
"""
import sys
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.optimize import minimize

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CUT = {"sw078a": 35600, "sw106a": 30655, "sw106b": 32175, "sw119a": 33470, "sw119b": 31620}
DAY = {"061b": "0302", "078a": "0319", "078b": "0319", "078c": "0319", "085a": "0326", "090a": "0331",
       "090b": "0331", "091a": "0401", "091b": "0401", "097a": "0407", "100a": "0410", "100b": "0410",
       "103a": "1604", "106a": "1416", "106b": "1416", "114a": "1424", "114b": "1424", "115b": "1624b",
       "119a": "1429", "119b": "1429", "133a": "1612", "133b": "1612", "134a": "1613"}


def depth_pitch(path, tag):
    m = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(m["fs"])
    p = np.array(m["p"], float)
    pt = np.degrees(np.array(m["pitch"], float))
    if tag in CUT:
        n = int(fs * (CUT[tag] - 30))
        p, pt = p[:n], pt[:n]
    p[0] = p[1]
    d = np.empty_like(p)
    d[2:] = median_filter(p, size=5, mode="nearest")[:-2]
    d[:4] = np.nan
    k = int(60 * fs)
    rise = d[k:] - d[:-k]
    i0 = int(np.nanargmax(rise))
    if np.nanmean(pt[i0:i0 + k]) > 0:
        pt = -pt
    return fs, d, pt


def points(tag, cd, fs, d, pt):
    t_all = np.sort(cd.TsTo.values)
    heard = np.sort(cd.TsTo[cd.Focal == 0].values)
    own = np.sort(cd.TsTo[cd.Focal == 1].values)
    gaps = np.diff(t_all) > 60
    starts = np.r_[t_all[0], t_all[1:][gaps]]
    ends = np.r_[t_all[:-1][gaps], t_all[-1]]
    n = len(d)
    surf = np.nan_to_num(d, nan=1e3) <= 1.0
    idx = np.arange(n)
    last = np.maximum.accumulate(np.where(surf, idx, -1))
    rows = []
    for s, e in zip(starts, ends):
        for t in np.arange(np.ceil((s + 10) / 5) * 5, e + 1e-9, 5):
            i, i5, j, i2 = (int(np.floor(fs * x)) for x in (t, t - 5, t + 30, t - 2))
            if i5 < 4 or j >= n or t + 30 > n / fs:
                continue
            seg = d[i5:i + 1]
            if np.isnan(seg).any() or seg.min() <= 1.0 or not 3 <= d[i] <= 40:
                continue
            fut, pw = d[i + 1:j + 1], pt[i2:i + 1]
            if np.isnan(fut).any() or np.isnan(pw).any():
                continue
            ls = last[i]
            rows.append(dict(
                day=DAY[tag[2:]], y=float(fut.min() <= 1.0), depth=d[i], vs=(d[i] - d[i5]) / 5,
                pitch=pw.mean(), ls=np.log1p(600.0 if ls < 0 else min(600.0, (i - ls) / fs)),
                own=float(((own > t - 10) & (own <= t)).any()),
                act=float(((t_all > t - 60) & (t_all <= t)).sum()),
                H=float(((heard > t - 10) & (heard <= t)).any()), t=t, tag=tag, s=s, e=e))
    return rows


def logit_fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd == 0, 1, sd)
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]

    def f(w):
        z = Z @ w
        ll = np.sum(np.logaddexp(0, z) - y * z) + 0.5e-3 * np.sum(w[1:] ** 2)
        g = Z.T @ (1 / (1 + np.exp(-z)) - y) + 1e-3 * np.r_[0, w[1:]]
        return ll, g
    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options={"maxiter": 2000, "gtol": 1e-10}).x
    return lambda Xn: 1 / (1 + np.exp(-(np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w)))


BASE = ["depth", "vs", "pitch", "ls", "own", "act"]


def gains(df, cue):
    out = {}
    for day in sorted(df.day.unique()):
        te, tr = df[df.day == day], df[df.day != day]
        if te[cue].sum() < 5 or te.y.sum() in (0, len(te)):
            continue
        b = logit_fit(tr[BASE].values, tr.y.values)
        c = logit_fit(tr[BASE + [cue]].values, tr.y.values)
        out[day] = (np.mean((b(te[BASE].values) - te.y.values) ** 2)
                    - np.mean((c(te[BASE + [cue]].values) - te.y.values) ** 2))
    return out


def main():
    retag, tagdir = sys.argv[1], Path(sys.argv[2])
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 99
    assert hashlib.sha256(Path(retag).read_bytes()).hexdigest() == SHA
    r = pd.read_csv(retag, encoding="utf-8-sig", usecols=["Tag", "TsTo", "Focal"])
    rows = []
    for tag, cd in r.groupby("Tag"):
        if tag[2:] not in DAY or not ((cd.Focal == 0).any() and (cd.Focal == 1).any()):
            continue
        f = list(tagdir.glob(f"sw1?_{tag[2:]}prh*.mat"))
        if len(f) != 1:
            continue
        rows += points(tag, cd, *depth_pitch(f[0], tag))
    df = pd.DataFrame(rows)
    print(f"points {len(df)} cue+ {int(df.H.sum())} surfacing {int(df.y.sum())}")
    print(df.groupby("day").agg(n=("y", "size"), cue=("H", "sum"), y=("y", "sum")).to_string())
    g = gains(df, "H")
    for k, v in g.items():
        print(f"{k}: gain {v:+.6f}")
    G = float(np.mean(list(g.values())))
    npos = sum(v > 0 for v in g.values())
    print(f"equal-date gain {G:+.6f}; positive on {npos}/{len(g)}")
    # added post hoc after review: date deletion and interleaving sensitivity
    for day in g:
        gd = gains(df[df.day != day], "H")
        print(f"without {day}: {np.mean(list(gd.values())):+.6f} ({sum(v > 0 for v in gd.values())}/{len(gd)})")
    df["Hi"] = 0.0
    for tag, q in df.groupby("tag"):
        cd = r[r.Tag == tag]
        h, o = cd.TsTo[cd.Focal == 0].values, cd.TsTo[cd.Focal == 1].values
        h = h[[not (np.abs(o - x) <= 2.0).any() for x in h]]
        df.loc[q.index, "Hi"] = [float(((h > t - 10) & (h <= t)).any()) for t in q.t.values]
    gi = gains(df, "Hi")
    print(f"interleaving: {np.mean(list(gi.values())):+.6f} ({sum(v > 0 for v in gi.values())}/{len(gi)})")
    rng = np.random.default_rng(7)
    null = []
    for _ in range(draws):
        df["R"] = 0.0
        for tag, q in df.groupby("tag"):
            cd = r[(r.Tag == tag)]
            h = cd.TsTo[cd.Focal == 0].values
            # all bouts of the tag, not only bouts with points
            tt = np.sort(cd.TsTo.values)
            gp = np.diff(tt) > 60
            bs, be = np.r_[tt[0], tt[1:][gp]], np.r_[tt[:-1][gp], tt[-1]]
            L = np.cumsum(np.r_[0, be - bs])
            if L[-1] <= 120:
                hr = np.sort(h)
            else:
                k = np.searchsorted(be, h)
                u = L[k] + h - bs[k]
                u2 = (u + rng.uniform(60, L[-1] - 60)) % L[-1]
                k2 = np.minimum(np.searchsorted(L, u2, "right") - 1, len(bs) - 1)
                hr = np.sort(bs[k2] + u2 - L[k2])
            tq = q.t.values
            lo = np.searchsorted(hr, tq - 10, "right")
            hi = np.searchsorted(hr, tq, "right")
            df.loc[q.index, "R"] = (hi > lo).astype(float)
        gr = gains(df[df.day.isin(g.keys())], "R")
        null.append(np.mean([gr[k] for k in g if k in gr]) if gr else np.nan)
    null = np.array(null)
    p = (1 + np.sum(null >= G)) / (1 + len(null))
    print(f"rotation draws {len(null)} p={p:.3f}")
    verdict = ("SUPPORTED (exploratory, placebo not rechecked)" if G >= 0.002 and npos >= np.ceil(2 * len(g) / 3) and p <= 0.05
               else "NOT SUPPORTED" if G <= 0 or p > 0.2 else "INCONCLUSIVE")
    print(verdict)


if __name__ == "__main__":
    main()
