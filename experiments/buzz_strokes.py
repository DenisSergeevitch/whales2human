"""T-148. Forecast strokes from simultaneous tags. See buzz-strokes-plan.md."""
import argparse
import hashlib
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
TRAIN = "sw05_199"
TEST = ("sw17_182", "sw17_186")
# First no-sonar pass, first sonar (UTC), S101T Table 3.8.
LIMITS = {
    TRAIN: (pd.Timestamp.max, pd.Timestamp.max),
    TEST[0]: (pd.Timestamp("2017-07-01 22:18"), pd.Timestamp("2017-07-02 00:54")),
    TEST[1]: (pd.Timestamp("2017-07-06 04:12"), pd.Timestamp("2017-07-06 08:32")),
}
# Attachment minus implied origin. The common 2005 offset cancels.
ATTACH = {"sw17_182a": 282, "sw17_186b": -5}
FIELDS = ["depth_first", "depth_mean", "pitch_mean", "fl_rate", "nBUZZ", "RC_prop", "BUZZ_prop"]
MINUTE = pd.Timedelta(seconds=60)


def read(path, days):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong minute table SHA-256")
    m = pyreadr.read_r(str(path), use_objects=["mtab"])["mtab"]
    m["row"] = np.arange(1, len(m) + 1)
    m = m.loc[m.Tag_ID.str[:-1].isin(days)].copy()
    m["valid"] = np.isfinite(m[FIELDS]).all(axis=1)
    result = {}
    for tag, g in m.groupby("Tag_ID"):
        g = g.sort_values("Start_UTC")
        if not g.Start_UTC.diff().iloc[1:].eq(MINUTE).all():
            raise ValueError(f"Non-contiguous minutes for {tag}")
        result[tag] = list(g.itertuples())
    return result


def align(data, day, offset=0, verbose=False):
    """One candidate per B minute. Positive offset puts A later on the clock."""
    ns, stop = LIMITS[day]
    tags = sorted(tag for tag in data if tag.startswith(day))
    assert len(tags) == (3 if day == TRAIN else 2)
    rows, excluded = [], Counter()
    for atag, btag in zip(tags, tags[1:] + tags[:1]):
        aa, bb = data[atag], data[btag]
        shift = (ATTACH.get(atag, 0) - ATTACH.get(btag, 0)
                 if offset == "attachment" else offset)
        ends = [r.Start_UTC + pd.Timedelta(seconds=60 + shift) for r in aa]
        b_ends = [r.Start_UTC + MINUTE for r in bb]
        for i, b in enumerate(bb):
            t = b.Start_UTC
            if t + MINUTE > stop:
                excluded["after_cut"] += 1
                continue
            if i < 3 or not all(x.valid for x in bb[i-3:i]) or not np.isfinite(b.depth_first):
                excluded["B_history"] += 1
                continue
            prev, mid, old = bb[i-1], bb[i-2], bb[i-3]
            if b.depth_first < 100 or prev.RC_prop <= 0:
                excluded["B_depth_or_activity"] += 1
                continue
            j = bisect_right(ends, t - pd.Timedelta(seconds=30)) - 1
            if j < 2 or ends[j] <= t - pd.Timedelta(seconds=90):
                excluded["A_window"] += 1
                continue
            a, last, earlier = aa[j], aa[j-1], aa[j-2]
            if not all(x.valid for x in (a, last, earlier)):
                excluded["A_missing"] += 1
                continue
            cue = int(a.nBUZZ > 0)
            if not cue and not (a.nBUZZ == 0 and a.BUZZ_prop == 0 and a.RC_prop > 0):
                excluded["A_neither"] += 1
                continue
            if i + 1 == len(bb) or not np.isfinite(b.fl_rate):
                excluded["followup"] += 1
                continue
            # Pre-cue trend is diagnostic only.
            k = bisect_right(b_ends, ends[j] - MINUTE) - 1
            pre = float(bb[k].fl_rate > bb[k-1].fl_rate) if k >= 1 else np.nan
            x = [b.depth_first, prev.fl_rate, mid.fl_rate, old.fl_rate,
                 prev.pitch_mean, abs(prev.pitch_mean), b.depth_first - prev.depth_first,
                 b.depth_first - old.depth_first, prev.RC_prop,
                 prev.nBUZZ + mid.nBUZZ + old.nBUZZ,
                 a.depth_mean, a.pitch_mean, a.fl_rate, a.depth_mean - last.depth_mean,
                 abs(a.depth_mean - b.depth_first), last.RC_prop + earlier.RC_prop,
                 last.nBUZZ + earlier.nBUZZ]
            rows.append(dict(day=day, B=btag, b=b.row, A=atag, a=a.row, cue=cue,
                             lag=round((t - a.Start_UTC - MINUTE).total_seconds(), 1),
                             hour=t.floor("h"), early=t + MINUTE <= ns, pre=pre,
                             flat=prev.fl_rate <= mid.fl_rate, y=b.fl_rate, x=x))
    n = sum(len(data[tag]) for tag in tags)
    assert n == len(rows) + sum(excluded.values())
    if verbose:
        print(day, "bins", n, "excluded", dict(excluded))
    return pd.DataFrame(rows)


