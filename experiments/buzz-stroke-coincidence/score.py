import itertools
import runpy
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd


swap = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-dive-swap/score.py"))
source = swap["source"]
complete = swap["parent"]["complete"]
features = swap["placement"]["forecast_inputs"]
cells = ["00", "01", "10", "11"]
sign = np.array([1, -1, -1, 1])


def outcome(b, i):
    return 2*int(b.mark[i]) + int(b.stroke[i] - b.stroke[i-1] >= 2)


def decision(a, b, j, i, shift, fit):
    f, x = features(b, a, i, j, shift)
    rise = b.stroke[i-1] - b.stroke[i-2]
    match = None if fit else swap["substitute"](a, j)
    return (rise, *f), x, match


def sample(tags, members, offset=0, fit=False):
    screen, rows, design = Counter(), [], []
    directions = list(itertools.permutations(members, 2))
    if len(members) == 3:
        directions = list(zip(members, members[1:]+members[:1]))
    for sender, receiver in directions:
        a, b = tags[sender], tags[receiver]
        shift = offset if sender == members[0] else -offset
        guard = 300 + 10*shift
        for i, t in enumerate(b.t):
            j = a.before(t, guard)
            if not complete(b, i) or not np.isfinite(b.z[i]):
                screen["B history"] += 1
            elif b.z[i] < 20:
                screen["B shallow"] += 1
            elif not complete(a, j+1) or t - a.t[j] >= guard + 1200:
                screen["A history"] += 1
            elif a.z[j] < 20:
                screen["A shallow"] += 1
            else:
                f, x, match = decision(a, b, j, i, shift, fit)
                past_a = replace(a, mark=a.mark[:j+1], stroke=a.stroke[:j+1])
                past_b = replace(b, mark=b.mark[:i], stroke=b.stroke[:i])
                assert (f, x, match) == decision(past_a, past_b, j, i, shift, fit)
                if not fit and (match is None or match[1] > 1):
                    screen["no match" if match is None else "distant", x] += 1
                    continue
                if not b.base[i] or not np.isfinite([b.mark[i], b.stroke[i]]).all():
                    screen["off mask" if not b.base[i] else "missing", x] += 1
                    continue
                row = dict(A=sender, B=receiver, cue=a.row[j], target=b.row[i],
                           offset=offset, X=x, Y=outcome(b, i), lag=f[-1])
                if not fit:
                    k, distance, run = match
                    h = b.before(a.t[j] + 10*shift, 0)
                    assert i-4 <= h < i and k < run < j
                    row.update(earlier=a.row[k], Z=int(a.mark[k]), distance=distance,
                               run=run, before=outcome(b, h), rising=f[0] >= 2)
                rows.append(row)
                design.append(f)
    assert sum(screen.values()) + len(rows) == sum(len(tags[b].t) for _, b in directions)
    print("screen", members, offset, dict(screen), "kept", len(rows))
    return pd.DataFrame(rows), np.array(design)


def nearest(train, test, labels):
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    forecasts = []
    for query in test:
        distance = np.sum(((train-query)/scale)**2, axis=1)
        ids = np.argsort(distance, kind="stable")[:40]
        forecasts.append((1 + np.bincount(labels[ids], minlength=4))/44)
    return np.array(forecasts)


def forecast(frame, design, train, labels):
    h = nearest(train[:, :9], design[:, :9], labels)
    c = nearest(train, design, labels)
    y = np.eye(4)[frame.Y]
    step = (frame.X-frame.Z).to_numpy() * c.min(axis=1)
    change = np.outer(step, sign)
    frame["linear"] = 2*np.sum((y-c)*change, axis=1)
    frame["penalty"] = np.sum(change**2, axis=1)
    for model, p in zip("HCFR", (h, c, c+.25*change, c-.25*change)):
        frame[[model+s for s in cells]] = p
        frame[model] = np.sum((y-p)**2, axis=1)
        frame["miss"+model] = p.argmax(axis=1) != frame.Y
        if model in "FR":
            np.testing.assert_allclose(p[:, 2:].sum(axis=1), c[:, 2:].sum(axis=1))
            np.testing.assert_allclose(p[:, 1::2].sum(axis=1), c[:, 1::2].sum(axis=1))
    frame["gain"] = frame.C - frame.F
    np.testing.assert_allclose(frame.gain, .25*frame.linear - .25**2*frame.penalty, atol=1e-14)
    return frame


