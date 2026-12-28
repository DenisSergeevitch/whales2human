"""POST HOC checks for third-voice-turn, written after the frozen score and after the pre-publication review.

Reuses the reading, matching and heading code of the separate recount (third_voice_turn_check.py),
not the scorer's. Adds what the review asked for:
  1. input hashes;
  2. where each heard coda went, by caller class (is the pitch rule unequal between arms?);
  3. the scorer's span reading (from the coda start) and the plan's reading (from 60 s before):
     moments, F, P, D, held-out error, and an episode bootstrap of F and D under each,
     counting resamples that lose one class (dropped, not hidden);
  4. listener fixed effects in place of date effects (sw15_090a heard only third voices);
  5. the plan's record-skip rule (within 100 s either side): how many moments it touches.

Usage: python3 -I experiments/third_voice_turn_posthoc.py RETAG_CSV S06_DIR --out FILE
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import third_voice_turn_check as C  # noqa: E402

SEED = 20261226
SKIPS = {"sw15_078c": 16346.0, "sw15_091a": 6432.0}
RIV = ["prior", "dL", "vL", "roll", "pitch", "dyn", "ownL", "heardL", "dP", "vP", "turnP", "ownP", "gap", "s", "c"]
OUT = []


def emit(s=""):
    print(s)
    OUT.append(s)


def build(df, H, span_from_start):
    rows, fates = [], []
    for day, (x, y) in C.DAYS.items():
        lag = C.lag_of(df[df.tag == x], df[df.tag == y])
        for L, P, sh in ((x, y, lag), (y, x, -lag)):
            dl, dp, hl, hp = df[df.tag == L], df[df.tag == P], H[L], H[P]
            lo_l, hi_l, lo_p, hi_p = dl.t0.min(), dl.t0.max(), dp.t0.min(), dp.t0.max()
            for r in dl[~dl.own].itertuples():
                tw = C.twin(r, dp, sh)
                if len(tw) == 0:
                    fates.append((day, "single", "listener tag only")); continue
                cls = "partner" if tw["own"].any() else "third"
                s, t = r.t0, r.t1
                a0 = s if span_from_start else s - 60
                if not (a0 >= lo_l and t + 30 <= hi_l and a0 + sh >= lo_p and t + 30 + sh <= hi_p
                        and s - 60 >= 0 and s - 60 + sh >= 0 and (t + 30) * 10 < len(hl["p"])
                        and (t + 30 + sh) * 10 < len(hp["p"])):
                    fates.append((day, cls, "span")); continue
                if hl["p"][int(round(s * 10))] < 5 or hp["p"][int(round((s + sh) * 10))] < 5:
                    fates.append((day, cls, "shallow")); continue
                if ((dl.own) & (dl.t0 >= s - 3) & (dl.t0 <= t)).any():
                    fates.append((day, cls, "own coda over cue")); continue
                yv, pr, tp = C.change(hl, t, t + 30), C.change(hl, t - 30, t), C.change(hp, t - 30 + sh, t + sh)
                if np.isnan(yv) or np.isnan(pr) or np.isnan(tp):
                    fates.append((day, cls, "pitch")); continue
                fates.append((day, cls, "used"))
                dep = lambda h, u: h["p"][int(round(u * 10))]
                seg = lambda arr, u: arr[int(round((u - 10) * 10)):int(round(u * 10)) + 1]
                hr = (sum(int(v) * w for v, w in zip(r.TagOnTime.split(":"), (3600, 60, 1))) + t) / 3600 % 24
                near_skip = any(k in SKIPS and u0 - 60 <= SKIPS[k] + 100 and u1 + 30 >= SKIPS[k] - 100
                                for k, u0, u1 in ((L, s, t), (P, s + sh, t + sh)))
                rows.append(dict(
                    day=day, L=L, clock=(t if L == x else t + sh), third=float(cls == "third"), y=yv,
                    pre=C.change(hl, s - 30, s), pre_prior=C.change(hl, s - 60, s - 30), near_skip=near_skip,
                    prior=pr, dL=dep(hl, t), vL=(dep(hl, t) - dep(hl, t - 10)) / 10,
                    roll=np.degrees(np.abs(seg(hl["roll"], t)).mean()),
                    pitch=np.degrees(np.abs(seg(hl["pitch"], t)).mean()), dyn=np.abs(seg(hl["dyn"], t)).mean(),
                    ownL=((dl.own) & (dl.t0 >= t - 60) & (dl.t0 < t)).sum(),
                    heardL=((~dl.own) & (dl.t0 >= t - 60) & (dl.t0 < t)).sum(),
                    dP=dep(hp, t + sh), vP=(dep(hp, t + sh) - dep(hp, t + sh - 10)) / 10, turnP=tp,
                    ownP=((dp.own) & (dp.t0 >= t + sh - 60) & (dp.t0 < t + sh)).sum(),
                    gap=abs(dep(hp, t + sh) - dep(hl, t)),
                    s=np.sin(2 * np.pi * hr / 24), c=np.cos(2 * np.pi * hr / 24)))
    R = pd.DataFrame(rows).sort_values(["day", "clock"]).reset_index(drop=True)
    ep = (R.day != R.day.shift()) | (R.clock - R.clock.shift() > 120)
    R["episode"] = ep.cumsum()
    return R, pd.DataFrame(fates, columns=["day", "cls", "fate"])


def coef(D, ycol="y", prior="prior", group="day", cue=True):
    if ycol == "pre":
        D = D.dropna(subset=["pre", "pre_prior"])
    if D.third.nunique() < 2 or len(D) < len(RIV) + 6:
        return np.nan, None, None
    cols = [prior if k == "prior" else k for k in RIV]
    parts = [np.ones(len(D)), D[cols].to_numpy(float)]
    if group:
        parts.append(pd.get_dummies(D[group], drop_first=True).to_numpy(float))
    if cue:
        parts.append(D.third.to_numpy())
    X = np.column_stack(parts)
    b = np.linalg.lstsq(X, D[ycol].to_numpy(float), rcond=None)[0]
    return b[-1], b, X


def heldout(R):
    e0 = e1 = 0.0
    for d in R.day.unique():
        tr, te = R[R.day != d], R[R.day == d]
        for cue in (False, True):
            cols = RIV
            Xtr = np.column_stack([np.ones(len(tr)), tr[cols].to_numpy(float)] + ([tr.third.to_numpy()] if cue else []))
            Xte = np.column_stack([np.ones(len(te)), te[cols].to_numpy(float)] + ([te.third.to_numpy()] if cue else []))
            b = np.linalg.lstsq(Xtr, tr.y.to_numpy(float), rcond=None)[0]
            e = float(((Xte @ b - te.y.to_numpy()) ** 2).sum())
            if cue:
                e1 += e
            else:
                e0 += e
    return e0 / len(R), e1 / len(R)


def boot(R, group, reps=2000):
    rng = np.random.default_rng(SEED)
    eps = {d: g.episode.unique() for d, g in R.groupby("day")}
    F, D, lost = [], [], 0
    for _ in range(reps):
        pick = [e for d, es in eps.items() for e in rng.choice(es, len(es), replace=True)]
        S = pd.concat([R[R.episode == e] for e in pick])
        f = coef(S, group=group)[0]
        p = coef(S, "pre", "pre_prior", group=group)[0]
        if np.isnan(f) or np.isnan(p):
            lost += 1
            continue
        F.append(f); D.append(f - p)
    q = lambda v: np.percentile(v, [2.5, 97.5])
    return q(F), q(D), lost


def main():
    a = sys.argv[1:]
    out = a[a.index("--out") + 1]
    table, folder = a[0], Path(a[1])
    listed = (HERE / "inputs.sha256").read_text().split()
    files = [Path(table)] + [folder / f"{t}prh10.mat" for p in C.DAYS.values() for t in p]
    ok = all(hashlib.sha256(f.read_bytes()).hexdigest() in listed for f in files)
    emit(f"POST HOC, after the frozen score and the review. Input hashes in inputs.sha256: {ok} ({len(files)} files)")
    df = C.read_table(table)
    H = {}
    for pair in C.DAYS.values():
        for t in pair:
            m = C.s06.loadmat(str(folder / f"{t}prh10.mat"), variable_names=["p", "pitch", "roll", "head", "A", "fs"])
            A = np.asarray(m["A"], float)
            sm = pd.DataFrame(A).rolling(10, center=True, min_periods=1).mean().to_numpy()
            H[t] = dict(p=np.ravel(m["p"]), pitch=np.ravel(m["pitch"]), roll=np.ravel(m["roll"]),
                        head=np.ravel(m["head"]), dyn=np.linalg.norm(A - sm, axis=1))
    for label, sfs in (("scorer reading (span from coda start)", True), ("plan reading (span from 60 s before)", False)):
        R, W = build(df, H, sfs)
        emit(f"\n== {label} ==")
        if sfs:
            emit("Fate of heard codas by caller class:")
            emit(W.groupby(["cls", "fate"]).size().unstack(fill_value=0).to_string())
            for cls in ("partner", "third"):
                w = W[W.cls == cls]
                reach = (w.fate.isin(["pitch", "used"])).sum()
                emit(f"  {cls}: lost to the pitch rule {(w.fate == 'pitch').sum()} of {reach} that reached it")
            emit("Moments by listener (third / all):")
            for L, g in R.groupby("L"):
                emit(f"  {L}: {int(g.third.sum())} / {len(g)}")
        F = coef(R)[0]
        P = coef(R, "pre", "pre_prior")[0]
        e0, e1 = heldout(R)
        emit(f"moments {len(R)} (third {int(R.third.sum())}), episodes {R.episode.nunique()}, dates {R.day.nunique()}")
        emit(f"F {F:+.2f}  P {P:+.2f}  D {F - P:+.2f}  held-out MSE {e0:.2f} -> {e1:.2f}")
        (fl, fh), (dl, dh), lost = boot(R, "day")
        emit(f"episode bootstrap (2000, seed {SEED}, date strata): F [{fl:+.2f}, {fh:+.2f}]  D [{dl:+.2f}, {dh:+.2f}]"
             f"  resamples dropped for losing a class or too few rows: {lost}")
        if sfs:
            FL = coef(R, group="L")[0]
            PL = coef(R, "pre", "pre_prior", group="L")[0]
            (gl, gh), (hl_, hh), lost2 = boot(R, "L")
            emit(f"listener fixed effects instead of date: F {FL:+.2f} [{gl:+.2f}, {gh:+.2f}]  D {FL - PL:+.2f} "
                 f"[{hl_:+.2f}, {hh:+.2f}]  dropped {lost2}")
            R2 = R[R.L != "sw15_090a"]
            emit(f"without listener sw15_090a (all third): n {len(R2)} (third {int(R2.third.sum())}) F {coef(R2)[0]:+.2f}")
            emit(f"moments whose window lies within 100 s of an unrepaired record skip (plan rule): {int(R.near_skip.sum())}")
    Path(out).write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
