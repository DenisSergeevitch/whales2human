"""T-1230. Does A's feeding buzz add to B's running estimate of activity?"""

import argparse
import itertools
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

placement = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-placement/score.py"))
parent = placement["parent"]
logistic = parent["logistic"]
OFFSETS = np.log([.25, .5, 1., 2., 4.])
MODELS = ["H", "D", "running_H", "running_D", "running_C", "running_F"]
SHIFTS = (-15, 0, 15)
DRAWS = 1999


def running(logits, y):
    """One stretch. Issue probabilities, then update each model separately."""
    weights = np.full((logits.shape[1], len(OFFSETS)), 1 / len(OFFSETS))
    out = np.empty_like(logits)
    for i, row in enumerate(logits):
        p = logistic(row[:, None] + OFFSETS)
        out[i] = (weights * p).sum(axis=1)
        weights *= p if y[i] else 1 - p
        weights /= weights.sum(axis=1, keepdims=True)
    return out


def rotated_loss(h, update, y, rng):
    """Evaluate all circular cuts once. Draw a cut independently per stretch."""
    n = len(y)
    cuts = np.array([np.roll(update, k) for k in range(n)])
    prob = running(h[:, None] + cuts.T, y)
    loss = -np.log(np.where(y[:, None], prob, 1-prob)).sum(axis=0)
    return loss[0], rng.choice(loss, DRAWS)


def forecast(train, tags, names, shift, rng):
    # Here shift moves A forward in either direction. Combine opposite
    # signs for one relative device offset only after scoring each series.
    data, (first, pre) = placement["sample"](tags, names, shift)
    feat = np.array([v[0] for v in data.values()])
    x, y, ar = np.array([v[1:] for v in data.values()]).T
    fit = parent["fit"]
    h = fit(train, data, 8, 2)
    c = fit(train, data, 17, 2)
    q = logistic(fit(train, data, 17, 1))
    update = np.log(1.5) * (x - q)
    logits = np.column_stack([h, h + update, c, c + update])
    adaptive = np.empty_like(logits)
    null_loss = np.zeros(DRAWS)
    for rows in placement["blocks"](first[:, None]):
        z, obs = logits[rows], y[rows]
        adaptive[rows] = running(z, obs)
        if shift == 0:
            # Flip the current and every later B outcome at each decision.
            for i in range(len(rows)):
                changed = np.r_[obs[:i], 1-obs[i:]]
                assert np.array_equal(running(z, changed)[i], adaptive[rows[i]])
            actual, draws = rotated_loss(h[rows], update[rows], obs, rng)
            null_loss += draws
            p = adaptive[rows, 1]
            np.testing.assert_allclose(actual, -np.log(np.where(obs, p, 1-p)).sum())

    d = pd.DataFrame(list(data), columns=["B", "br", "A"])
    d["ar"], d["first"], d["lag"] = ar, first, feat[:, -1]
    d["X"], d["pre"], d["last"] = x, pre, feat[:, 5].astype(int)
    d["two_zeros"] = feat[:, 5:7].sum(axis=1) == 0
    d["Y"], d["q"] = y, q
    probs = np.column_stack([logistic(logits[:, :2]), adaptive])
    d[MODELS] = probs
    d[["miss_" + m for m in MODELS]] = ((probs >= .5) != y[:, None]).astype(int)
    errors = -np.log(np.where(y[:, None], probs, 1-probs))
    d["gain"] = errors[:, 2] - errors[:, 3]
    return d, errors.mean(axis=0), errors[:, 2].mean() - null_loss / len(d)


def clock_check(views, second):
    # The second tag moves forward by s relative to the first. When
    # B is the second tag, A's effective shift is -s.
    by_clock = {}
    for s in SHIFTS:
        parts = [views[s].loc[views[s].A == second], views[-s].loc[views[-s].A != second]]
        by_clock[s] = pd.concat(parts).set_index(["B", "br"], verify_integrity=True)
    base = by_clock[0]
    common = base.index.intersection(by_clock[-15].index).intersection(by_clock[15].index)
    gains = []
    for s, view in by_clock.items():
        matched = base.index.intersection(view.index)
        changed = (base.loc[matched, ["ar", "X", "miss_running_D"]] !=
                   view.loc[matched, ["ar", "X", "miss_running_D"]]).sum()
        gains.append(view.loc[common, "gain"].mean())
        print("second tag / shift / common / gain / dropped / added / changed row,X,decision",
              second, s, len(common), gains[-1], len(base)-len(matched),
              len(view)-len(matched), *changed)
    return gains