def rotate(df, rng):
    total = np.zeros(1999)
    diff = df[df.X != df.Z]
    for _, run in diff.groupby(["A", "run"]):
        direction = (run.X-run.Z).to_numpy()
        slope = run.linear.to_numpy()*direction
        gains = [.25*(slope @ np.roll(direction, k)) - .25**2*run.penalty.sum()
                 for k in range(len(run))]
        total += rng.choice(gains, size=len(total))
    return total / len(df)


def clock(arms):
    common = sorted(set.intersection(*(set(df.target) for df in arms)))
    minus, zero, plus = [df.set_index("target").loc[common] for df in arms]
    print("clock", len(common), [arm.gain.mean() for arm in (minus, zero, plus)])
    cols = ["F"+s for s in cells]
    for arm in (minus, plus):
        print("changed cue/match/sign/choice/reversed gain",
              (arm.cue != zero.cue).sum(), (arm.earlier != zero.earlier).sum(),
              (arm.X-arm.Z != zero.X-zero.Z).sum(),
              (arm[cols].idxmax(axis=1) != zero[cols].idxmax(axis=1)).sum(),
              (arm.gain*zero.gain < 0).sum())
    return [arm.gain.mean() for arm in (minus, zero, plus)]


def report(frames, clocks, null):
    df = pd.concat(frames, ignore_index=True)
    stats = df.groupby("group")[["H", "C", "F", "R", "gain", "linear", "penalty"]].mean()
    mean = stats.mean()
    print("per deployment", stats.to_string(float_format=lambda x: f"{x:.8f}"))
    print("equal groups", mean.to_dict())
    print("misses", df.groupby("group")[["miss"+m for m in "HCFR"]].sum())
    print("counts", pd.crosstab([df.group, df.X, df.Z], df.Y))
    diff = df[df.X != df.Z]
    support = diff.groupby("group").size().reindex(stats.index, fill_value=0)
    flags = diff[["Y", "before"]].eq(3).groupby(diff.X)
    post, pre = flags.mean().loc[1] - flags.mean().loc[0]
    print("discordant", support.to_list(), "both by X", flags.sum(), "contrast", post, pre)
    sensitivity = []
    for subset in (df[df.distance <= .5], df[~df.rising]):
        gains = subset.groupby("group").gain.mean().reindex(stats.index)
        sensitivity.append(np.mean(gains.to_numpy()))
        print("subset", len(subset), gains.to_list(), sensitivity[-1])
    omissions = (stats.gain.sum()-stats.gain)/3
    draws = np.mean(list(itertools.product(stats.gain, repeat=4)), axis=1)
    interval = np.quantile(draws, [.025, .975])
    shifts = np.mean(list(itertools.product(*clocks)), axis=1)
    tail = (1 + (np.mean(null, axis=0) >= mean.gain-1e-14).sum())/2000
    best = np.clip(mean.linear/(2*mean.penalty), 0, 1) if mean.penalty else 0
    print("omit / interval / rotation", omissions.to_list(), interval, tail)
    print("81 clocks min/max/nonpositive", shifts.min(), shifts.max(), (shifts <= 0).sum())
    print("best weight / gain", best, best*mean.linear - best**2*mean.penalty)
    print("examples", df.loc[[df.gain.idxmin(), df.gain.idxmax()]].to_string(index=False))
    if len(diff) < 100 or (support >= 10).sum() < 3:
        print("INCONCLUSIVE on support")
    elif mean.gain <= 0:
        print("RETIRE")
    elif (mean.gain >= .001 and mean.F < min(mean.H, mean.R) and (stats.gain > 0).sum() >= 3
          and omissions.min() > 0 and interval[0] > 0 and np.min(sensitivity) > 0
          and post > pre and tail < .05 and shifts.min() > 0):
        print("CANDIDATE on reused groups")
    else:
        print("INCONCLUSIVE on controls")


def main(folder, output):
    tags = source["read"](folder, False)
    train, x = zip(*(sample(tags, members, fit=True) for members in source["EARLY"].values()))
    training = pd.concat(train, ignore_index=True)
    order = training.sort_values(["B", "target"]).index
    x = np.vstack(x)[order]
    labels = training.Y.to_numpy()[order]
    rng = np.random.default_rng(12331241)
    frames, clocks, null = [], [], []
    for group, members in source["LATE"].items():
        arms = []
        for offset in (-15, 0, 15):
            frame, design = sample(tags, members, offset)
            arms.append(forecast(frame.assign(group=group), design, x, labels))
        frames.extend(arms)
        clocks.append(clock(arms))
        null.append(rotate(arms[1], rng))
    full = pd.concat(frames, ignore_index=True)
    full.to_csv(output, index=False)
    report(frames[1::3], clocks, null)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
