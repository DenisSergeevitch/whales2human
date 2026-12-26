"""Separate recount of experiments/third_voice_turn.py, written without its code.

Rebuilds the caller classes, the eligible moments, the primary coefficient F, the placebo P,
the leave-one-date-out squared error and the verdict criteria (a)-(d) point estimates. Then,
POST HOC (after the frozen score): per-date exclusion counts, and the share of moments per date.

Usage: python3 -I experiments/third_voice_turn_check.py RETAG_CSV S06_DIR --out FILE
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402  (all repairs on by default)

DAYS = {"2014-04-29": ("sw14_119a", "sw14_119b"), "2015-03-19": ("sw15_078a", "sw15_078c"),
        "2015-03-31": ("sw15_090a", "sw15_090b"), "2015-04-01": ("sw15_091a", "sw15_091b")}
OUT = []


def emit(s=""):
    print(s)
    OUT.append(s)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_table(path):
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    want = {"sw" + t.split("_")[1]: t for pair in DAYS.values() for t in pair}
    df = df[df["Tag"].isin(want)].copy()
    df["tag"] = df["Tag"].map(want)
    df["n"] = df["nClicks"].astype(float).astype(int)
    icis = df[[f"ICI{k}" for k in range(1, 40) if f"ICI{k}" in df]].astype(float)
    df["icis"] = [tuple(r[:n - 1]) for r, n in zip(icis.to_numpy(), df["n"])]
    df = df[(df["n"] >= 2) & df["icis"].map(lambda v: len(v) > 0 and min(v) > 0)]
    df["t0"] = df["TsTo"].astype(float)
    df["t1"] = df["t0"] + df["icis"].map(sum)
    df["own"] = df["Focal"].astype(float) == 1.0
    return df.sort_values(["tag", "t0"])


def twin(r, other, lag):
    """rows of `other` that are the same call as r: onset within 2 s, every ICI within 2 ms."""
    c = other[(other["n"] == r.n) & ((other["t0"] - (r.t0 + lag)).abs() <= 2)]
    keep = [abs(np.array(v) - np.array(r.icis)).max() <= 0.002 for v in c["icis"]]
    return c[keep]


def lag_of(da, db):
    lags = []
    for r in da[da["n"] >= 4].itertuples():
        same = db[(db["n"] == r.n)]
        for v, t in zip(same["icis"], same["t0"]):
            if abs(np.array(v) - np.array(r.icis)).max() <= 0.002:
                lags.append(t - r.t0)
    lags = np.array(lags)
    vals, cnt = np.unique(np.round(lags), return_counts=True)
    m = vals[cnt.argmax()]
    return float(np.median(lags[np.abs(lags - m) <= 2]))


def heading_vec(h, a, b):
    z = np.exp(1j * h["head"][int(round(a * 10)):int(round(b * 10)) + 1])
    return np.angle(z.mean())


def flat(h, a, b):
    return np.abs(np.degrees(h["pitch"][int(round(a * 10)):int(round(b * 10)) + 1])).max() <= 70


def change(h, a, b):
    if not (flat(h, a, a + 2) and flat(h, b - 2, b)):
        return np.nan
    return abs(np.degrees(np.angle(np.exp(1j * (heading_vec(h, b - 2, b) - heading_vec(h, a, a + 2))))))


def main():
    a = sys.argv[1:]
    out = a[a.index("--out") + 1]
    table, folder = a[0], Path(a[1])
    emit(f"S19A sha256 {sha(table)[:12]}")
    df = read_table(table)
    H = {}
    for pair in DAYS.values():
        for t in pair:
            m = s06.loadmat(str(folder / f"{t}prh10.mat"), variable_names=["p", "pitch", "roll", "head", "A", "fs"])
            A = np.asarray(m["A"], float)
            sm = pd.DataFrame(A).rolling(10, center=True, min_periods=1).mean().to_numpy()
            H[t] = dict(p=np.ravel(m["p"]), pitch=np.ravel(m["pitch"]), roll=np.ravel(m["roll"]),
                        head=np.ravel(m["head"]), dyn=np.linalg.norm(A - sm, axis=1))
    rows, why = [], []
    for day, (x, y) in DAYS.items():
        lag = lag_of(df[df.tag == x], df[df.tag == y])
        emit(f"{day}: clock {x}->{y} {lag:+.3f} s")
        for L, P, sh in ((x, y, lag), (y, x, -lag)):
            dl, dp, hl, hp = df[df.tag == L], df[df.tag == P], H[L], H[P]
            lo_l, hi_l, lo_p, hi_p = dl.t0.min(), dl.t0.max(), dp.t0.min(), dp.t0.max()
            for r in dl[~dl.own].itertuples():
                tw = twin(r, dp, sh)
                if len(tw) == 0:
                    why.append((day, "listener tag only")); continue
                third = not tw["own"].any()
                s, t = r.t0, r.t1
                if not (s - 60 >= lo_l and t + 30 <= hi_l and s - 60 + sh >= lo_p and t + 30 + sh <= hi_p
                        and s - 60 >= 0 and s - 60 + sh >= 0 and (t + 30) * 10 < len(hl["p"])
                        and (t + 30 + sh) * 10 < len(hp["p"])):
                    why.append((day, "span")); continue
                if hl["p"][int(round(s * 10))] < 5 or hp["p"][int(round((s + sh) * 10))] < 5:
                    why.append((day, "shallow")); continue
                if ((dl.own) & (dl.t0 >= s - 3) & (dl.t0 <= t)).any():
                    why.append((day, "own coda over cue")); continue
                yv, pr, tp = change(hl, t, t + 30), change(hl, t - 30, t), change(hp, t - 30 + sh, t + sh)
                if np.isnan(yv) or np.isnan(pr) or np.isnan(tp):
                    why.append((day, "pitch")); continue
                why.append((day, "used third" if third else "used partner"))
                dep = lambda h, u: h["p"][int(round(u * 10))]
                seg = lambda arr, u: arr[int(round((u - 10) * 10)):int(round(u * 10)) + 1]
                hr = (sum(int(v) * w for v, w in zip(r.TagOnTime.split(":"), (3600, 60, 1))) + t) / 3600 % 24
                rows.append(dict(
                    day=day, clock=(t if L == x else t + sh), third=float(third), y=yv,
                    pre=change(hl, s - 30, s), pre_prior=change(hl, s - 60, s - 30),
                    prior=pr, dL=dep(hl, t), vL=(dep(hl, t) - dep(hl, t - 10)) / 10,
                    roll=np.degrees(np.abs(seg(hl["roll"], t)).mean()),
                    pitch=np.degrees(np.abs(seg(hl["pitch"], t)).mean()), dyn=np.abs(seg(hl["dyn"], t)).mean(),
                    ownL=((dl.own) & (dl.t0 >= t - 60) & (dl.t0 < t)).sum(),
                    heardL=((~dl.own) & (dl.t0 >= t - 60) & (dl.t0 < t)).sum(),
                    dP=dep(hp, t + sh), vP=(dep(hp, t + sh) - dep(hp, t + sh - 10)) / 10, turnP=tp,
                    ownP=((dp.own) & (dp.t0 >= t + sh - 60) & (dp.t0 < t + sh)).sum(),
                    gap=abs(dep(hp, t + sh) - dep(hl, t)),
                    s=np.sin(2 * np.pi * hr / 24), c=np.cos(2 * np.pi * hr / 24)))
    R = pd.DataFrame(rows)
    riv = ["prior", "dL", "vL", "roll", "pitch", "dyn", "ownL", "heardL", "dP", "vP", "turnP", "ownP", "gap", "s", "c"]

    def fit(D, ycol="y", fe=True, cue=True, prior="prior"):
        cols = [prior if k == "prior" else k for k in riv]
        X = np.column_stack([np.ones(len(D)), D[cols].to_numpy(float)] +
                            ([pd.get_dummies(D.day, drop_first=True).to_numpy(float)] if fe else []) +
                            ([D.third.to_numpy()] if cue else []))
        return np.linalg.lstsq(X, D[ycol].to_numpy(float), rcond=None)[0], X

    emit(f"moments {len(R)}: third {int(R.third.sum())}, partner {int((1 - R.third).sum())}")
    b, _ = fit(R)
    Pd = R.dropna(subset=["pre", "pre_prior"])
    bp, _ = fit(Pd, "pre", prior="pre_prior")
    emit(f"F {b[-1]:+.2f}  P {bp[-1]:+.2f}  D {b[-1] - bp[-1]:+.2f}")
    se0 = se1 = 0.0
    for d in R.day.unique():
        tr, te = R[R.day != d], R[R.day == d]
        for cue in (False, True):
            bb, _ = fit(tr, fe=False, cue=cue)
            _, Xt = fit(te, fe=False, cue=cue)
            e = ((Xt @ bb - te.y.to_numpy()) ** 2).sum()
            se0, se1 = (se0 + e, se1) if not cue else (se0, se1 + e)
    emit(f"held-out MSE rival {se0 / len(R):.2f}, with cue {se1 / len(R):.2f}")
    pos = cnt = 0
    for d, g in R.groupby("day"):
        if g.third.sum() >= 5 and (1 - g.third).sum() >= 1:
            bb, _ = fit(g, fe=False)
            cnt += 1; pos += bb[-1] > 0
            emit(f"  {d}: F {bb[-1]:+.2f} (n {len(g)}, third {int(g.third.sum())})")
    emit(f"criterion (a) point estimate positive: {b[-1] > 0}; (c) cue lowers held-out MSE: {se1 < se0}; "
         f"(d) positive dates {pos} of {cnt} counted, needs >= 3: {pos >= 3}")
    emit("verdict without bootstrap: " + ("NOT SUPPORTED" if not (b[-1] > 0 and se1 < se0 and pos >= 3)
                                          else "point criteria met, see bootstrap"))
    emit("\nPOST HOC (after the frozen score): where each heard coda went, by date")
    W = pd.DataFrame(why, columns=["day", "fate"])
    emit(W.groupby(["day", "fate"]).size().unstack(fill_value=0).to_string())
    Path(out).write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
