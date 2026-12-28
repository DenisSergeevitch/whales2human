"""Independent recount of the primary tempo-momentum result.

Written separately from score.py (no shared code): pandas tables, its own
date parsing, dispute screen, feature construction and normal-equation fit.
Usage: python3 -I experiments/tempo-momentum/recount.py D --out FILE
"""
import argparse
import hashlib
import os
import re

import numpy as np
import pandas as pd
import xlrd

DEVD = ["16-04-2014", "24-04-2014", "29-04-2014", "02-03-2015", "19-03-2015", "26-03-2015", "31-03-2015"]
LATD = ["01-04-2015", "07-04-2015", "10-04-2015", "12-04-2016", "24-04-2016", "12-05-2016", "13-05-2016"]


def norm_date(s):
    return s.replace("מרץ", "03").replace("מאי", "05")


def s19a(path):
    t = pd.read_csv(path, low_memory=False)
    t = t[(t.Focal == 1) & (t.Tag != "sw133b")].copy()
    t["day"] = t.Date.astype(str).map(norm_date)
    ici = t[[f"ICI{i}" for i in range(1, 41)]].to_numpy(float)
    k = t.nClicks.to_numpy(int)
    mask = np.arange(40)[None, :] < (k[:, None] - 1)
    dur = np.where(mask, ici, 0.0).sum(1)
    dur[k > 41] = 0.0
    t["dur"] = dur
    t["gaps"] = [tuple(np.round(r[: max(n - 1, 0)], 6)) if n <= 41 else () for r, n in zip(ici, k)]
    return pd.DataFrame(dict(tag=t.Tag, rec=t.REC, day=t.day, t0=t.TsTo, k=k, dur=t.dur, gaps=t.gaps))


def s04(folder, pins):
    out = []
    for name in sorted(os.listdir(folder)):
        key = "S04/" + name
        if key not in pins or name in ("sw140b_Coda_27.xls", "sw143a_Coda_8.xls"):
            continue
        p = os.path.join(folder, name)
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == pins[key]
        sh = xlrd.open_workbook(p).sheet_by_index(0)
        tag = re.match(r"(sw\d+[ab])_", name).group(1)
        for i in range(1, sh.nrows):
            row = sh.row_values(i)
            if row[1] != 1:
                continue
            toa = np.array([c for c in row[4:] if c != ""], float)
            out.append(dict(tag=tag, rec=name, day=tag[2:5], t0=toa[0], k=len(toa),
                            dur=toa[-1] - toa[0], gaps=tuple(np.round(np.diff(toa), 6))))
    return pd.DataFrame(out)


def disputed(df):
    flag = np.zeros(len(df), bool)
    arr = df.reset_index(drop=True)
    for _, g in arr.groupby("day"):
        idx = g.index.to_numpy()
        for i in idx:
            for j in idx:
                if arr.tag[i] != arr.tag[j] and arr.k[i] == arr.k[j] and arr.k[i] >= 2:
                    if np.max(np.abs(np.array(arr.gaps[i]) - np.array(arr.gaps[j]))) < 0.002:
                        flag[i] = True
                        break
    arr["disp"] = flag
    return arr


def feats(df, fallback_k, fallback_all):
    df = df[(df.k >= 3) & (df.dur > 0)].copy()
    df["y"] = np.log(df.dur)
    df = df.sort_values(["tag", "rec", "t0"]).reset_index(drop=True)
    rows = []
    for (tag, rec), g in df.groupby(["tag", "rec"], sort=False):
        g = g.reset_index(drop=True)
        rest = df[(df.tag == tag) & (df.rec != rec)]
        for i in range(2, len(g)):
            a, b, c = g.iloc[i - 2], g.iloc[i - 1], g.iloc[i]
            if not (a.k == b.k == c.k) or c.t0 - b.t0 > 60 or b.t0 - a.t0 > 60:
                continue
            if a.disp or b.disp or c.disp:
                continue
            o = rest[rest.k == c.k].y
            mw = o.mean() if len(o) else fallback_k.get(c.k, fallback_all)
            e = g.iloc[: i - 2]
            e = e[e.k == c.k].y
            me, ino = (e.mean(), 0.0) if len(e) else (mw, 1.0)
            gg = np.log(max(c.t0 - b.t0, 0.1))
            rows.append([c.y, b.y, mw, me, ino, gg, gg * (b.y - mw), np.log(1 + i), b.y - a.y, tag, rec])
    return pd.DataFrame(rows, columns=["y", "L", "Mw", "Me", "In", "g", "gd", "r", "D", "tag", "rec"])


