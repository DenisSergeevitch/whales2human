"""T-1505. Forecast B's next stroke count with a fixed mean, variable spread."""

import argparse
import itertools
import runpy
import sys
from collections import Counter
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

source = runpy.run_path(str(Path(__file__).resolve().parents[1] / "stroke-depth-order/score.py"))
log = partial(print, file=sys.stderr)
FRACTION = .25


def features(a, j, b, i, lag):
    h = b.history(i) + [b.strokes[i-5:i].std()]
    c = h + a.history(j, donor=True) + [a.strokes[j-5:j].std(), abs(a.depth[j]-b.depth[i]), lag]
    return c, int(a.buzz[j-1])


def windows(tags, groups, shift=0):
    rows = []
    for names in groups.values():
        screen = Counter()
        group = names[0][:3]
        for an, bn in zip(names, names[1:] + names[:1]):
            a, b = tags[an], tags[bn]
            # Deciseconds. Shift only the second device in each test pair.
            times = a.time + 10 * shift * (1 if an == names[1] else -1)
            for i, t in enumerate(b.time):
                if not b.covered(i):
                    screen["B history/period"] += 1
                    continue
                if b.depth[i] < 100:
                    screen["shallow"] += 1
                    continue
                j = np.searchsorted(times, t - 300, side="right") - 1
                if not a.covered(j) or t - times[j] >= 900:
                    screen["A clock/history"] += 1
                    continue
                lag = (t - times[j]) / 10
                assert 30 <= lag < 90
                z, x = features(a, j, b, i, lag)
                prefix = source["prefix"]
                assert (z, x) == features(prefix(a, j), j, prefix(b, i), i, lag)
                if i+1 == len(b.time) or not b.use[i+1] or not np.isfinite(b.strokes[i]):
                    screen[f"lost X={x}"] += 1
                    continue
                k = np.searchsorted(b.time, times[j]-600, side="right") - 1
                assert i-3 <= k <= i-2
                steps = np.abs(np.diff(b.strokes[i-5:i+1]))
                rows.append(dict(group=group, A=an, ar=a.row[j-1], B=bn, br=b.row[i],
                                 hour=t//36000, lag=lag, X=x, Y=b.strokes[i],
                                 pre=steps[k-i+3], prior=steps[-2], change=steps[-1], z=z))
                screen[f"kept X={x}"] += 1
        assert sum(screen.values()) == sum(len(tags[n].time) for n in names)
        log("screen", shift, group, sum(screen.values()), dict(screen))
    return pd.DataFrame(rows)


def neighbors(train, test, n):
    # Stable sorting preserves the pre-sorted B row order for equal distances.
    x = np.stack(train.z)[:, :n]
    sd = x.std(axis=0)
    sd[sd == 0] = 1
    y = train.Y.to_numpy()
    for row in test.z:
        d = np.sum(((x - row[:n]) / sd)**2, axis=1)
        yield np.sort(y[np.argsort(d, kind="stable")[:40]])


def losses(sample, observed):
    """CRPS at fraction f = base - linear*f + square*f**2."""
    step = np.minimum(2, sample)
    wide = np.sort(np.r_[sample - step, sample + step])
    assert sample[0] >= 0 and np.isclose(wide.mean(), sample.mean())
    edges = np.unique(np.r_[sample, wide, observed])
    width = np.diff(edges)
    p = sample.searchsorted(edges[:-1], side="right") / len(sample)
    delta = wide.searchsorted(edges[:-1], side="right") / len(wide) - p
    err = p - (edges[:-1] >= observed)
    return width @ err**2, -2 * (width @ (err * delta)), width @ delta**2


def score(train, d):
    stats = []
    for h, c, y in zip(neighbors(train, d, 11), neighbors(train, d, 23), d.Y, strict=True):
        base, linear, square = losses(c, y)
        stats.append((losses(h, y)[0], base, linear, square, c.mean(), c[3], c[35]))
    d[["H", "C", "linear", "square", "mean", "low", "high"]] = stats
    d.drop(columns="z", inplace=True)
    d["miss"] = ((d.Y < d.low) | (d.Y > d.high)).astype(int)
    d["saving"] = FRACTION*d.linear - FRACTION**2*d.square
    d["always"] = d.C - d.saving
    d["gain"] = d.X * d.saving
    d["F"] = d.C - d.gain
    return d


