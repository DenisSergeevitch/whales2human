"""T-1266. Can another whale's buzz predict stroke and depth changes ranking oppositely?"""

import argparse
import hashlib
import itertools
import runpy
import sys
import warnings
from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

base = runpy.run_path(str(Path(__file__).resolve().parents[1] / "repeated_buzz.py"))
Tag, fit, logistic, loss = (base[k] for k in ("Tag", "fit", "logistic", "loss"))
FILES = [
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
]
log = partial(print, file=sys.stderr)
STEP = np.log(1.25)
SHIFTS = (-15, 0, 15)


def read(folder, test):
    name, expected = FILES[test]
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check SHA-256 of {name}")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        data = rdata.read_rda(path)
    m = data["mtab"]
    m["use"] = data["fitBool_baseline"] if test else m.Session == "Baseline"
    fields = (["datetime", "depth_first", "fluken", "BUZZ_pres"] if test else
              ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"])
    groups = ({**base["TEST"], "19-248": ("248a", "248b")} if test else base["TRAIN"])
    tags = {}
    for group, names in groups.items():
        for suffix in names:
            g = m[m["ind" if test else "Tag_ID"] == f"sw{group[:2]}_{suffix}"]
            raw, z, s, x = g[fields].to_numpy(float, na_value=np.nan).T
            t = np.rint(raw * 10).astype(np.int64)
            assert len(t) > 5 and np.all(np.diff(t) == 600) and max(abs(raw*10-t)) < 1e-4
            mask = g.use.fillna(False).to_numpy(bool)
            if group in base["STOP"]:
                stop = datetime.fromisoformat(base["STOP"][group]).replace(tzinfo=UTC)
                mask &= raw <= stop.timestamp()
            assert np.nanmin(x) >= 0 and (not test or np.nanmax(x) <= 1)
            tags[suffix] = Tag(t, g.index.to_numpy(int), z, s, np.minimum(x, 1), mask)
            log("tag, first/last UTC table date, boundaries, in period", suffix,
                *(datetime.fromtimestamp(v, UTC).date() for v in raw[[0, -1]]), len(g), int(mask.sum()))
    return tags


def order(tag, i):
    """Signs of changes between the two minutes starting at i."""
    d = abs(np.diff(tag.depth[i:i+3]))
    s = tag.strokes[i:i+2]
    return int(np.sign(s[1]-s[0])), int(np.sign(d[1]-d[0]))


def event(signs):
    return int(signs[0] * signs[1] < 0)


def issue(a, j, b, i, lag):
    prior = event(order(b, i-2))
    h = b.history(i) + [prior]
    features = h + a.history(j, donor=True) + [abs(a.depth[j]-b.depth[i]), lag]
    # Last B boundary no later than the beginning of the cue minute.
    k = i - int(np.ceil((lag + 60) / 60))
    return features, int(a.buzz[j-1]), event(order(b, k-2)), prior


def prefix(tag, i):
    return replace(tag, depth=tag.depth[:i+1], strokes=tag.strokes[:i], buzz=tag.buzz[:i])


def windows(tags, groups, shift=0):
    rows = []
    for names in groups.values():
        group = names[-1][:3]
        screen = Counter()
        for an, bn in zip(names, names[1:] + names[:1]):
            a, b = tags[an], tags[bn]
            # Offset the second device once, not both senders in turn.
            times = a.time + (shift if an == names[1] else -shift)*10
            for i, t in enumerate(b.time):
                if not b.covered(i):
                    screen["B history/period"] += 1
                    continue
                if b.depth[i] < 100:
                    screen["shallow"] += 1
                    continue
                j = np.searchsorted(times, t-300, side="right") - 1
                if not a.covered(j) or t-times[j] >= 900:
                    screen["A clock/history"] += 1
                    continue
                lag = (t-times[j])/10
                assert 30 <= lag < 90
                features, x, pre, prior = issue(a, j, b, i, lag)
                assert issue(prefix(a, j), j, prefix(b, i), i, lag) == (features, x, pre, prior)
                if (i+2 >= len(b.time) or not b.use[i+1:i+3].all()
                        or not np.isfinite(b.depth[i+1:i+3]).all()
                        or not np.isfinite(b.strokes[i:i+2]).all()):
                    screen[f"follow-up X={x}"] += 1
                    continue
                signs = order(b, i)
                rows.append(dict(group=group, A=an, ar=a.row[j-1], B=bn, br=b.row[i],
                                 X=x, Y=event(signs), pre=pre, prior=prior, lag=lag,
                                 parity=i%2, hour=t//36000, stroke=signs[0], depth=signs[1],
                                 features=features))
                screen[f"kept X={x}"] += 1
        assert sum(screen.values()) == sum(len(tags[n].time) for n in names)
        log("screen", shift, group, sum(screen.values()), dict(screen))
    return pd.DataFrame(rows)


def score(df, models):
    h, c, q = models
    x = np.stack(df.pop("features"))
    df["q"] = logistic(q(x))
    z = c(x)
    for key, value in (("H", h(x[:, :11])), ("C", z), ("F", z + STEP*(df.X-df.q))):
        df[key] = logistic(value)
        df["loss_"+key] = loss(value, df.Y)
        df["miss_"+key] = ((df[key] >= .5) != df.Y).astype(int)
    df["gain"] = df.loss_C - df.loss_F
    df["slope"] = (df.C-df.Y)*(df.X-df.q)
    return df


def rotation(d, observed):
    rng = np.random.default_rng(319)
    draws = np.zeros(1999)
    mixed = movable = 0
    for _, g in d.groupby(["B", "hour"]):
        x, y, q, p = g[["X", "Y", "q", "C"]].to_numpy().T
        n = len(g)
        movable += n if n > 1 else 0
        mixed += n if np.ptp(x) else 0
        rotated = x[(np.arange(n)[None, :] - np.arange(n)[:, None]) % n]
        z = np.log(p / (1-p))
        saves = (loss(z, y) - loss(z + STEP*(rotated-q), y)).sum(axis=1)
        assert abs(saves[0] - g.gain.sum()) < 1e-10
        draws += rng.choice(saves, len(draws)) / (4 * (d.group == g.group.iloc[0]).sum())
    hits = int((draws >= observed - 1e-12).sum())
    log("rotations movable / mixed / mean / >= observed / tail",
          movable, mixed, draws.mean(), hits, (hits+1)/2000)
    return (hits+1)/2000


def clock_check(views):
    grids = []
    for group in views[0].group.unique():
        pieces = [d.loc[d.group == group].set_index(["B", "br"], verify_integrity=True)
                  for d in views.values()]
        idx = pieces[0].index.intersection(pieces[1].index).intersection(pieces[2].index)
        gains = []
        ref = pieces[1].loc[idx]
        for s, table in zip(SHIFTS, pieces):
            g = table.loc[idx]
            assert g.Y.equals(ref.Y)
            gains.append(g.gain.mean())
            log("clock / pair / shared / changed row,X,call / gain", s, group, len(g),
                  *(g[k].ne(ref[k]).sum() for k in ["ar", "X", "miss_F"]), gains[-1])
        grids.append(gains)
    scores = np.mean(list(itertools.product(*grids)), axis=1)
    log("81 clocks, min / max / positive", scores.min(), scores.max(), (scores > 0).sum())
    return scores.min()


def instruments(tags):
    """Same whale, not a fifth test pair. Retain even the off-mask minutes."""
    a, b = tags["248a"], tags["248b"]
    t, ia, ib = np.intersect1d(a.time, b.time, return_indices=True)
    assert (np.diff(t) == 600).all()
    counts, examples = Counter(), {}
    for k, (i, j) in enumerate(zip(ia[:-2], ib[:-2])):
        if not all(np.isfinite(g.depth[k:k+3]).all() and np.isfinite(g.strokes[k:k+2]).all()
                   for g, k in [(a, i), (b, j)]):
            counts["missing"] += 1
            continue
        if min(a.depth[i], b.depth[j]) < 100:
            counts["shallow"] += 1
            continue
        sa, da = order(a, i)
        sb, db = order(b, j)
        ya, yb = event((sa, da)), event((sb, db))
        counts[ya, yb] += 1
        counts["different stroke order"] += sa != sb
        counts["different depth order"] += da != db
        counts["swap strokes at a depth"] += ya != event((sb, da))
        counts["swap strokes at b depth"] += yb != event((sa, db))
        # Post-score checks for overlapping windows and ties.
        counts["grid", k % 2] += 1
        counts["disagree", k % 2] += ya != yb
        if sa and sb and da and db:
            counts["no ties"] += 1
            counts["disagree without ties"] += ya != yb
        if ya != yb:
            kind = ("both" if sa != sb and da != db else "strokes" if sa != sb else "depth")
            counts[kind] += 1
            examples.setdefault(kind, (int(a.row[i]), int(b.row[j]), sa, da, sb, db))
    log("248 shared boundaries / windows", len(t), len(t)-2, dict(counts))
    log("248 examples a,b rows and orders", examples)


def report(d, minimum):
    g = d.groupby("group")
    means = g[["loss_H", "loss_C", "loss_F", "gain", "slope"]].mean()
    avg = means.mean()
    log("counts and earlier behavior", d.groupby(["group", "X"])[["pre", "prior", "Y"]].sum(),
          d.groupby("X")[["pre", "prior", "Y"]].sum(), sep="\n")
    log("cases, events", len(d), d.Y.sum(), "lag", d.lag.min(), d.lag.max(),
          "ties stroke, depth, either", (d.stroke == 0).sum(), (d.depth == 0).sum(),
          ((d.stroke == 0) | (d.depth == 0)).sum())
    log("by direction", d.groupby("B").gain.agg(["size", "mean"]), sep="\n")
    log("misses", g[["miss_H", "miss_C", "miss_F"]].sum(), sep="\n")
    log("corrected / introduced", ((d.miss_F == 0) & (d.miss_C == 1)).sum(),
          ((d.miss_F == 1) & (d.miss_C == 0)).sum())
    log("mean by pair", means, "equal pairs", avg, sep="\n")
    if avg.gain <= 0:
        # Concave gain starts at zero. Beyond STEP it cannot be positive.
        log("upper bound on gain for any nonnegative weight", max(0, -STEP*avg.slope))
    gains = means.gain
    omit = (gains.sum()-gains)/3
    resamples = np.mean(list(itertools.product(gains, repeat=4)), axis=1)
    log("omit each", omit, "resamples", np.quantile(resamples, [.025, .975]))
    guards = []
    for label, sub in (("prior zero", d[d.prior == 0]), ("even", d[d.parity == 0]),
                       ("odd", d[d.parity == 1])):
        assert sub.group.nunique() == 4
        guards.append(sub.groupby("group").gain.mean().mean())
        log(label, len(sub), sub.Y.sum(), guards[-1])
    log("examples", d.loc[[d.gain.idxmin(), d.gain.idxmax()]].T)
    tail = rotation(d, avg.gain)
    if (len(means) < 4 or g.size().min() < 100 or g.Y.sum().min() < 20 or
            pd.crosstab(d.group, d.X).reindex(columns=[0, 1], fill_value=0).min().min() < 20):
        log("Inconclusive on support")
    elif avg.gain < .001 or avg.loss_H <= avg.loss_F or (gains > 0).sum() < 3:
        log("Retire the update")
    elif min(*guards, gains["241"], omit.min(), minimum) > 0 and tail <= .05:
        log("Candidate on reused deployments")
    else:
        log("Inconclusive on controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="emit 2019 cases as CSV on stdout")
    args = parser.parse_args()
    pd.set_option("display.precision", 10)
    train = windows(read(args.folder, False), base["TRAIN"])
    x = np.stack(train.features)
    models = fit(x[:, :11], train.Y.to_numpy()), fit(x, train.Y.to_numpy()), fit(x, train.X.to_numpy())
    log("training", train.groupby("group").Y.agg(["size", "sum"]))
    tags = read(args.folder, True)
    views = {s: score(windows(tags, base["TEST"], s), models) for s in SHIFTS}
    report(views[0], clock_check(views))
    instruments(tags)
    if args.details:
        views[0].to_csv(sys.stdout, index=False, float_format="%.14g", lineterminator="\n")


if __name__ == "__main__":
    main()