def ols(F, cols):
    X = np.column_stack([np.ones(len(F))] + [F[c].to_numpy() for c in cols])
    y = F.y.to_numpy()
    b = np.linalg.solve(X.T @ X, X.T @ y)
    s2 = ((y - X @ b) ** 2).sum() / (len(y) - X.shape[1])
    return b, s2


def logp(F, cols, b, s2):
    X = np.column_stack([np.ones(len(F))] + [F[c].to_numpy() for c in cols])
    return -0.5 * np.log(2 * np.pi * s2) - (F.y.to_numpy() - X @ b) ** 2 / (2 * s2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    pins = dict(reversed(l.split()) for l in open(os.path.join(repo, "experiments", "inputs.sha256")) if len(l.split()) == 2)
    p = os.path.join(a.data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    assert hashlib.sha256(open(p, "rb").read()).hexdigest() == pins["S19A/dswp-2014-2016-retagged-maor-2025.csv"]
    A = disputed(s19a(p))
    B = disputed(s04(os.path.join(a.data, "S04"), pins))
    dev = A[A.day.isin(DEVD)]
    lat = A[A.day.isin(LATD)]
    # fallback means of log duration by click count, from dev targets only
    kd = {}
    tmp = []
    for (tag, rec), g in dev[(dev.k >= 3) & (dev.dur > 0)].sort_values(["tag", "rec", "t0"]).groupby(["tag", "rec"], sort=False):
        g = g.reset_index(drop=True)
        for i in range(2, len(g)):
            x, y_, z = g.iloc[i - 2], g.iloc[i - 1], g.iloc[i]
            if x.k == y_.k == z.k and z.t0 - y_.t0 <= 60 and y_.t0 - x.t0 <= 60 and not (x.disp or y_.disp or z.disp):
                tmp.append((z.k, np.log(z.dur)))
    for k, v in tmp:
        kd.setdefault(k, []).append(v)
    kd = {k: float(np.mean(v)) for k, v in kd.items()}
    allm = float(np.mean([v for _, v in tmp]))
    Fd, Fl, F4 = feats(dev, kd, allm), feats(lat, kd, allm), feats(B, kd, allm)
    R = ["L", "Mw", "Me", "In", "g", "gd", "r"]
    M = R + ["D"]
    bR, sR = ols(Fd, R)
    bM, sM = ols(Fd, M)
    lines = [f"recount: targets dev {len(Fd)}, later {len(Fl)}, S04 {len(F4)}; disputed wearer codas S19A {int(A.disp.sum())}, S04 {int(B.disp.sum())}",
             f"recount: e = {bM[-1]:+.4f}"]
    for nm, F in [("S04", F4), ("later S19A", Fl)]:
        g = logp(F, M, bM, sM) - logp(F, R, bR, sR)
        r0s = np.sqrt(((Fd.y - Fd.L) ** 2).mean())
        l0 = (-0.5 * np.log(2 * np.pi * r0s ** 2) - (F.y - F.L) ** 2 / (2 * r0s ** 2)).mean()
        bytag = {t: round(float(g[(F.tag == t).to_numpy()].mean()), 5) for t in sorted(F.tag.unique())}
        lines.append(f"recount {nm}: gain Mo-R {g.mean():+.5f} nats; LL Mo {logp(F, M, bM, sM).mean():+.5f} vs R0 {l0:+.5f}; by tag {bytag}")
    g4 = logp(F4, M, bM, sM) - logp(F4, R, bR, sR)
    pos = sum(g4[(F4.tag == t).to_numpy()].mean() > 0 for t in F4.tag.unique())
    lines.append(f"recount verdict: e>0 {bM[-1] > 0}; S04 gain>0 {g4.mean() > 0}; tags positive {pos}/3; "
                 f"momentum passes = {bool(bM[-1] > 0 and g4.mean() > 0 and pos >= 2)} (bootstrap and permutation not recounted)")
    open(a.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
