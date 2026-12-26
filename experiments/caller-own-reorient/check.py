"""Separate recount for caller-own-reorient (written after the later-date result).

Shares no code with score.py: pandas for the coda table, scipy Rotation for the
orientation (Kabsch fit of two reference vectors instead of an explicit TRIAD
matrix), sklearn-free ridge via numpy lstsq on an augmented system, and a
different random generator for the rotation null. Recomputes points, the
frozen-cue gain, the level-free contrast, the placebo and the verdict.
Also a measurement check: on development points with |pitch| < 30 deg in the
whole window, the A/M angle against the published-heading change.

    python3 -I experiments/caller-own-reorient/check.py --retag RETAG.csv --tags S06_DIR --out experiments/caller-own-reorient/check.txt
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import median_filter
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

DEVT = ["sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b", "sw078a", "sw078b",
        "sw078c", "sw085a", "sw090a", "sw090b"]
LATER = ["sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a"]
SKIP = {"sw091a": 6432.0, "sw078c": 16346.0}
COLS = ["rot0", "rot1", "dyn", "depth", "shallow", "vspeed", "abspitch", "absroll",
        "activity", "heard5", "ownhist", "elapsed", "tagtime"]


def orient(A, M, fs, u):
    a, b = int(np.floor(fs * (u - 1))) + 1, int(np.floor(fs * u)) + 1
    g, m = A[a:b].mean(0), M[a:b].mean(0)
    if not (np.isfinite(g).all() and np.isfinite(m).all()):
        return None
    h = m - g * (m @ g) / (g @ g)  # horizontal magnetic part
    # world 'down' and 'magnetic north' as seen in the tag frame -> rotation tag->world
    r, _ = Rotation.align_vectors([[0, 0, 1], [1, 0, 0]], [g / np.linalg.norm(g), h / np.linalg.norm(h)],
                                  weights=[1e6, 1])
    return r


def ang(r1, r2):
    return float(np.degrees((r2 * r1.inv()).magnitude()))


def tag_points(tag, df, folder):
    f = sorted(Path(folder).glob(f"sw1?_{tag[2:]}prh*.mat"))
    d = s06.loadmat(str(f[0]), squeeze_me=True, variable_names=["p", "A", "M", "pitch", "roll", "head", "fs"])
    fs = float(d["fs"])
    p = np.asarray(d["p"], float).ravel()
    n = len(p)
    A, M = np.asarray(d["A"], float)[:n], np.asarray(d["M"], float)[:n]
    pitch, roll, head = (np.asarray(d[k], float).ravel()[:n] for k in ("pitch", "roll", "head"))
    dep = np.roll(median_filter(p, 5, mode="nearest"), 2)
    dep[:4] = np.nan
    c = df[df.Tag == tag].sort_values("TsTo")
    allt = c.TsTo.to_numpy()
    own = c.loc[c.Focal == 1, "TsTo"].to_numpy()
    heard = c.loc[c.Focal != 1, "TsTo"].to_numpy()
    if len(own) == 0:
        return []
    starts = allt[np.r_[True, np.diff(allt) > 60]]
    ends = allt[np.r_[np.diff(allt) > 60, True]]
    grid = set()
    for s, e in zip(starts, ends):
        grid.update(range(int(np.floor(s / 5) * 5 + 5), int(e + 60) + 1, 5))
    cnt = lambda arr, lo, hi: int(((arr > lo) & (arr <= hi)).sum())  # noqa: E731
    rows = []
    for t in sorted(grid):
        if cnt(allt, t - 60, t) == 0 or t < 600 or (tag in SKIP and t + 10 > SKIP[tag]):
            continue
        a, b = int(np.floor(fs * (t - 21))) + 1, int(np.floor(fs * (t + 10))) + 1
        if a < 4 or b > n:
            continue
        if not all(np.isfinite(x[a:b]).all() for x in (A, M, dep, pitch, roll)):
            continue
        R = {u: orient(A, M, fs, u) for u in (t - 20, t - 10, t, t + 10)}
        if any(v is None for v in R.values()):
            continue
        i, i5 = int(np.floor(fs * t)), int(np.floor(fs * (t - 5)))
        sl2 = slice(int(np.floor(fs * (t - 2))) + 1, i + 1)
        sl10 = slice(int(np.floor(fs * (t - 10))) + 1, i + 1)
        bs = starts[starts <= t].max()
        ownon = own[np.r_[True, np.diff(own) > 60]]
        hw = slice(int(np.floor(fs * (t - 1))) + 1, i + 1)
        hw2 = slice(int(np.floor(fs * (t + 9))) + 1, int(np.floor(fs * (t + 10))) + 1)
        h0 = np.angle(np.exp(1j * head[hw]).mean())
        h1 = np.angle(np.exp(1j * head[hw2]).mean())
        rows.append(dict(
            tag=tag, t=t, y=ang(R[t], R[t + 10]), rot0=ang(R[t - 10], R[t]), rot1=ang(R[t - 20], R[t - 10]),
            dyn=np.linalg.norm(A[sl10], axis=1).std(), depth=dep[i], shallow=float(dep[i] < 10),
            vspeed=(dep[i] - dep[i5]) / 5, abspitch=abs(np.degrees(pitch[sl2].mean())),
            absroll=abs(np.degrees(np.angle(np.exp(1j * roll[sl2]).mean()))),
            activity=cnt(allt, t - 60, t), heard5=cnt(heard, t - 5, t), ownhist=cnt(own, t - 60, t - 5),
            elapsed=np.log1p(t - bs), tagtime=np.log(t), C1=float(cnt(own, t - 5, t) > 0),
            F1=float(cnt(own, t + 10, t + 15) > 0), C3=float(cnt(ownon, t - 5, t) > 0),
            dhead=abs(np.degrees(np.angle(np.exp(1j * (h1 - h0))))),
            level=float(np.abs(np.degrees(pitch[a:b])).max() < 30)))
    return rows


def ridge(tr, cols):
    X = tr[cols].to_numpy(float)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    k = Z.shape[1]
    P = np.sqrt(1e-3) * np.eye(k)[1:]
    beta = np.linalg.lstsq(np.r_[Z, P], np.r_[tr.y.to_numpy(), np.zeros(k - 1)], rcond=None)[0]
    return lambda te: np.c_[np.ones(len(te)), (te[cols].to_numpy(float) - mu) / sd] @ beta


def score(te, fr, fc, cue, need=5):
    out = {}
    for d, g in te.groupby("date"):
        c = g[cue].to_numpy() > 0
        if c.sum() < need:
            continue
        er, ec = g.y - fr(g), g.y - fc(g)
        out[d] = ((er ** 2).mean() - (ec ** 2).mean(), er[c].mean() - er[~c].mean())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=499)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lines = []
    say = lambda s: (print(s), lines.append(s))  # noqa: E731
    df = pd.read_csv(a.retag, usecols=["Tag", "TsTo", "Focal", "Date"])
    date = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02",
            "sw078": "2015-03-19", "sw085": "2015-03-26", "sw090": "2015-03-31", "sw091": "2015-04-01",
            "sw097": "2015-04-07", "sw100": "2015-04-10", "sw103": "2016-04-12", "sw115": "2016-04-24",
            "sw133": "2016-05-12", "sw134": "2016-05-13"}
    pts = []
    for tag in DEVT + LATER:
        for r in tag_points(tag, df, a.tags):
            r["date"], r["later"] = date[tag[:5]], tag in LATER
            pts.append(r)
    P = pd.DataFrame(pts)
    dev, lat = P[~P.later], P[P.later]
    say(f"points: development {len(dev)}, later {len(lat)}; later per date "
        f"{lat.groupby('date').size().to_dict()}; later C1 {int(lat.C1.sum())}")
    lv = dev[dev.level == 1]
    say(f"measurement check (development, |pitch|<30 deg throughout, n={len(lv)}): "
        f"Spearman(A/M angle, published |dhead|) = {lv.y.corr(lv.dhead, method='spearman'):.3f}; "
        f"median angle {lv.y.median():.1f}, median |dhead| {lv.dhead.median():.1f} deg")
    fr = ridge(dev, COLS)
    fc = ridge(dev, COLS + ["C1"])
    fp = ridge(dev, COLS + ["F1"])
    sc = score(lat, fr, fc, "C1")
    g = np.mean([v[0] for v in sc.values()])
    k = np.mean([v[1] for v in sc.values()])
    pos = sum(v[0] > 0 for v in sc.values())
    for d, v in sc.items():
        say(f"  {d}: gain {v[0]:+.3f}, contrast {v[1]:+.2f}")
    pl = score(lat.assign(C1=lat.F1), fr, fp, "C1", need=0)
    plg = np.mean([pl[d][0] for d in sc if d in pl]) if pl else float("nan")
    say(f"later: gain {g:+.3f} on {pos}/{len(sc)} dates, contrast {k:+.3f}; placebo F1 gain (same dates) {plg:+.3f}")
    # rotation null: shift every later tag's own-coda indicator series by a whole number of grid
    # steps within that tag (a coarser null than score.py, which shifts coda times over coverage)
    rng = np.random.Generator(np.random.PCG64(7))
    ng, nk = [], []
    for _ in range(a.draws):
        L = lat.copy()
        for tag, idx in L.groupby("tag").groups.items():
            s = int(rng.integers(1, len(idx))) if len(idx) > 1 else 0
            for c in ("C1", "ownhist"):  # activity stays fixed in this coarser null
                L.loc[idx, c] = np.roll(L.loc[idx, c].to_numpy(), s)
        s2 = score(L, fr, fc, "C1")
        if s2:
            ng.append(np.mean([v[0] for v in s2.values()]))
            nk.append(np.mean([v[1] for v in s2.values()]))
    ng, nk = np.array(ng), np.array(nk)
    pg, pk = (1 + (ng >= g).sum()) / (1 + len(ng)), (1 + (nk >= k).sum()) / (1 + len(nk))
    say(f"grid-roll null ({len(ng)} draws): gain p {pg:.3f}, contrast p {pk:.3f}")
    nd = len(sc)
    if nd < 3:
        v = "INCONCLUSIVE (too few dates)"
    elif g > 0 and pos >= np.ceil(2 * nd / 3) and pg <= .05 and k > 0 and pk <= .05 and plg < g / 2:
        v = "HELD"
    elif g <= 0 or pg > .20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    say(f"VERDICT (recount): {v}")
    Path(a.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
