"""T-1088. Does a fast opening predict movement toward the buzz depth?"""
import argparse
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

# Import only the checked-in T-280 reader when invoked with python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_opening import CLOCKS, SECOND, clock, history, inputs

MTAB = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
# Microseconds from start of deployment day, first vessel pass and first sonar.
CUT = {"199": (math.inf, math.inf), "182": (clock("22:18:00"), clock("24:54:00")),
       "186": (clock("28:12:00"), clock("32:32:00"))}
MIN = 60 * SECOND
OWN = 9


def minutes(path, days):
    if hashlib.sha256(path.read_bytes()).hexdigest() != MTAB:
        raise ValueError("Expected S148M Manuscript_mtab_etab.Rd")
    m = pyreadr.read_r(str(path), use_objects=["mtab"])["mtab"]
    m["row"] = np.arange(1, len(m) + 1)
    result = {}
    for d in days:
        prefix, origins, _ = CLOCKS[d]
        for letter, origin in zip("abc", origins):
            tag = prefix + letter
            g = m[m.Tag_ID == tag].sort_values("Start_UTC").copy()
            day = g.Start_UTC.iloc[0].normalize()
            g["us"] = ((g.Start_UTC - day).dt.total_seconds() * SECOND).round().astype("int64")
            assert (np.diff(g.us) == MIN).all()
            assert (g.us - (g.sfromtot * SECOND).round() == clock(origin)).all()
            result[tag] = list(g.itertuples())
    return result


def decision(t, depth, prior, aa, span, openings, shift):
    """No B follow-up or current-minute averages are accessible here."""
    if len(prior) < 3 or not math.isfinite(depth):
        return "history"
    if depth < 100:
        return "shallow"
    p, q, r = prior[-1], prior[-2], prior[-3]
    own = [depth, depth - p.depth_first, p.depth_first - q.depth_first,
           q.depth_first - r.depth_first, p.pitch_mean, p.fl_rate, p.RC_prop,
           p.nBUZZ, p.nBUZZ + q.nBUZZ + r.nBUZZ]
    if not np.isfinite(own).all():
        return "history"
    local = t - shift * SECOND
    events = [a for a in aa if 30 * SECOND <= local - a.end < 90 * SECOND]
    if not events:
        return "no_end"
    a = min(events, key=lambda b: (-b.end, b.key))
    if a.start < span[0] or a.end > span[1]:
        return "outside_A"
    o = openings.get(a.key)
    if o is None or o.end > local:
        return "opening"
    h = history(a, o)
    if h is None:
        return "A_history"
    gap = a.depth - depth
    if abs(gap) < 20:
        return "close"
    lag = (local - a.end) / SECOND
    sign = 1 if gap > 0 else -1
    x = own + [a.depth, gap, abs(gap), sign, a.speed, h[0], h[4], h[5], h[6], lag]
    return dict(A=a.key, bin=o.row, rate=o.rate, fine=o.fine, sign=sign,
                lag=lag, band=math.floor(a.depth / 250), x=x, start=a.start + shift * SECOND,
                repeat=own[1], ends=len(events))


