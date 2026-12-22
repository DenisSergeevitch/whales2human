"""Independent recount for experiments/depth-credit-plan.md (written separately
from depth_credit.py; pandas, constant clock offset, raw pressure at the nearest
sample, no median filter, no release cut beyond the W02 flags).

    python3 -I experiments/depth_credit_check.py RETAG.csv S06_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

PAIRS = [("sw119a", "sw119b"), ("sw078a", "sw078c"), ("sw090a", "sw090b"), ("sw091a", "sw091b")]
RELEASE = {"sw078a": 35600, "sw119a": 33470, "sw119b": 31620}


def main():
    retag, s06 = sys.argv[1], Path(sys.argv[2])
    df = pd.read_csv(retag, encoding="utf-8-sig", low_memory=False)
    df["line"] = df.index + 2
    ici = [f"ICI{k}" for k in range(1, 10)]
    df = df[df.Tag.isin({t for p in PAIRS for t in p}) & (df.nClicks >= 4)].copy()
    for k in range(1, 10):  # blank gaps beyond the coda's own clicks
        df.loc[df.nClicks <= k, f"ICI{k}"] = 0.0

    def depth(tag):
        yy = "14" if "119" in tag else "15"
        d = loadmat(s06 / f"sw{yy}_{tag[2:]}prh10.mat", squeeze_me=True, variable_names=["p", "fs"])
        p = np.asarray(d["p"], float)
        if tag in RELEASE:
            p[int(d["fs"] * (RELEASE[tag] - 30)):] = np.nan
        return p, float(d["fs"])

    def z(rec, t):
        p, fs = rec
        i = np.rint(np.asarray(t) * fs).astype(int)
        ok = (i >= 0) & (i < len(p))
        out = np.full(i.shape, np.nan)
        out[ok] = p[i[ok]]
        return out

    tot_far, tot_far_cov60, tot_far_cov300 = 0, 0, 0
    for A, B in PAIRS:
        a, b = df[df.Tag == A], df[df.Tag == B]
        m = a.merge(b, on="nClicks", suffixes=("_a", "_b"))
        close = np.ones(len(m), bool)
        for c in ici:
            close &= (m[c + "_a"] - m[c + "_b"]).abs().to_numpy() <= 0.003
        m = m[close]
        dt = (m.TsTo_b - m.TsTo_a).to_numpy()
        hist = np.round(dt)
        mode = pd.Series(hist).mode().iloc[0]
        m = m[np.abs(dt - mode) <= 1.5]
        off = float(np.median(m.TsTo_b - m.TsTo_a))
        ra, rb = depth(A), depth(B)
        dzv = np.abs(z(ra, m.TsTo_a.to_numpy()) - z(rb, m.TsTo_b.to_numpy()))
        print(f"{A}/{B}: offset {off:+.3f} s from {len(m)} shared views; max |dz| at a shared view "
              f"{np.nanmax(dzv):.1f} m; views with |dz| >= 15 m: {int(np.nansum(dzv >= 15))}")
        for X, Y, o, rx, ry in ((A, B, off, ra, rb), (B, A, -off, rb, ra)):
            fx = df[(df.Tag == X) & (df.Focal == 1)]
            ty = fx.TsTo.to_numpy() + o
            dz = np.abs(z(rx, fx.TsTo.to_numpy()) - z(ry, ty))
            far = dz >= 150
            ytimes = df[df.Tag == Y].TsTo.to_numpy()
            cov60 = np.array([np.any(np.abs(ytimes - t) <= 60) for t in ty])
            cov300 = np.array([np.any(np.abs(ytimes - t) <= 300) for t in ty])
            n_far = int(far.sum())
            tot_far += n_far
            tot_far_cov60 += int((far & cov60).sum())
            tot_far_cov300 += int((far & cov300).sum())
            if n_far:
                print(f"  caller {X}: {n_far} focal codas at |dz| >= 150 m; other tag has a coda within 60 s for "
                      f"{int((far & cov60).sum())}, within 300 s for {int((far & cov300).sum())}; CSV lines "
                      f"{fx.line.to_numpy()[far].min()}-{fx.line.to_numpy()[far].max()}")
    print(f"TOTAL far focal codas {tot_far}; other tag annotated within 60 s: {tot_far_cov60}; within 300 s: {tot_far_cov300}")


if __name__ == "__main__":
    main()
