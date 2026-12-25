"""Independent recount of the counts that decide the verdict (written separately from score.py).

python3 -I experiments/caller-ascent-stay/check.py D
Recomputes: eligible stays and cue counts per set, the support rule, the development
coefficient of the cue (P1), and the later MSE gain G, from the source files.
"""
import math, os, sys
import numpy as np
import pandas as pd
from scipy.ndimage import median_filter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import s06

DEV = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()
LATER = "091a 091b 097a 100a 100b 103a 115b 133a 133b 134a".split()


def runs(mask):
    e = np.diff(np.r_[0, mask.astype(int), 0])
    return np.flatnonzero(e == 1), np.flatnonzero(e == -1)  # start, stop (exclusive)


def stays(D, short, S):
    import glob
    f = sorted(glob.glob(os.path.join(D, "S06", f"sw??_{short}prh*.mat")))[0]
    m = s06.loadmat(f, repair=("faults", "end"), variable_names=["p", "pitch", "fs"], squeeze_me=True)
    fs = float(m["fs"]); z = median_filter(np.asarray(m["p"], float), 5, mode="nearest")
    pitch = np.asarray(m["pitch"], float)
    rows = S[S.Tag == "sw" + short]
    lo, hi = rows.TsTo.min(), rows.TsTo.max()
    own = rows[(rows.Whale == 1) & (rows.nClicks >= 3)]
    st, sp = runs(z > 10)
    hour0 = None
    tot = rows.TagOnTime.dropna()
    if len(tot):
        h, mi, se = map(float, str(tot.iloc[0]).split(":")); hour0 = h + mi / 60 + se / 3600
    out = []
    for a, b in zip(st, sp):
        if b >= len(z):
            continue  # never back at 10 m
        seg = z[a:b]
        if seg.max() < 100 or (b - a) < 300 * fs:
            continue
        u = a + np.flatnonzero(seg >= 100).max()
        t0, tU, tA = a / fs, u / fs, b / fs
        if tU < lo or tA > hi:
            continue
        nxt = np.flatnonzero(z[b:] > 30)
        if not len(nxt):
            continue
        tN = (b + nxt[0]) / fs
        cue = int(((own.TsTo >= tU) & (own.TsTo + own.Duration <= tA)).any())
        j60 = b - int(round(60 * fs))
        vz = (z[b] - z[j60]) / 60
        sec = np.array([int(round(j60 + k * fs)) for k in range(61)])
        dz = np.abs(np.diff(z[sec])); pt = np.maximum(np.abs(pitch[sec[1:]]), np.radians(15))
        hz = min(float(np.mean(dz / np.tan(pt))), 4.0)
        if hour0 is None:
            s_, c_ = np.nan, np.nan
        else:
            hh = (hour0 + tA / 3600) % 24; s_, c_ = np.sin(2 * np.pi * hh / 24), np.cos(2 * np.pi * hh / 24)
        out.append([short, np.log(seg.max()), np.log(tA - t0), vz, hz, tA / 3600, s_, c_, cue, np.log(tN - tA)])
    return out


def main():
    D = sys.argv[1]
    S = pd.read_csv(os.path.join(D, "S01", "retag.csv"), low_memory=False)
    S["Whale"] = pd.to_numeric(S.Whale, errors="coerce")
    cols = ["tag", "lnmax", "lndur", "vz", "hz", "el", "ts", "tc", "C", "Y"]
    dev = pd.DataFrame([r for t in DEV for r in stays(D, t, S)], columns=cols)
    lat = pd.DataFrame([r for t in LATER for r in stays(D, t, S)], columns=cols)
    F = ["lnmax", "lndur", "vz", "hz", "el", "ts", "tc"]
    mu, sd = dev[F].mean(), dev[F].std(ddof=0)

    def X(df, cue):
        Z = ((df[F] - mu) / sd).fillna(0.0).to_numpy()
        Z = np.c_[np.ones(len(df)), Z]
        return np.c_[Z, df.C.to_numpy()] if cue else Z

    def ols(A, y):
        return np.linalg.solve(A.T @ A, A.T @ y)

    bR, bC = ols(X(dev, 0), dev.Y.to_numpy()), ols(X(dev, 1), dev.Y.to_numpy())
    eR = ((lat.Y - X(lat, 0) @ bR) ** 2).mean(); eC = ((lat.Y - X(lat, 1) @ bC) ** 2).mean()
    print(f"dev stays {len(dev)} cue {int(dev.C.sum())}; later stays {len(lat)} cue {int(lat.C.sum())} "
          f"no-cue {int((lat.C == 0).sum())} tags with stays {lat.tag.nunique()}")
    print("later stays per tag:", lat.groupby("tag").size().to_dict())
    print(f"dev cue coefficient {bC[-1]:+.4f}; later MSE_R {eR:.5f} MSE_RC {eC:.5f} G {1 - eC / eR:+.4f}")
    support = len(lat) >= 20 and lat.C.sum() >= 5 and (lat.C == 0).sum() >= 5
    print("RECOUNT VERDICT:", "INCONCLUSIVE (support rule)" if not support else "support met, see score.py")
    # post hoc after review: P2-P4 and the date bootstrap, recomputed here
    D2 = {"091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10", "103": "2016-04-12",
          "115": "2016-04-24", "133": "2016-05-12", "134": "2016-05-13"}
    lat["date"] = lat.tag.str[:3].map(D2)
    lat["d"] = (lat.Y - X(lat, 0) @ bR) ** 2 - (lat.Y - X(lat, 1) @ bC) ** 2
    g = lat.groupby("date")
    dates = list(g.groups)
    both = [k for k in dates if g.get_group(k).C.nunique() == 2]
    pos = [k for k in both if g.get_group(k).d.mean() > 0]
    rng = np.random.default_rng(20261225); bs = []
    for _ in range(2000):
        pick = [dates[i] for i in rng.integers(0, len(dates), len(dates))]
        bs.append(pd.concat([g.get_group(k) for k in pick]).d.mean())
    lo = np.percentile(bs, 2.5)
    print(f"post hoc recount: P1 {bC[-1] > 0} P2 {1 - eC / eR >= 0.03} P3 {lo > 0} "
          f"(boot 2.5% {lo:+.5f}) P4 {len(both) > 0 and 2 * len(pos) >= len(both)} ({len(pos)}/{len(both)} dates)")


if __name__ == "__main__":
    main()
