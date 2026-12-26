"""Separate recount of the small-caller rise test (pandas + numpy lstsq).

Written after the scorer, from the plan text, without importing the scorer or
heard_coda_surfacing. Reads the S19A table and the S06 prh files itself.
Recomputes anchors, the primary gain, date signs, the pre-trend placebo, a
199-draw rotation and the verdict.

    python3 -I experiments/small_caller_rise_recount.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import glob
import hashlib
import os

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter

TAG_DATE = dict(sw061b="2015-03-02", sw078a="2015-03-19", sw078b="2015-03-19", sw078c="2015-03-19",
                sw085a="2015-03-26", sw090a="2015-03-31", sw090b="2015-03-31", sw091a="2015-04-01",
                sw091b="2015-04-01", sw097a="2015-04-07", sw100a="2015-04-10", sw100b="2015-04-10",
                sw103a="2016-04-12", sw106a="2014-04-16", sw106b="2014-04-16", sw114a="2014-04-24",
                sw114b="2014-04-24", sw115b="2016-04-24", sw119a="2014-04-29", sw119b="2014-04-29",
                sw133a="2016-05-12", sw133b="2016-05-12", sw134a="2016-05-13")
CUT = dict(sw078a=35600, sw106a=30655, sw106b=32175, sw119a=33470, sw119b=31620)
COLS = ["depth", "v5", "v30", "pitch", "own", "act", "nh"]


def prh(folder, tag):
    year = {"106": "14", "114": "14", "119": "14", "103": "16", "115": "16", "133": "16", "134": "16"}.get(tag[2:5], "15")
    f = glob.glob(os.path.join(folder, f"sw{year}_{tag[2:]}prh*.mat"))
    if len(f) != 1:
        return None
    m = loadmat(f[0], squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(m["fs"])
    p = np.array(m["p"], dtype=float)
    pi = np.degrees(np.array(m["pitch"], dtype=float))
    if tag in CUT:
        k = int(fs * (CUT[tag] - 30))
        p, pi = p[:k], pi[:k]
    p[0] = p[1]
    z = np.roll(median_filter(p, size=5, mode="nearest"), 2)
    z[:4] = np.nan
    w = int(60 * fs)
    dz = np.nan_to_num(z[w:] - z[:-w], nan=-1e9)
    k = int(dz.argmax())
    if np.nanmean(pi[k:k + w]) >= 0:
        pi = -pi
    return fs, z, pi


def state(t, fs, z, pi, own, allon, hend):
    k, k5, k30, k2 = (int(np.floor(fs * x)) for x in (t, t - 5, t - 30, t - 2))
    if k30 < 4 or k >= len(z) or np.isnan(z[k30:k + 1]).any() or np.isnan(pi[k2:k + 1]).any():
        return None
    within = lambda a, lo, hi: int(((a > lo) & (a <= hi)).sum())
    return [z[k], (z[k] - z[k5]) / 5, (z[k] - z[k30]) / 30, pi[k2:k + 1].mean(),
            int(within(own, t - 10, t) > 0), within(allon, t - 60, t), within(hend, t - 10, t)]


def table(df, folder, thr=0.6):
    rows = []
    for tag, g in df.groupby("Tag"):
        f1, f0 = g[g.Focal == 1], g[g.Focal == 0]
        if len(f1) < 10 or len(f0) == 0:
            continue
        r = prh(folder, tag)
        if r is None:
            continue
        fs, z, pi = r
        sig = f1.ipi.median()
        own = f1.TsTo.to_numpy()
        allon = g.TsTo.to_numpy()
        f0 = f0.sort_values("end")
        hend = f0.end.to_numpy()
        small = f0[(f0.ipi >= 0.8) & (f0.ipi <= 4.5) & (f0.ipi <= sig - thr)].end.to_numpy()
        prev = -np.inf
        for t in hend:
            if t - prev < 30:
                continue
            prev = t
            k, kh = int(np.floor(fs * t)), int(np.floor(fs * (t + 30)))
            if kh >= len(z) or np.isnan(z[k:kh + 1]).any() or z[k] < 2 or z[k] > 300:
                continue
            s_now = state(t, fs, z, pi, own, allon, hend)
            s_pre = state(t - 30, fs, z, pi, own, allon, hend)
            if s_now is None:
                continue
            S = int(((small > t - 10) & (small <= t)).sum() > 0)
            rows.append(dict(tag=tag, date=TAG_DATE[tag], t=t, S=S, y=z[kh] - z[k], **dict(zip(COLS, s_now)),
                             ypre=(z[k] - z[int(np.floor(fs * (t - 30)))]) if s_pre else np.nan,
                             **({f"pre_{c}": v for c, v in zip(COLS, s_pre)} if s_pre else {})))
    return pd.DataFrame(rows)


def fitpred(Xtr, ytr, Xte):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd == 0] = 1
    A = np.c_[np.ones(len(Xtr)), (Xtr - mu) / sd]
    b = np.linalg.lstsq(A, ytr, rcond=None)[0]
    return np.c_[np.ones(len(Xte)), (Xte - mu) / sd] @ b


def gains(T, s, cols, ycol, only=None):
    out = {}
    for d in sorted(T.date.unique()):
        te = (T.date == d).to_numpy()
        n1 = int(s[te].sum())
        if n1 < 3 or te.sum() - n1 < 3 or (only is not None and d not in only):
            continue
        X = T[cols].to_numpy(float)
        y = T[ycol].to_numpy(float)
        Xc = np.c_[X, s]
        eb = fitpred(X[~te], y[~te], X[te]) - y[te]
        ec = fitpred(Xc[~te], y[~te], Xc[te]) - y[te]
        out[d] = (np.mean(eb ** 2) - np.mean(ec ** 2), np.mean(eb ** 2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    print("retag sha256", hashlib.sha256(open(a.retag, "rb").read()).hexdigest()[:12])
    df = pd.read_csv(a.retag, encoding="utf-8-sig", low_memory=False)
    df = df[df.Tag.isin(TAG_DATE.keys())].copy()
    ipi = df[[f"IPI{k}" for k in range(1, 41)]].apply(pd.to_numeric, errors="coerce")
    df["ipi"] = ipi.where(ipi > 0).median(axis=1)
    df["Focal"] = pd.to_numeric(df.Focal, errors="coerce")
    df["end"] = df.TsTo + df.Duration
    T = table(df, a.tags)
    s = T.S.to_numpy(float)
    print(f"anchors {len(T)} S1 {int(s.sum())} dates {T.date.nunique()}")
    print(T.groupby("tag").agg(n=("S", "size"), s1=("S", "sum")).to_string())
    g = gains(T, s, COLS, "y")
    G = np.mean([v[0] for v in g.values()])
    MB = np.mean([v[1] for v in g.values()])
    for d, v in g.items():
        print(f"{d}: gain {v[0]:+.4f}")
    npos = sum(v[0] > 0 for v in g.values())
    X = np.c_[np.ones(len(T)), T[COLS].to_numpy(float), s]
    beta = np.linalg.lstsq(X, T.y.to_numpy(float), rcond=None)[0][-1]
    print(f"G {G:+.4f} ({100 * G / MB:+.2f}% of {MB:.3f}) positive {npos}/{len(g)} beta {beta:+.3f}")
    P = T.dropna(subset=["ypre"])
    gp = gains(P, P.S.to_numpy(float), [f"pre_{c}" for c in COLS], "ypre", only=set(g))
    Gp = np.mean([v[0] for v in gp.values()])
    print(f"pre-trend G_pre {Gp:+.4f} on {len(gp)} dates, {len(P)} anchors")
    rng = np.random.default_rng(7)
    null = []
    T = T.sort_values(["tag", "t"]).reset_index(drop=True)
    for _ in range(199):
        sr = T.S.to_numpy(float).copy()
        for tag, idx in T.groupby("tag").indices.items():
            if len(idx) > 1:
                sr[idx] = np.roll(sr[idx], rng.integers(1, len(idx)))
        gr = gains(T, sr, COLS, "y", only=set(g))
        null.append(np.mean([v[0] for v in gr.values()]))
    p = (1 + sum(x >= G for x in null)) / 200
    print(f"rotation p {p:.3f} (199 draws), null mean {np.mean(null):+.4f}")
    nd = len(g)
    if nd < 3:
        v = "INCONCLUSIVE"
    elif G > 0 and G >= 0.01 * MB and npos >= np.ceil(2 * nd / 3) and beta < 0 and p <= 0.05 and Gp < G / 2:
        v = "SUPPORTED (exploratory)"
    elif G <= 0 or p > 0.20:
        v = "NOT SUPPORTED"
    else:
        v = "INCONCLUSIVE"
    print("verdict", v)


if __name__ == "__main__":
    main()