def ridge(x, y):
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    mean = y.mean(axis=0)
    coef = np.linalg.solve(z.T @ z + 30 * np.eye(z.shape[1]), z.T @ (y - mean))
    return lambda v: mean + (v - center) / scale @ coef


def fit(train):
    x = np.stack(train.x)
    own = ridge(x[:, :10], train.y.to_numpy())
    shared = ridge(x, train[["y", "cue"]].to_numpy())

    def predict(g):
        x = np.stack(g.x)
        c, p = shared(x).T
        u = g.cue - p.clip(0, 1)
        out = g.assign(own=own(x[:, :10]), C=c, u=u, F=c + 0.5*u, opposite=c - 0.5*u)
        out["gain"] = (out.y - out.C)**2 - (out.y - out.F)**2
        return out

    return predict

def weights(g):
    # Each day has the same weight. Then split equally between recipients.
    directions = g.groupby("day").B.transform("nunique")
    counts = g.groupby("B").B.transform("size")
    return (1 / (g.day.nunique() * directions * counts)).to_numpy()


def summary(label, g):
    w = weights(g)
    error = (w @ (g[["own", "C", "F", "opposite"]].to_numpy() - g.y.to_numpy()[:, None])**2)
    xy = w @ (g.u * (g.y - g.C))
    xx = w @ g.u**2
    beta = max(0, xy) / xx if xx else 0
    wins = (g.gain > 0).sum()
    losses = (g.gain < 0).sum()
    print(label, "buzz/n", f"{g.cue.sum()}/{len(g)}", "wins/losses/ties",
          wins, losses, len(g) - wins - losses, "MSE own C F opposite",
          *(f"{v:.7f}" for v in error), f"gain {w @ g.gain:.7f}",
          f"best_beta {beta:.6f} ceiling_pct {100 * beta * xy / error[1]:.5f}")


def rotate(g):
    g = g.reset_index(drop=True)
    w = weights(g)
    rng = np.random.default_rng(42)
    null = np.zeros(1999)
    for _, part in g.groupby(["B", "early"]):
        u = part.u.to_numpy()
        e = (part.y - part.C).to_numpy()
        shifts = rng.integers(len(part), size=len(null))
        v = u[np.arange(len(part)) - shifts[:, None]]
        null += (v*e - 0.25*v**2) @ w[part.index]
    tail = (1 + np.sum(null >= w @ g.gain - 1e-12)) / 2000
    print("rotation mean / 2.5%, 97.5% / add-one tail", f"{null.mean():.7f}",
          *(f"{v:.7f}" for v in np.quantile(null, [0.025, 0.975])), tail)


def diagnostics(g):
    # Retrospective checks, never used to construct forecasts.
    w = weights(g)
    e = g.y - g.C
    centered = e - e.groupby(g.B).transform("mean")
    u = g.u - g.u.groupby(g.B).transform("mean")
    gain = w @ (centered**2 - (centered - 0.5*u)**2)
    synthetic = g.y + 0.5*g.cue
    perturbed = w @ ((synthetic - g.C)**2 - (synthetic - g.F)**2)
    print("centered gain / synthetic gain", f"{gain:.7f}", f"{perturbed:.7f}")


def breakdown(g):
    for tag, grp in g.groupby("B"):
        summary(tag, grp)
    for day, grp in g.groupby("day"):
        summary(day, grp)
        diagnostics(grp)
        for bit, part in grp.groupby("cue"):
            print(day, "cue", bit, "pre-rise / measured", int(part.pre.sum()),
                  part.pre.count(), "mean observed / C / F",
                  *(f"{part[col].mean():.5f}" for col in ["y", "C", "F"]),
                  "mean gain", f"{part.gain.mean():.7f}")
        for key in ["B", "hour"]:
            drops = []
            for val in grp[key].unique():
                kept = grp[grp[key] != val]
                drops.append(weights(kept) @ kept.gain)
            print(day, "drop", key, len(drops), "gain range",
                  f"{min(drops):.7f}", f"{max(drops):.7f}")
        summary(day + " no increase", grp[grp.flat])
        if day != TRAIN:
            summary(day + " before NS", grp[grp.early])
    summary("overall", g)
    rotate(g)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.table, (TRAIN, *TEST) if args.transfer else (TRAIN,))
    train = align(data, TRAIN, verbose=True)
    predict = fit(train)
    if args.transfer:
        g = predict(pd.concat([align(data, d, verbose=True) for d in TEST], ignore_index=True))
    else:
        g = predict(train)
    assert g.b.is_unique and g.a.is_unique
    breakdown(g)
    for shift in (-15, 15, "attachment"):
        for day in g.day.unique():
            alt = predict(align(data, day, shift))
            summary(f"{day} A shift {shift}, future ends {(alt.lag < 0).sum()}", alt)
    if args.details:
        for r in g.itertuples():
            print("trial", r.B, r.b, r.A, r.a, r.lag, r.cue, r.y,
                  *(f"{v:.9f}" for v in (r.own, r.C, r.u, r.F, r.gain)))


if __name__ == "__main__":
    main()
