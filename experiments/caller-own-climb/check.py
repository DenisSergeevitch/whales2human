"""Independent recount for caller-own-climb (written after the held result).

Separate code from score.py: pandas for the coda table, vectorised grid building, scipy lstsq on an
augmented system for the ridge fit, a different random generator (PCG64 via SeedSequence 7) and an
inverse-CDF rotation. Re-reads every input score.py reads for the decisive rows (S19A table, all
development and held prh files through tools/s06.py), recomputes the development selection, the
held gains, rotation p, placebo, level-free contrast and the verdict.

    python3 -I experiments/caller-own-climb/check.py --retag RETAG.csv --tags S06_DIR [--draws 999]
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {  # tag -> (date, split)
    **{t: (d, "dev") for t, d in [("sw106a", "2014-04-16"), ("sw106b", "2014-04-16"), ("sw114a", "2014-04-24"),
                                  ("sw114b", "2014-04-24"), ("sw119a", "2014-04-29"), ("sw119b", "2014-04-29"),
                                  ("sw061b", "2015-03-02"), ("sw078a", "2015-03-19"), ("sw078b", "2015-03-19"),
                                  ("sw078c", "2015-03-19"), ("sw085a", "2015-03-26"), ("sw090a", "2015-03-31"),
                                  ("sw090b", "2015-03-31")]},
    **{t: (d, "held") for t, d in [("sw091a", "2015-04-01"), ("sw091b", "2015-04-01"), ("sw097a", "2015-04-07"),
                                   ("sw100a", "2015-04-10"), ("sw100b", "2015-04-10"), ("sw103a", "2016-04-12"),
                                   ("sw115b", "2016-04-24"), ("sw133a", "2016-05-12"), ("sw133b", "2016-05-12"),
                                   ("sw134a", "2016-05-13")]},
}
X_COLS = ["depth", "v0", "v1", "pitch", "dpitch", "absroll", "maxd", "tsurf", "ownhist", "heard", "elapsed"]


def prh_path(folder, tag):
    yy = {"106": "14", "114": "14", "119": "14", "103": "16", "115": "16", "133": "16", "134": "16"}.get(tag[2:5], "15")
    hits = list(Path(folder).glob(f"sw{yy}_{tag[2:]}prh*.mat"))
    return hits[0], f"sw{yy}_{tag[2:]}"


def n_in(sorted_times, lo, hi):
    """vectorised count of times in (lo, hi]"""
    return np.searchsorted(sorted_times, hi, side="right") - np.searchsorted(sorted_times, lo, side="right")


def pinned():
    """post hoc after review: the prh SHA-256 values pinned in score.py, read as text (no code shared)"""
    import re
    txt = (Path(__file__).with_name("score.py")).read_text(encoding="utf-8")
    return dict(re.findall(r'"(sw\d\d_\d{3}[a-z]prh\d+\.mat)": "([0-9a-f]{64})"', txt))


PINNED = pinned()


def tag_frame(tag, codas, folder):
    from scipy.ndimage import median_filter
    path, full = prh_path(folder, tag)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PINNED[path.name], f"{path.name} checksum"
    m = s06.loadmat(str(path), squeeze_me=True, variable_names=["p", "pitch", "roll", "fs"])
    fs = float(m["fs"])
    z = median_filter(np.asarray(m["p"], float), size=5, mode="nearest")
    pit = np.degrees(np.asarray(m["pitch"], float))
    rol = np.asarray(m["roll"], float)
    k = int(60 * fs)
    drop = z[k:] - z[:-k]
    drop[~np.isfinite(drop)] = -np.inf
    i0 = int(np.argmax(drop))
    if np.nanmean(pit[i0:i0 + k]) >= 0:
        pit = -pit
    t_all = np.sort(codas["TsTo"].to_numpy())
    own = np.sort(codas.loc[codas.own, "TsTo"].to_numpy())
    heard = np.sort(codas.loc[~codas.own, "TsTo"].to_numpy())
    # bouts: split where the gap exceeds 60 s
    brk = np.where(np.diff(t_all) > 60)[0]
    b_start = np.r_[t_all[0], t_all[brk + 1]]
    b_end = np.r_[t_all[brk], t_all[-1]]
    grid = set()
    for a, b in zip(b_start, b_end):
        g0 = np.floor(a / 5) * 5 + 5
        grid.update(np.arange(g0, b + 60 + 1e-9, 5.0).tolist())
    t = np.array(sorted(grid))
    t = t[n_in(t_all, t - 60, t) > 0]
    n = len(z)
    lo = np.floor(fs * (t - 61)).astype(int) + 1
    hi = np.floor(fs * (t + 33)).astype(int) + 1
    ok = (lo >= 0) & (hi <= n)
    t, lo, hi = t[ok], lo[ok], hi[ok]
    fin = np.array([np.isfinite(z[a:b]).all() and np.isfinite(pit[a:b]).all() and np.isfinite(rol[a:b]).all()
                    for a, b in zip(lo, hi)], bool)
    t = t[fin]
    at = lambda u: z[np.floor(fs * u).astype(int)]  # noqa: E731
    t = t[at(t) >= 20]
    for fa, fb in s06.FAULTS.get(full, []):
        t = t[~((fa < t + 33) & (fb > t - 61))]

    def mean_over(arr, a, b):
        return np.array([arr[int(np.floor(fs * x)) + 1:int(np.floor(fs * y)) + 1].mean() for x, y in zip(a, b)])
    sinr, cosr = np.sin(rol), np.cos(rol)
    ii = np.floor(fs * t).astype(int)
    shallow = np.where(z <= 10)[0]
    pos = np.searchsorted(shallow, ii, side="right") - 1
    j = np.where(pos >= 0, shallow[np.clip(pos, 0, None)] if len(shallow) else 0, 0)
    if not len(shallow):
        j = np.zeros_like(ii)
    bidx = np.searchsorted(b_start, t, side="right") - 1
    pnow = mean_over(pit, t - 2, t)
    f = pd.DataFrame({
        "tag": tag, "t": t, "depth": at(t), "v0": (at(t - 10) - at(t)) / 10, "v1": (at(t - 30) - at(t - 10)) / 20,
        "vp": (at(t + 2) - at(t + 32)) / 30, "pitch": pnow, "dpitch": pnow - mean_over(pit, t - 12, t - 10),
        "absroll": np.abs(np.degrees(np.arctan2(mean_over(sinr, t - 2, t), mean_over(cosr, t - 2, t)))),
        "maxd": [z[a:b + 1].max() for a, b in zip(j, ii)], "tsurf": np.log1p((ii - j) / fs),
        "ownhist": n_in(own, t - 60, t - 5), "heard": n_in(heard, t - 60, t), "elapsed": np.log1p(t - b_start[bidx]),
        "cue": (n_in(own, t - 5, t) > 0).astype(int), "plac": (n_in(own, t + 10, t + 15) > 0).astype(int),
        "cue2": (n_in(np.sort(codas.loc[codas.own & codas.fast, "TsTo"].to_numpy()), t - 5, t) > 0).astype(int),
    })
    f["y"] = f.vp - f.v0
    cover = np.c_[b_start, b_end + 60]
    return f, own, heard, cover


def ridge(X, y, lam=1e-3):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd == 0, 1, sd)
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    P = np.sqrt(lam) * np.eye(Z.shape[1])[1:]
    w = np.linalg.lstsq(np.r_[Z, P], np.r_[y, np.zeros(len(P))], rcond=None)[0]
    return lambda Xn: np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w, w[-1] / sd[-1]


def per_date(df, base, full, col):
    rows = {}
    for d, g in df.groupby("date"):
        y = g.y.to_numpy()
        rb = y - base(g[X_COLS].to_numpy())
        rc = y - full(np.c_[g[X_COLS].to_numpy(), g[col].to_numpy()])
        c = g[col].to_numpy() == 1
        rows[d] = (int(c.sum()), np.mean(rb ** 2) - np.mean(rc ** 2), rb[c].mean() - rb[~c].mean() if 0 < c.sum() < len(c) else np.nan)
    return rows


def fit_pair(df, col):
    b, _ = ridge(df[X_COLS].to_numpy(), df.y.to_numpy())
    f, coef = ridge(np.c_[df[X_COLS].to_numpy(), df[col].to_numpy()], df.y.to_numpy())
    return b, f, coef


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=999)
    a = ap.parse_args()
    assert hashlib.sha256(Path(a.retag).read_bytes()).hexdigest() == SHA, "retag checksum"
    tab = pd.read_csv(a.retag, usecols=["Tag", "TsTo", "Focal", "nClicks", "ICI1", "ICI2", "ICI3", "ICI4"], low_memory=False)
    tab = tab[tab.Tag.isin(DATES)].copy()
    tab["own"] = tab.Focal == 1
    tab["fast"] = (tab.nClicks >= 5) & (tab[["ICI1", "ICI2", "ICI3", "ICI4"]].sum(axis=1) < 0.5)
    frames, extra = [], {}
    for tag in sorted(DATES):
        c = tab[tab.Tag == tag]
        if not c.own.any():
            print(f"{tag}: no own codas, skipped")
            continue
        f, own, heard, cover = tag_frame(tag, c, a.tags)
        f["date"], f["split"] = DATES[tag]
        frames.append(f)
        extra[tag] = (own, cover)
        print(f"{tag} {DATES[tag][1]} points={len(f)} cue+={int(f.cue.sum())}")
    df = pd.concat(frames, ignore_index=True)
    dev, held = df[df.split == "dev"], df[df.split == "held"].copy()
    print(f"dev points {len(dev)} cue {int(dev.cue.sum())}; held points {len(held)} cue {int(held.cue.sum())}")

    sel = {}
    for col, name in (("cue", "C1"), ("cue2", "C2")):
        lodo = []
        for d in sorted(dev.date.unique()):
            b, f, _ = fit_pair(dev[dev.date != d], col)
            r = per_date(dev[dev.date == d], b, f, col)[d]
            if r[0] >= 5:
                lodo.append(r[1])
        sel[name] = np.mean(lodo)
        print(f"dev LODO {name} gain {np.mean(lodo):+.6f} ({sum(x > 0 for x in lodo)}/{len(lodo)})")
    best = max(sel, key=sel.get)
    print("selection:", best if sel[best] > 0 else "C1 (default: neither positive)")

    b, f, coef = fit_pair(dev, "cue")
    sgn = 1 if coef > 0 else -1
    r = per_date(held, b, f, "cue")
    sc = [d for d, v in r.items() if v[0] >= 5]
    G = np.mean([r[d][1] for d in sc])
    K = np.mean([r[d][2] for d in sc])
    npos = sum(r[d][1] > 0 for d in sc)
    for d in sorted(r):
        print(f"  {d}: cue+={r[d][0]} gain={r[d][1]:+.6f} K={r[d][2]:+.4f}")
    print(f"held G {G:+.6f} ({npos}/{len(sc)}), K {K:+.4f}, coef {coef:+.5f}")

    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(7)))
    nG, nK = [], []
    base_pred = {}
    for _ in range(a.draws):
        for tag, (own, cover) in extra.items():
            m = held.tag == tag
            if not m.any():
                continue
            lens = cover[:, 1] - cover[:, 0]
            L = lens.sum()
            cum = np.r_[0, np.cumsum(lens)]
            k = np.clip(np.searchsorted(cover[:, 0], own, side="right") - 1, 0, len(cover) - 1)
            inside = (own >= cover[k, 0]) & (own <= cover[k, 1])
            u = cum[k[inside]] + own[inside] - cover[k[inside], 0]
            if L > 120:
                u = (u + rng.uniform(60, L - 60)) % L
                kk = np.clip(np.searchsorted(cum, u, side="right") - 1, 0, len(cover) - 1)
                new = np.sort(cover[kk, 0] + u - cum[kk])
            else:
                new = np.sort(own)
            tt = held.loc[m, "t"].to_numpy()
            held.loc[m, "cue"] = (n_in(new, tt - 5, tt) > 0).astype(int)
            held.loc[m, "ownhist"] = n_in(new, tt - 60, tt - 5)
        rr = per_date(held, b, f, "cue")
        nG.append(np.mean([rr[d][1] for d in sc]))
        nK.append(np.nanmean([rr[d][2] for d in sc]))
    nG, nK = np.array(nG), np.array(nK)
    p = (1 + (nG >= G).sum()) / (1 + len(nG))
    pK = (1 + (sgn * nK >= sgn * K).sum()) / (1 + len(nK))
    print(f"rotation: null mean {nG.mean():+.6f}, p={p:.3f}; contrast p={pK:.3f}")

    held = df[df.split == "held"]
    bp, fp, _ = fit_pair(dev, "plac")
    rp = per_date(held, bp, fp, "plac")
    gf = np.mean([rp[d][1] for d in sc])
    print(f"placebo gain {gf:+.6f}")
    if len(sc) < 3:
        v = "INCONCLUSIVE"
    elif G > 0 and npos >= np.ceil(2 * len(sc) / 3) and p <= .05 and gf < G / 2 and sgn * K > 0 and pK <= .05:
        v = "HELD"
    elif G <= 0 or p > .20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print("verdict", v)


if __name__ == "__main__":
    main()
