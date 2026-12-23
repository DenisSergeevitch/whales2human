"""T-515 / #1154. Transfer the joint stroke and depth forecast to S148M."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from effort_shift import block, shift, update
from repeated_buzz import Tag, load, TEST as FIT, TRAIN as CHECK


def prefix(tag, i):
    """Remove future rows and all minute totals starting at the boundary."""
    return Tag(tag.time[:i+1], tag.row[:i+1], tag.depth[:i+1],
               tag.strokes[:i], tag.buzz[:i], tag.use[:i+1])


def issue(a, b, i, offset):
    if not b.covered(i):
        return "B history/period"
    step = b.depth[i] - b.depth[i-1]
    if b.depth[i] < 100 or abs(step) < 10:
        return "B depth/step"
    j = a.time.searchsorted(b.time[i] - 60 - offset, side="right") - 1
    if not a.covered(j) or b.time[i] - a.time[j] - offset >= 120:
        return "A alignment/history"
    if not a.buzz[j-2]:
        return "no anchor"
    before = block(b, i-2)
    prior = shift(block(b, i-4), before)
    gap = a.depth[j] - b.depth[i]
    features = (b.history(i) + a.history(j, donor=True) +
                [abs(gap), float(gap * step > 0), *before, prior])
    return j, int(a.buzz[j-1]), features


def pre_anchor(a, b, j, offset):
    k = b.time.searchsorted(a.time[j-2] + offset, side="right") - 1
    if (k < 4 or not b.use[k-4:k+1].all() or not np.isfinite(b.depth[k-4:k+1]).all()
            or not np.isfinite(b.strokes[k-4:k]).all()):
        return np.nan
    return shift(block(b, k-4), block(b, k-2))


def select(tags, groups, offset=0):
    rows = []
    for group, names in groups.items():
        count = Counter()
        for src, dst in zip(names, names[1:] + names[:1]):
            a, b = tags[src], tags[dst]
            for i, t in enumerate(b.time):
                decision = issue(a, b, i, offset)
                if isinstance(decision, str):
                    count[decision] += 1
                    continue
                j, x, features = decision
                assert issue(prefix(a, j), prefix(b, i), i, offset) == decision
                if (i+2 >= len(b.time) or not b.use[i+1:i+3].all()
                        or not np.isfinite(b.depth[i+1:i+3]).all()
                        or not np.isfinite(b.strokes[i:i+2]).all()):
                    count[f"lost x={x}"] += 1
                    continue
                after = block(b, i)
                y = shift(features[-3:-1], after)
                count["scored"] += 1
                rows.append(dict(group=group, A=src, B=dst, ar=a.row[j-1], br=b.row[i],
                                 lag=round(t-a.time[j]-offset, 3), x=x, y=y, prior=features[-1],
                                 pre=pre_anchor(a, b, j, offset), ds=after[0]-features[-3],
                                 dz=after[1]-features[-2], features=features))
        print(group, sum(count.values()), dict(count))
    return pd.DataFrame(rows)


def forecast(train, test, w):
    d = test.copy()
    known, targets = np.stack(train.features), np.stack(d.pop("features"))
    # B's first ten features and last three block summaries, or all 24.
    history = [*range(10), -3, -2, -1]
    for cols, fields in [(history, ["y"]), (slice(None), ["y", "x"])]:
        a, b = known[:, cols], targets[:, cols]
        mu, sd = a.mean(axis=0), a.std(axis=0)
        sd[sd == 0] = 1
        z = (a - mu) / sd
        neighbors = [np.argsort(((z - row)**2).sum(axis=1), kind="stable")[:40]
                     for row in (b - mu) / sd]
        values = train[fields].to_numpy()[neighbors].mean(axis=1)
        d[["H"] if len(fields) == 1 else ["C", "q"]] = values
    d["F"] = np.clip(d.C + w * (d.x - d.q), 0, 1)
    d["old"] = update(d.C, d.x)
    d["gain"] = (d.C - d.y)**2 - (d.F - d.y)**2
    return d


def losses(d):
    return d[["H", "C", "F", "old"]].sub(d.y, axis=0).pow(2).groupby(d.group).mean()


def ceiling(d):
    """Between clipping points, Brier loss is quadratic on the active rows."""
    c, r, y = d.C.to_numpy(), (d.x-d.q).to_numpy(), d.y.to_numpy()
    mass = 1 / (d.group.nunique() * d.groupby("group").y.transform("size").to_numpy())
    cut = np.divide((r > 0).astype(float) - c, r, out=np.ones(len(c)), where=r != 0)
    knots = np.unique(np.clip(np.r_[0., cut, 1.], 0, 1))
    candidates = list(knots)
    for lo, hi in zip(knots, knots[1:]):
        active = mass * (cut > lo)
        if active @ (r*r) > 0:
            candidates.append(np.clip((active @ (r*(y-c))) / (active @ (r*r)), lo, hi))
    return max((mass @ ((c-y)**2 - (np.clip(c+w*r, 0, 1)-y)**2), w) for w in candidates)


def rotations(d, w):
    rng = np.random.default_rng(515)
    null = np.zeros(1999)
    for _, part in d.groupby(["A", "B"], sort=True):
        n = len(part)
        idx = (np.arange(n) - rng.integers(n, size=(len(null), 1))) % n
        x = part.x.to_numpy()[idx]
        c, q, y = part[["C", "q", "y"]].to_numpy().T
        f = np.clip(c + w*(x-q), 0, 1)
        size = (d.group == part.group.iloc[0]).sum()
        null += ((c-y)**2 - (f-y)**2).sum(axis=1) / (size*d.group.nunique())
    observed = d.groupby("group").gain.mean().mean()
    hits = np.count_nonzero(null >= observed - 1e-12)
    print("rotation hits, add-one tail, 95th", hits, (1+hits)/2000, np.quantile(null, .95))
    return observed > np.quantile(null, .95)


def compare(d, alt, show_changes):
    joint = d.merge(alt, on=["group", "B", "br"], validate="one_to_one")
    gains = alt.groupby("group").gain.mean()
    print("n, lost, added, changed A rows, changed X", len(alt), len(d)-len(joint),
          len(alt)-len(joint), (joint.ar_x != joint.ar_y).sum(), (joint.x_x != joint.x_y).sum())
    print("gains", gains.to_dict(), "mean", gains.mean())
    if show_changes:
        fields = ["group", "B", "br", "A", "ar", "x", "F"]
        audit = d[fields].merge(alt[fields], how="outer", on=fields[:3], suffixes=("", "_alt"))
        print(audit[audit.ar != audit.ar_alt].to_string(index=False))
    return len(gains) == 3 and gains.mean() > 0


def run(folder, show_changes):
    train = select(load(folder, True), FIT)
    rates = train.groupby(["group", "x"]).y.agg(["sum", "size", "mean"])
    print("fit", rates)
    p = rates["mean"].unstack()
    w = (p[1]-p[0]).mean()
    print("2019 weight", w)
    tags = load(folder, False)
    d = forecast(train, select(tags, CHECK), w)
    print("test, lag range", d.lag.min(), d.lag.max())
    for key in [["group", "x"], ["x"]]:
        print(d.groupby(key)[["y", "prior", "pre"]].agg(["sum", "count", "mean"]).to_string())
    scores = losses(d)
    gain = scores.C-scores.F
    print(scores.assign(gain=gain).to_string(float_format="%.9f"), "\nmeans", scores.mean().to_dict())
    print("improved/tied/worse", (d.gain > 0).sum(), (d.gain == 0).sum(), (d.gain < 0).sum())
    print("errors at .5", {k: ((d[k] >= .5) != d.y).sum() for k in ["H", "C", "F", "old"]})
    print("best possible saving, weight", ceiling(d))
    print("extreme updates after repeat")
    print(d[d.x == 1].sort_values("gain").iloc[[0, -1]].to_string(index=False))
    g = d.groupby("group")
    if len(g) != 3 or g.size().min() < 20 or g.x.nunique().min() < 2 or g.y.sum().min() < 1:
        print("inconclusive: sparse groups")
        return d
    omit = (gain.sum()-gain)/2
    print("omit", omit.to_dict(), "resamples", np.quantile(
        np.mean(list(product(gain, repeat=3)), axis=1), [.025, .975]))
    earlier = d[d.prior == 0]
    clean = earlier.groupby("group").gain.mean()
    print("no prior", len(earlier), clean.to_dict(), clean.mean())
    guards = [omit.min() > 0, len(clean) == 3 and clean.mean() > 0, rotations(d, w)]
    reverse = {**CHECK, "05-199": ("199a", "199c", "199b")}
    for offset, groups in [(-20, CHECK), (20, CHECK), (0, reverse)]:
        print("A shift", offset, "trio", groups["05-199"])
        alternate = forecast(train, select(tags, groups, offset), w)
        guards.append(compare(d, alternate, show_changes))
    if min(gain.mean(), (scores.H-scores.F).mean()) < .001 or (gain > 0).sum() < 2:
        print("retire")
    else:
        print("candidate" if all(guards) else "inconclusive")
    return d


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", action="store_true", help="CSV on stdout, summary on stderr")
    parser.add_argument("--changes", action="store_true", help="list altered pairings in each sensitivity check")
    args = parser.parse_args()
    with redirect_stdout(sys.stderr if args.cases else sys.stdout):
        result = run(args.folder, args.changes)
    if args.cases:
        result.to_csv(sys.stdout, index=False, float_format="%.15g", lineterminator="\n")
