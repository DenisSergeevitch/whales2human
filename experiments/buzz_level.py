"""T-300. Predict a small net depth change after two minutes of travel."""
import argparse
import hashlib
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

TRAIN = [("199a", "199b"), ("182a", "182b"), ("186a", "186b")]
TEST = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]
EARLY = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
LATE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
MINUTE = 60_000
WEIGHT = np.log(1.5)


def load(path, test, pairs=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (LATE if test else EARLY):
        raise ValueError("Check release against S148M / S160W")
    data = rdata.read_rda(path)
    m = data["mtab"]
    if test:
        tag, clock, depth, fluke, buzz = "ind", "datetime", "depth_first", "fluken", "BUZZ_pres"
        m["use"] = data["fitBool_baseline"]
    else:
        tag, clock, depth, fluke, buzz = "Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"
        m["use"] = m.Session == "Baseline"
    m["row"] = np.arange(1, len(m) + 1)
    tracks = {}
    for pair in (pairs if pairs is not None else TEST if test else TRAIN):
        for name in pair:
            year = "19" if test else "05" if name.startswith("199") else "17"
            g = m[m[tag] == f"sw{year}_{name}"].sort_values(clock)
            t = np.rint(g[clock].to_numpy() * 1000).astype(np.int64)
            if not len(t) or not np.all(np.diff(t) == MINUTE):
                raise ValueError(f"Unexpected minute grid on {name}")
            if not np.all(np.diff(g.row.to_numpy()) == 1):
                raise ValueError(f"Nonconsecutive source rows on {name}")
            use = g.use.fillna(False).to_numpy(dtype=bool)
            if year == "17":
                end = "07-01T22:18" if name.startswith("182") else "07-06T04:12"
                use = use & (t <= datetime.fromisoformat(f"2017-{end}+00:00").timestamp()*1000)
            d, f, z = (g[k].to_numpy(dtype=float, na_value=np.nan) for k in (depth, fluke, buzz))
            if test and not np.isin(z[np.isfinite(z)], [0, 1]).all():
                raise ValueError("Unexpected BUZZ_pres")
            d = np.where(use & np.isfinite(d), d, np.nan)
            valid = np.isfinite(d) & np.isfinite(f) & np.isfinite(z) & (z >= 0) & (f >= 0)
            # Five completed bins. Only the first depth is needed on the boundary row.
            ready = np.zeros(len(t), dtype=bool)
            ready[5:] = np.isfinite(d[5:]) & (np.convolve(valid[:-1], np.ones(5), "valid") == 5)
            tracks[name] = t, d, f, (z > 0).astype(float), g.row.to_numpy(), ready
    return tracks


def motion(d, f, i):
    changes = (d[i] - d[i-1], d[i-1] - d[i-2], d[i] - d[i-5])
    return [d[i]/500, *(v/100 for x in changes for v in (x, abs(x))),
            f[i-1]/20, f[i-5:i].mean()/20]


def cases(tracks, pairs):
    rows = []
    for left, right in pairs:
        for a, b in ((left, right), (right, left)):
            at, ad, af, az, ar, av = tracks[a]
            bt, bd, bf, bz, br, bv = tracks[b]
            count = Counter()
            for i, t in enumerate(bt):
                if not bv[i]:
                    count["B_history"] += 1
                    continue
                if bd[i] < 100:
                    count["shallow"] += 1
                    continue
                last, prev = bd[i]-bd[i-1], bd[i-1]-bd[i-2]
                if min(abs(last), abs(prev)) < 20 or last*prev <= 0:
                    count["travel"] += 1
                    continue
                j = np.searchsorted(at, t-MINUTE, side="right") - 1
                if j < 0 or t-at[j] >= 2*MINUTE or not av[j]:
                    count["A_history"] += 1
                    continue
                if i+1 == len(bt) or not np.isfinite(bd[i+1]):
                    count["follow_up"] += 1
                    continue
                own = motion(bd, bf, i) + [bz[i-1], bz[i-5:i].mean()]
                other = motion(ad, af, j) + [az[j-5:j-1].mean(), abs(ad[j]-bd[i])/500]
                delta = bd[i+1]-bd[i]
                rows.append(dict(pair=left[:3], B=b, A=a, b_row=br[i], cue_row=ar[j-1],
                                 hour=t//3_600_000, lag=(t-at[j])/1000, prev=prev, last=last,
                                 delta=delta, y=int(abs(delta) <= 10), z=int(az[j-1]),
                                 own=own, both=own+other))
                count["scored"] += 1
            print(a, "->", b, len(bt), dict(count))
    return pd.DataFrame(rows)


def logistic(x):
    return np.exp(-np.logaddexp(0, -x))


def fit(x, y):
    """Newton steps on summed log loss + 2 * squared slope norm."""
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0] + [4]*(len(beta)-1))
    for _ in range(60):
        p = logistic(x @ beta)
        h = x.T @ ((p*(1-p))[:, None] * x) + penalty
        step = np.linalg.solve(h, x.T @ (p-y) + penalty @ beta)
        beta -= step
        if np.max(np.abs(step)) < 1e-10:
            return beta
    raise ArithmeticError("Logistic fit did not converge")