def summarize(group, d, mean):
    print("pair", group, "n / starts / stretches / lag range", len(d), d.Y.sum(),
          d["first"].nunique(), d.lag.min(), d.lag.max())
    print("loss", mean, "misses", *d[["miss_" + m for m in MODELS]].sum())
    print(d.groupby("X").agg(n=("Y", "size"), pre=("pre", "sum"), last=("last", "sum"),
                             starts=("Y", "sum"), gain=("gain", "mean")))
    print(d.groupby("B").gain.agg(["size", "mean"]))
    quiet = d.loc[d.two_zeros]
    print("after two zeros", len(quiet), quiet.Y.sum(), quiet.gain.mean())
    for j in (d.gain.idxmin(), d.gain.idxmax()):
        print("example", *d.loc[j, ["A", "ar", "B", "br", "first", "X", "Y", "q",
                                  "running_H", "running_D", "gain"]])
    return len(d) >= 100 and min(d.X.sum(), len(d)-d.X.sum()) >= 20, quiet.gain.mean()


def main(folder, details):
    tags = parent["source"]["read"](folder, False)
    train = {k: v for names in parent["EARLY"].values()
             for k, v in parent["trials"](tags, names, 300).items()}
    print("training rows / distinct B minutes", len(train), len({k[:2] for k in train}))
    print("model order", *MODELS)
    rng = np.random.default_rng(417)
    losses, null, clocks, supported, quiet, tables = [], [], [], [], [], []
    for group, names in parent["LATE"].items():
        d, mean, draws = forecast(train, tags, names, 0, rng)
        ok, gain = summarize(group, d, mean)
        supported.append(ok)
        quiet.append(gain)
        losses.append(mean)
        null.append(draws)
        tables.append(d.assign(pair=group))
        views = {s: forecast(train, tags, names, s, rng)[0] for s in (-15, 15)}
        clocks.append(clock_check({0: d, **views}, names[1]))
    rows = pd.concat(tables, ignore_index=True)
    if details:
        print(rows.to_csv(index=False, float_format="%.12f", lineterminator="\n"), end="")
    print("pooled", rows.groupby("X")[["pre", "last", "Y"]].sum(),
          "misses", *rows[["miss_" + m for m in MODELS]].sum())
    print("fixed / introduced", ((rows.miss_running_H == 1) & (rows.miss_running_D == 0)).sum(),
          ((rows.miss_running_H == 0) & (rows.miss_running_D == 1)).sum())
    scores = np.array(losses)
    avg = scores.mean(axis=0)
    gains = scores[:, 2] - scores[:, 3]
    saved = gains.mean()
    omitted = (gains.sum() - gains) / 3
    boot = np.mean(list(itertools.product(gains, repeat=4)), axis=1)
    shifts = np.mean(list(itertools.product(*clocks)), axis=1)
    rotated = np.mean(null, axis=0)
    tail = (1 + np.count_nonzero(rotated >= saved - 1e-12)) / (1 + DRAWS)
    print("equal pairs", avg, "gains", gains, "mean", saved)
    print("omit each", omitted, "resamples", np.quantile(boot, [.025, .975]))
    print("two zeros", np.mean(quiet), "rotation mean / tail", rotated.mean(), tail)
    print("81 clocks min/max, positive, >=.001", shifts.min(), shifts.max(),
          (shifts > 0).sum(), (shifts >= .001).sum())
    if not all(supported):
        print("Inconclusive on coverage")
    elif saved < .001:
        print("Retire at the planned minimum")
    elif ((gains > 0).sum() >= 3 and gains[0] > 0 and min(omitted) > 0
          and np.mean(quiet) > 0 and avg[3] < min(avg[0], avg[4])
          and shifts.min() > 0 and tail <= .05):
        print("Candidate on reused pairs")
    else:
        print("Inconclusive on controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="print all nominal forecasts")
    args = parser.parse_args()
    np.set_printoptions(precision=9)
    main(args.folder, args.details)