def ceiling(d):
    """Maximize concave gains. A violated order constraint forces a common optimum."""
    w = 1 / (d.group.nunique() * d.groupby("group").X.transform("size"))
    coefs = d[["linear", "square"]].mul(w, axis=0).groupby(d.X).sum()
    a, b = coefs.linear.to_numpy(), coefs.square.to_numpy()

    def optimum(x, y):
        return np.clip(x/(2*y), 0, 1) if y > 0 else 0.

    def gain(f):
        return np.sum(f*(a-b*f))

    common = optimum(a.sum(), b.sum())
    separate = [optimum(x, y) for x, y in zip(a, b)]
    ordered = np.array(separate if separate[0] <= separate[1] else [common]*2)
    log("by X", coefs, "unrestricted fractions", separate, "common", common, gain(common),
        "ordered", ordered, gain(ordered), "increment", gain(ordered)-gain(common))


def rotations(d, observed, *, contiguous=False):
    rng = np.random.default_rng(271)
    draws = np.zeros(1999)
    mixed = 0
    sizes = d.groupby("group").size()
    if contiguous:
        # B row numbers advance by one per minute on these verified tracks.
        d = d.sort_values(["B", "br"])
        gaps = d.groupby(["B", "hour"]).br.diff().ne(1)
        blocks = d.groupby(gaps.cumsum())
    else:
        blocks = d.groupby(["B", "hour"])
    for _, g in blocks:
        x = g.X.to_numpy()
        mixed += len(x) if np.ptp(x) else 0
        values = [np.roll(x, k) @ g.saving.to_numpy() for k in range(len(x))]
        draws += rng.choice(values, len(draws)) / (len(sizes)*sizes[g.group.iloc[0]])
    hits = (draws >= observed - 1e-12).sum()
    log("post hoc contiguous" if contiguous else "primary hourly", len(blocks), "blocks")
    log("mixed minutes / rotations mean / >= observed / tail", mixed, draws.mean(), hits, (hits+1)/2000)
    return (hits+1)/2000


def clocks(views):
    frames = {s: d.set_index(["B", "br"], verify_integrity=True) for s, d in views.items()}
    idx = frames[0].index.intersection(frames[-15].index).intersection(frames[15].index)
    ref = frames[0].loc[idx]
    examples = [frames[0].gain.idxmin(), frames[0].gain.idxmax()]
    grid = {}
    for shift, frame in frames.items():
        g = frame.loc[idx]
        assert ref.Y.equals(g.Y)
        # Integer counts and 40 neighbours give CDF steps in units of 1/320
        # after the quarter spread. One score unit is (1/320)**2 strokes.
        units = (g.gain * 320**2).round()
        np.testing.assert_allclose(g.gain, units / 320**2, atol=1e-12, rtol=0)
        flipped = (ref.gain * 320**2).round() * units < 0
        changed = g[["ar", "X", "miss"]].ne(ref[["ar", "X", "miss"]])
        log("clock / common / changed cue row, flag, miss / strict reversals",
            shift, len(g), *changed.sum(), flipped.sum())
        if shift:
            show = examples.copy()
            if flipped.any():
                show.append((g.gain - ref.gain).abs()[flipped].idxmax())
            show.extend(g.index[(g.X == 1) & (units == 0)])
            cols = ["A", "ar", "X", "lag", "Y", "C", "F", "gain"]
            table = pd.concat({"nominal": ref.loc[show, cols], "shifted": g.loc[show, cols]})
            log("published examples, largest strict reversal and marked ties at", shift,
                table.to_string(float_format="%.10f"), sep="\n")
        means = g.groupby("group")[["gain", "F", "H", "always"]].mean()
        changes = changed.assign(reversals=flipped).groupby(g.group)
        counts = changes.sum().assign(common=changes.size())
        log("clock", shift, "by pair", counts.join(means).to_string(), sep="\n")
        for pair, row in means.iterrows():
            grid.setdefault(pair, []).append(row.to_numpy())
    # Choose one offset per pair, with the same B minutes at each offset.
    totals = np.mean(list(itertools.product(*grid.values())), axis=1)
    gain, f, h, always = totals.T
    log("clock gains min / max / positive", gain.min(), gain.max(), (gain > 0).sum())
    log("clock combinations / F beats H / F beats always", len(gain), (f < h).sum(), (f < always).sum())
    return gain.min()