def build(d, tags, marks, openings, shift=0):
    early, stop = CUT[d]
    group = sorted(tag for tag in tags if tag.startswith(CLOCKS[d][0]))
    rows, exclusions = [], Counter()
    for atag, btag in zip(group, group[1:] + group[:1]):
        aa, bb = marks[atag], tags[btag]
        times = [b.us for b in bb]
        span = tags[atag][0].us, tags[atag][-1].us + MIN
        for i, b in enumerate(bb):
            t = b.us
            if t + MIN > stop:
                exclusions["cut"] += 1
                continue
            c = decision(t, b.depth_first, bb[max(0, i-3):i], aa, span, openings, shift)
            if isinstance(c, str):
                exclusions[c] += 1
                continue
            # Re-evaluate on a prefix. A later mark cannot compete for a
            # bin that ended before t: T-280 requires start <= bin start.
            prefix = [a for a in aa if a.end + shift * SECOND <= t]
            available = {a.key: openings[a.key] for a in prefix if a.key in openings}
            assert c == decision(t, b.depth_first, bb[:i], prefix, span, available, shift)
            k = bisect_right(times, c["start"]) - 1
            pre = bb[k].depth_first - bb[k-1].depth_first if k > 0 else np.nan
            y = bb[i+1].depth_first - b.depth_first if i+1 < len(bb) else np.nan
            rows.append(dict(c, day=d, B=btag, row=b.row, t=t, early=t + MIN <= early,
                             hour=t // (60 * MIN), pre=pre, y=y, zero=0.))
    assert sum(len(tags[tag]) for tag in group) == len(rows) + sum(exclusions.values())
    print("inventory", d, shift, dict(exclusions), "issued", len(rows))
    return pd.DataFrame(rows)


def ridge(x, y):
    center, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    coef = np.linalg.solve(z.T @ z + 30 * np.eye(z.shape[1]), z.T @ (y - y.mean(0)))
    return lambda v: y.mean(0) + (v - center) / scale @ coef


def fit(train):
    g = train[np.isfinite(train.y)]
    if len(g) < 40:
        raise ValueError("Inconclusive: fewer than 40 fit cases")
    x = np.stack(g.x)
    own = ridge(x[:, :OWN], g.y.to_numpy())
    shared = ridge(x, g[["y", "rate"]].to_numpy())

    def predict(df):
        x = np.stack(df.x)
        base, expected = shared(x).T
        u = (df.rate - expected).clip(-10, 10)
        step = 0.5 * df.sign * u
        out = df.assign(own=own(x[:, :OWN]), context=base, u=u, step=step,
                        cue=base+step, reverse=base-step)
        missing = out[~np.isfinite(out.y)]
        print("missing by step sign", dict(Counter(np.sign(missing.step))))
        out = out[np.isfinite(out.y)].copy()
        out["gain"] = (out.y - out.context)**2 - (out.y - out.cue)**2
        return out.reset_index(drop=True)

    return predict


def weights(g):
    return (1 / (g.day.nunique() * g.groupby("day").B.transform("nunique")
                 * g.groupby("B").B.transform("size"))).to_numpy()


def report(label, g):
    if g.empty:
        print(label, "empty")
        return
    w = weights(g)
    e = g[["zero", "repeat", "own", "context", "cue", "reverse"]].to_numpy() - g.y.to_numpy()[:, None]
    losses = w @ (e**2)
    # Best possible scalar multiple of the planned step on this group.
    xy = w @ (g.step * (g.y - g.context))
    xx = w @ g.step**2
    beta = max(0., xy) / xx if xx else 0.
    print(label, len(g), "MSE", *(f"{v:.6f}" for v in losses),
          "gain%", round(100 * (1 - losses[4] / losses[3]), 5),
          "best_mult", round(beta, 5), "ceiling%", round(100 * beta * xy / losses[3], 5),
          "win/loss/tie", *(int((np.sign(g.gain) == k).sum()) for k in (1,-1,0)))


def details(g):
    for r in g.itertuples():
        print("case", r.B, r.row, r.A, r.bin, r.lag, r.sign, int(r.fine),
              *(f"{v:.10f}" for v in (r.pre, r.repeat, r.y, r.own, r.context, r.u, r.cue, r.gain)))

def challenge(g):
    # Roll only the clipped rate discrepancy, retaining each depth direction.
    w = weights(g)
    rng = np.random.default_rng(148)
    null = np.zeros(1999)
    movable = 0
    for _, a in g.groupby(["B", "band"]):
        a = a.sort_values("t")
        n = len(a)
        movable += n if a.u.nunique() > 1 else 0
        ix = np.arange(n) - rng.integers(n, size=(len(null), 1))
        step = .5 * a.sign.to_numpy() * a.u.to_numpy()[ix]
        null += (2 * (a.y-a.context).to_numpy() * step - step**2) @ w[a.index]
    print("rotation movable", movable, "observed", w @ g.gain, "quantiles",
          np.quantile(null, [.025, .5, .975]), "as good", (null >= w @ g.gain - 1e-10).sum())
    drop = []
    for _, part in g.groupby(["day", "hour"]):
        rest = g.drop(part.index)
        drop.append(weights(rest) @ rest.gain)
    if drop:
        print("hour omissions", len(drop), min(drop), max(drop))
    for label, mask in (("quality", g.fine), ("not_toward", g.sign * g.repeat <= 0),
                        ("early", g.early), ("single_end", g.ends == 1),
                        ("neither_toward", (g.sign * g.repeat <= 0) & (g.sign * g.pre <= 0))):
        report(label, g[mask])
    for (day, faster), a in g.groupby(["day", g.u > 0]):
        print("motion", day, "faster", faster, "n", len(a), "toward before/last/next",
              *[f"{(a.sign * v > 0).sum()}/{v.notna().sum()}" for v in (a.pre, a.repeat, a.y)])
    print("lead range end", g.lag.min(), g.lag.max(), "start",
          (g.t-g.start).min()/SECOND, (g.t-g.start).max()/SECOND)
    for d, a in g.groupby("day"):
        print("A marks in windows", d, a.ends.sum(), "single", (a.ends == 1).sum(),
              "zero-rate openings", (a.rate == 0).sum(), "quality", a.fine.sum())


def timing_check(g):
    """Post hoc, 97f69b9f. Each residual visits each slot once over all offsets."""
    for day, a in g.groupby("day"):
        gains = []
        for hour in a.hour.unique():
            keep = a[a.hour != hour]
            if keep.B.nunique() == 2:
                gains.append(weights(keep) @ keep.gain)
        print("check hours", day, len(gains), min(gains), max(gains))
        for tag, b in a.groupby("B"):
            total = 0.
            for _, band in b.groupby("band"):
                err = (band.y - band.context).to_numpy()[:, None]
                steps = .5 * band.sign.to_numpy()[:, None] * band.u.to_numpy()
                total += ((err - steps)**2).mean(axis=1).sum()
            print("check offsets", tag, total / len(b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    days = list(CLOCKS) if args.test else ["199"]
    tags = minutes(args.table, days)
    marks, openings = inputs(args.archive, days)
    print("MSE order: zero repeat own context cue reverse")
    for tag in tags:
        print("coverage", tag, len(tags[tag]), "minutes", len(marks[tag]), "buzzes",
              sum(b.key in openings for b in marks[tag]), "openings")
    train = build("199", tags, marks, openings)
    predict = fit(train)
    dev = predict(train)
    report("fit", dev)
    if args.details:
        print("case B row A bin lag sign fine pre repeat observed own context residual cue gain")
        details(dev)
    if not args.test:
        challenge(dev)
        return
    for shift in (0, -15, 15):
        test = pd.concat([build(d, tags, marks, openings, shift) for d in days[1:]])
        g = predict(test)
        for day, a in g.groupby("day"):
            report(day + "/" + str(shift), a)
            if not shift:
                print("support", day, a.B.value_counts().to_dict(),
                      "both signs", a.u.min() < 0 < a.u.max(), "unique A", a.A.nunique())
                for tag, b in a.groupby("B"):
                    report(tag, b)
        report("test/" + str(shift), g)
        if not shift:
            original = g.set_index("row")
            challenge(g)
            timing_check(g)
            if args.details:
                details(g)
        else:
            new = g.set_index("row")
            common = original.index.intersection(new.index)
            changed = common[original.loc[common].A != new.loc[common].A]
            flipped = common[original.loc[common].step * new.loc[common].step < 0]
            for name, ids in (("lost", original.index.difference(new.index)),
                              ("added", new.index.difference(original.index)),
                              ("swapped", changed), ("reversed", flipped)):
                print("shift", shift, name, len(ids), *(ids if args.details else []))


if __name__ == "__main__":
    main()
