import argparse
import itertools
import runpy
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


placement = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-placement/score.py"))
parent = placement["parent"]
source = parent["source"]
groups = source["LATE"]
models = list("HCDRFG")
beta = np.log(1.5)


def substitute(a, j):
    shallow = np.flatnonzero(a.z[:j] < 20)
    if not len(shallow):
        return None
    k = np.arange(4, min(shallow[-1], j - 4))
    k = k[(a.z[k] >= 20) & (a.mark[k-1] == a.mark[j-1])]
    k = np.array([i for i in k if parent["complete"](a, i+1)], dtype=int)
    if not len(k):
        return None
    step = a.z[k] - a.z[k-1]
    starts = sum(a.mark[k-h] for h in range(1, 5))
    distance = (abs(a.z[k] - a.z[j])/100 + abs(step - (a.z[j]-a.z[j-1]))/30
                + abs(a.stroke[k] - a.stroke[j])/10 + abs(starts - a.mark[j-4:j].sum()))
    best = np.flatnonzero(distance == distance.min())[-1]
    return k[best], distance[best], int(shallow[-1])


def inputs(b, a, i, j, shift):
    features, x = placement["forecast_inputs"](b, a, i, j, shift)
    return features, x, substitute(a, j)


def sample(tags, pair, offset):
    screen = Counter()
    test, rows = {}, []
    for sender, receiver in itertools.permutations(pair):
        a, b = tags[sender], tags[receiver]
        shift = offset if sender == pair[0] else -offset
        for i, t in enumerate(b.t):
            j = a.before(t, 300 + 10*shift)
            if not parent["complete"](b, i) or not np.isfinite(b.z[i]):
                screen["B history"] += 1
            elif b.z[i] < 20:
                screen["B shallow"] += 1
            elif not parent["complete"](a, j+1) or t - a.t[j] >= 1500 + 10*shift:
                screen["A history"] += 1
            elif a.z[j] < 20:
                screen["A shallow"] += 1
            else:
                f, x, match = inputs(b, a, i, j, shift)
                assert (f, x, match) == inputs(replace(b, mark=b.mark[:i]),
                                              replace(a, mark=a.mark[:j+1]), i, j, shift)
                if match is None:
                    screen["unmatched", x] += 1
                    continue
                if not b.base[i] or not np.isfinite(b.mark[i]):
                    screen["off mask" if not b.base[i] else "missing", x] += 1
                    continue
                k, distance, run = match
                h = b.before(a.t[j] + shift*10, 0)
                assert i-5 <= h < i and k <= j-5 and k < run < j
                y = int(b.mark[i])
                key = receiver, int(b.row[i]), sender
                test[key] = f, x, y, int(a.row[j])
                rows.append(dict(A=sender, cue=a.row[j], earlier=a.row[k], run=run,
                                 B=receiver, target=b.row[i], lag=f[-1], distance=distance,
                                 X=x, Z=int(a.mark[k]), before=int(b.mark[h]), Y=y,
                                 quiet=not (f[5] or f[6])))
    assert sum(screen.values()) + len(test) == sum(len(tags[b].t) for b in pair)
    print("screen", pair, offset, dict(screen), "scored", len(test))
    return test, pd.DataFrame(rows)


def loss(z, y):
    return np.logaddexp(0, z*(1-2*y))


def score(train, test, rows):
    fit = parent["fit"]
    h = fit(train, test, 8, 2)
    c = fit(train, test, 17, 2)
    q = source["logistic"](fit(train, test, 17, 1))
    live = beta * (rows.X.to_numpy()-q)
    old = beta * (rows.Z.to_numpy()-q)
    logits = np.column_stack([h, c, h+live, h+old, c+live, c+old])
    rows["q"] = q
    rows[models] = source["logistic"](logits)
    rows["saving"] = loss(h+old, rows.Y) - loss(h+live, rows.Y)
    return rows


def summary(df):
    probs = df[models].to_numpy()
    y = df.Y.to_numpy()[:, None]
    misses = ((probs >= .5) != y).sum(axis=0)
    losses = -np.log(np.where(y, probs, 1-probs)).mean(axis=0)
    counts = df.groupby(["X", "Z"]).agg(n=("Y", "size"), starts=("Y", "sum"),
                                         prior=("before", "sum"))
    print("X Z (n, starts, prior)", counts.to_dict("index"), "misses", misses)
    print("loss", losses, "R-D", df.saving.mean(), "after zeros", df.quiet.sum(),
          df.loc[df.quiet, "saving"].mean())
    print("distance median/p90/max", df.distance.quantile([.5, .9, 1]).to_list(),
          "unique / most used", df.earlier.nunique(), df.earlier.value_counts().max(),
          "lag", df.lag.min(), df.lag.max())
    live_miss = (df.D >= .5) != df.Y
    old_miss = (df.R >= .5) != df.Y
    print("corrected / introduced", (old_miss & ~live_miss).sum(), (live_miss & ~old_miss).sum())
    return losses