def forecast(train, out):
    def matrix(df, key):
        return np.column_stack((np.ones(len(df)), np.stack(df[key])))

    result = out.drop(columns=["own", "both"]).copy()
    for key, target, label in (("own", "y", "B_only"), ("both", "y", "history"), ("both", "z", "q")):
        beta = fit(matrix(train, key), train[target].to_numpy())
        logit = matrix(out, key) @ beta
        result[label] = logistic(logit)
        if target == "y":
            result[label+"_loss"] = np.logaddexp(0, logit) - result.y*logit
        if label == "history":
            result["base"] = logit
    logit = result.base + WEIGHT*(result.z-result.q)
    result["cue"] = logistic(logit)
    result["cue_loss"] = np.logaddexp(0, logit) - result.y*logit
    result["saving"] = result.history_loss - result.cue_loss
    result["slope"] = (result.history-result.y)*(result.z-result.q)
    return result


def weights(df):
    per_b = df.groupby("B").B.transform("size")
    per_pair = df.groupby("pair").B.transform("nunique")
    return 1 / (per_b * per_pair * df.pair.nunique())


def summary(label, df):
    w = weights(df)
    fields = ["B_only_loss", "history_loss", "cue_loss", "saving", "slope"]
    print(label, "cases", len(df), "events/rows by flag 0,1",
          *(f"{g.y.sum()}/{len(g)}" for g in (df[df.z == k] for k in (0, 1))),
          "B/history/cue/saving/slope", *(f"{w @ df[k]:.8f}" for k in fields),
          "better/worse", (df.saving > 0).sum(), (df.saving < 0).sum(),
          "misses at .5", *(int(((df[k] >= .5) != df.y).sum()) for k in ("history", "cue")))


def rotate(df):
    rng = np.random.default_rng(321)
    z = df.z.to_numpy()
    w = weights(df).to_numpy()
    # The two possible losses per row stay fixed in the retrospective control.
    losses = []
    for value in (0, 1):
        logit = df.base + WEIGHT*(value-df.q)
        losses.append((np.logaddexp(0, logit) - df.y*logit).to_numpy())
    null = np.zeros(1999)
    movable = 0
    for ix in df.groupby(["B", "hour"]).indices.values():
        labels = z[ix]
        if labels.min() != labels.max():
            movable += len(ix)
        offsets = rng.integers(len(ix), size=len(null))
        shifted = labels[(np.arange(len(ix)) - offsets[:, None]) % len(ix)]
        null += np.where(shifted, losses[1][ix], losses[0][ix]) @ w[ix]
    n = np.sum(null <= w @ df.cue_loss + 1e-12)
    print("movable", movable, "rotation mean loss", round(null.mean(), 8),
          "at least as good", n, "/ 1999, plus-one tail", (1+n)/2000)


def transit_check(df):
    # Each tag occupies consecutive original rows, one per minute.
    prior = df.groupby("B").b_row.diff() == 1
    summary("first of run", df[~prior])
    change = (df.z - df.groupby("B").z.shift())[prior & df.y.eq(1)]
    print("event vs preceding minute: later only / earlier only / same",
          (change == 1).sum(), (change == -1).sum(), (change == 0).sum())
    gains = []
    for ix in df.groupby(["pair", "hour"]).groups.values():
        keep = df.drop(index=ix)
        gains.append(weights(keep) @ keep.saving)
    print("omit one pair-hour: saving range", round(min(gains), 8), round(max(gains), 8))


def hindsight(df):
    """Diagnostics chosen after transfer. Never use for fitting a forecast."""
    print("pooled B/history/cue", *df[["B_only_loss", "history_loss", "cue_loss"]].mean().round(8))
    first = df.groupby("B").b_row.diff() != 1
    largest = df.pair.value_counts().idxmax()
    summary("first excluding " + largest, df[first & (df.pair != largest)])
    w = weights(df)
    x = df.z - df.q

    def slope(a):
        return w @ ((logistic(df.base + a*x) - df.y)*x)

    # Convex loss. On these data the nonnegative minimum is in [0, 1].
    lo, hi = 0., 1.
    if slope(hi) <= 0:
        raise ArithmeticError("Minimum outside bracket")
    for _ in range(45):
        mid = (lo+hi)/2
        if slope(mid) < 0:
            lo = mid
        else:
            hi = mid
    value = df.base + lo*x
    gain = w @ (df.history_loss - np.logaddexp(0, value) + df.y*value)
    print("hindsight weight, saving", round(lo, 8), round(gain, 8))


def report(df, details):
    for name, group in df.groupby("pair"):
        summary(name, group)
    summary("all", df)
    summary("not slowing", df[df["last"].abs() >= df.prev.abs()])
    for name in df.pair.unique():
        summary("omit " + name, df[df.pair != name])
    rotate(df)
    transit_check(df)
    hindsight(df)
    if details:
        print(df.to_csv(index=False, float_format="%.12g"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("early", type=Path)
    parser.add_argument("late", type=Path, nargs="?")
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    print("Development")
    early = cases(load(args.early, False), TRAIN)
    folds = [forecast(early[early.pair != name], group) for name, group in early.groupby("pair")]
    report(pd.concat(folds, ignore_index=True), args.cases)
    if args.late:
        print("Transfer")
        late = cases(load(args.late, True), TEST)
        report(forecast(early, late), args.cases)