def instruments(tags):
    a, b = tags["248a"], tags["248b"]
    times, i, j = np.intersect1d(a.time, b.time, return_indices=True)
    assert (np.diff(times) == 600).all()
    i, j = i[:-1], j[:-1]
    depth = (a.depth[i] >= 100) & (b.depth[j] >= 100)
    gap = abs(a.strokes[i] - b.strokes[j])
    valid = depth & np.isfinite(gap)
    big = np.flatnonzero(valid & (gap >= 2))
    log("248 aligned / deep / valid / differ by >=2", len(i), depth.sum(), valid.sum(), len(big))
    if len(big):
        k = big[0]
        log("248 example, rows / counts", a.row[i[k]], b.row[j[k]], a.strokes[i[k]], b.strokes[j[k]])


def report(d, clock_min):
    g = d.groupby("group")
    means = g[["H", "C", "F", "always", "gain"]].mean()
    avg = means.mean()
    log("minutes / lag range", len(d), d.lag.min(), d.lag.max())
    log(g.X.agg(["size", "sum"]), "misses", g.miss.sum(), means, "equal pairs", avg, sep="\n")
    log("by B", d.groupby("B").gain.agg(["size", "mean"]), sep="\n")
    log("by X", d.groupby("X")[["pre", "prior", "change", "Y", "miss", "saving"]].mean().to_string(),
        d.groupby("X").miss.sum(), sep="\n")
    log("help / tie / harm", *(int((np.sign(d.gain) == s).sum()) for s in (1, 0, -1)))
    log("examples", d.loc[[d.gain.idxmin(), d.gain.idxmax()]].T, sep="\n")
    counts = pd.crosstab(d.group, d.X).reindex(columns=[0, 1], fill_value=0)
    if len(means) < 4 or g.size().min() < 100 or counts.min().min() < 20:
        log("Inconclusive on support")
        return
    gains = means.gain
    omit = (gains.sum() - gains)/3
    resamples = np.mean(list(itertools.product(gains, repeat=4)), axis=1)
    log("omit each", omit, "resamples", np.quantile(resamples, [.025, .975]))
    stable = d[d.prior <= 1]
    restricted = stable.groupby("group").gain.mean().reindex(gains.index)
    log("prior <=1", len(stable), restricted, restricted.mean(skipna=False))
    tail = rotations(d, avg.gain)
    ceiling(d)
    # Post-score diagnostic. A common calibration error could hide a difference
    # in 241, the pair with the strongest evidence for sustained proximity.
    for group, pair in g:
        log("within-pair hindsight check", group)
        ceiling(pair)
    if avg.gain < .002 or avg.F >= min(avg.H, avg.always) or (gains > 0).sum() < 3:
        log("Retire the forecast")
    elif (min(clock_min, gains["241"], omit.min()) > 0
          and restricted.mean(skipna=False) > 0 and tail <= .05):
        log("Candidate on reused recordings")
    else:
        log("Inconclusive on controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="print nominal test cases as CSV")
    args = parser.parse_args()
    pd.set_option("display.precision", 10)
    train = windows(source["read"](args.folder, False), source["base"]["TRAIN"]).sort_values("br")
    assert train.br.is_unique and len(train) >= 40 and len(train.z.iloc[0]) == 23
    log("training", len(train))
    tags = source["read"](args.folder, True)
    views = {s: score(train, windows(tags, source["base"]["TEST"], s)) for s in (-15, 0, 15)}
    report(views[0], clocks(views))
    assert all((np.diff(tags[b].row) == 1).all() for b in views[0].B.unique())
    rotations(views[0], views[0].groupby("group").gain.mean().mean(), contiguous=True)
    instruments(tags)
    if args.details:
        views[0].to_csv(sys.stdout, index=False, float_format="%.14g", lineterminator="\n")


if __name__ == "__main__":
    main()