def rotations(df, rng):
    h = np.log(df.H / (1-df.H)).to_numpy()
    y = df.Y.to_numpy()
    q = df.q.to_numpy()
    x = df.X.to_numpy()
    total = np.zeros(1999)
    for idx in df.groupby(["A", "run"]).indices.values():
        u = h[idx] - beta*q[idx]
        costs = np.array([loss(u + beta*np.roll(x[idx], k), y[idx]).sum()
                          for k in range(len(idx))])
        total += rng.choice(costs, size=len(total))
    return total / len(df)


def clock_test(scores):
    index = ["B", "target"]
    arms = [s.set_index(index) for s in scores]
    common = arms[0].index.intersection(arms[1].index).intersection(arms[2].index)
    core = [arm.loc[common] for arm in arms]
    ref = core[1]
    print("clock common", len(ref), "loss saving", [s.saving.mean() for s in core])
    for s in (core[0], core[2]):
        print("changed cue, substitute, X, Z, D class, saving sign",
              *[(s[k] != ref[k]).sum() for k in ("cue", "earlier", "X", "Z")],
              ((s.D >= .5) != (ref.D >= .5)).sum(), (s.saving * ref.saving < 0).sum())
    return [s.saving.mean() for s in core]


def main(folder, output):
    tags = source["read"](folder, False)
    for name in sorted(itertools.chain(*source["EARLY"].values(), *groups.values())):
        t = tags[name].t
        print("coverage", name, len(t), *(datetime.fromtimestamp(v/10, timezone.utc).isoformat()
                                          for v in (t[0], t[-1]+600)))
    train = {k: v for pair in source["EARLY"].values()
             for k, v in parent["trials"](tags, pair, 300).items()}
    rng = np.random.default_rng(5471208)
    losses, clocks, null, frames, after = [], [], [], [], []
    for group, pair in groups.items():
        scores = []
        for offset in (-15, 0, 15):
            test, rows = sample(tags, pair, offset)
            scores.append(score(train, test, rows))
        clocks.append(clock_test(scores))
        df = scores[1]
        df["group"] = group
        frames.append(df)
        losses.append(summary(df))
        null.append(rotations(df, rng))
        after.append(df.loc[df.quiet, "saving"].mean())
    all_rows = pd.concat(frames, ignore_index=True)
    if output:
        all_rows.to_csv(output, index=False)
    print("pooled", len(all_rows))
    summary(all_rows)
    for i in (all_rows.saving.idxmin(), all_rows.saving.idxmax()):
        print("example", all_rows.loc[i].to_dict())
    means = np.mean(losses, axis=0)
    h, c, d, r, f, g = means
    delta = np.array(losses)[:, 3] - np.array(losses)[:, 2]
    omit = (delta.sum()-delta)/3
    draws = np.mean(list(itertools.product(delta, repeat=4)), axis=1)
    interval = np.quantile(draws, [.025, .975])
    shifts = np.mean(list(itertools.product(*clocks)), axis=1)
    tail = (1 + (np.mean(null, axis=0) <= d + 1e-12).sum())/2000
    diff = all_rows[all_rows.X != all_rows.Z]
    support = diff.groupby("group").size().reindex(groups, fill_value=0)
    rates = diff.groupby("X")[["Y", "before"]].mean()
    post, pre = rates.loc[1] - rates.loc[0]
    print("discordant", support.to_list(), "contrast target / prior", post, pre)
    print("equal groups", models, means, "R-D", r-d, "H-D", h-d, "C-F", c-f, "G-F", g-f)
    print("omit", omit, "95%", interval, "rotations", tail, "after zeros", np.mean(after))
    print("81 clocks min/max/nonpositive", shifts.min(), shifts.max(), (shifts <= 0).sum())
    if support.min() < 20:
        print("INCONCLUSIVE on support")
    elif d >= min(h, r):
        print("RETIRE")
    elif (r-d >= .001 and d < c and (delta > 0).sum() >= 3 and omit.min() > 0
          and interval[0] > 0 and shifts.min() > 0 and tail < .05 and post > pre
          and np.mean(after) > 0):
        print("CANDIDATE on reused groups")
    else:
        print("INCONCLUSIVE on controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    main(args.folder, args.output)
