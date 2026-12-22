"""T-522. End-of-minute depth direction conditional on a next buzz minute."""

import argparse
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from repeated_buzz import TEST, load


def deep(tag):
    return tag.use & np.isfinite(tag.depth) & (tag.depth >= 30)


def covered(tag, i):
    return (
        5 <= i < len(tag.time)
        and deep(tag)[i - 5 : i + 1].all()
        and np.isfinite(tag.buzz[i - 5 : i]).all()
    )


def forecast(a, j, b, i):
    z = b.depth[i]
    last = z - b.depth[i - 1]
    prev = np.flatnonzero(b.buzz[i - 5 : i - 1])
    step = z - b.depth[i - 4 + prev[-1]] if len(prev) else 0
    layers = a.depth[j - 5 : j]
    k = np.flatnonzero(a.buzz[j - 5 : j])[-1]

    def s(x):
        return np.tanh(x / 50)

    own = s(last) + 0.5 * (s(z - b.depth[i - 5]) + s(step))
    env = own + 0.5 * s(layers.mean() - z)
    cue = own + 0.5 * s(layers[k] - z)
    decoy = own + 0.5 * s(layers[(k + 2) % 5] - z)
    p = 1 / (1 + np.exp(-np.array([own, env, cue, decoy])))
    return j - 5 + k, p, last * (cue - env) < 0


def transitions(a, b, count):
    valid = deep(b)
    segment = np.cumsum(~valid)
    for mark in np.flatnonzero(b.buzz == 1):
        count["marks"] += 1
        i = mark + 1
        if not covered(b, i):
            count["B history"] += 1
            continue
        j = a.time.searchsorted(b.time[i] - 60, side="right") - 1
        if not covered(a, j) or b.time[i] - a.time[j] >= 120:
            count["A history"] += 1
            continue
        if not a.buzz[j - 5 : j].any():
            count["no A mark"] += 1
            continue
        k, p, opposed = forecast(a, j, b, i)
        for end in range(i + 1, i + 11):
            if end >= len(valid) or not valid[end] or not np.isfinite(b.buzz[end - 1]):
                count["censored"] += 1
                break
            if b.buzz[end - 1]:
                change = b.depth[end] - b.depth[i]
                if change == 0:
                    count["tie"] += 1
                    break
                y = int(change > 0)
                count["scored"] += 1
                yield (
                    segment[i],
                    k,
                    i,
                    end,
                    change,
                    y,
                    opposed,
                    *p,
                    *map(int, (p >= 0.5) != y),
                )
                break
        else:
            count["timeout"] += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    tags = load(args.folder, True)
    rows = []
    for group, pair in TEST.items():
        count = Counter()
        for donor, target in permutations(pair):
            rows.extend(
                (group, target, *r)
                for r in transitions(tags[donor], tags[target], count)
            )
        print(group, dict(count))
    names = ["own", "env", "cue", "decoy"]
    errors = ["miss_" + n for n in names]
    df = pd.DataFrame(
        rows,
        columns=[
            "group",
            "B",
            "segment",
            "A_start",
            "t",
            "end",
            "delta",
            "y",
            "opposed",
            *names,
            *errors,
        ],
    )
    loss = df[names].sub(df.y, axis=0).pow(2)
    by = loss.groupby(df.group).mean()
    segments = loss.groupby([df.group, df.B, df.segment]).mean()
    print(df.groupby("group").y.agg(["size", "sum"]), segments.groupby(level=0).size())
    print(df[errors].sum(), by, by.mean(), sep="\n")
    print("equal segments", segments.groupby(level=0).mean().mean())
    gain = by.env - by.cue
    print("drop one", (gain.sum() - gain) / (len(by) - 1))
    print("opposed", df.opposed.sum(), loss[df.opposed].mean())
    support = (
        len(by) == len(TEST)
        and df.groupby("group").size().min() >= 10
        and segments.groupby(level=0).size().min() >= 2
        and df.groupby("group").y.nunique().min() == 2
    )
    passed = (
        min(by.own.mean(), by.env.mean()) - by.cue.mean() >= 0.005
        and (gain > 0).sum() >= 3
        and gain.sum() > gain.max()
        and by.cue.mean() < by.decoy.mean()
    )
    opposed = loss[df.opposed]
    if not support:
        verdict = "inconclusive"
    elif not passed:
        verdict = "retire"
    elif len(opposed) < 10:
        verdict = "inconclusive"
    else:
        verdict = "candidate" if opposed.env.mean() > opposed.cue.mean() else "retire"
    print(f"support={support} wins={(gain > 0).sum()} verdict={verdict}")
    if args.rows:
        print(df.to_csv(index=False), end="")


if __name__ == "__main__":
    main()
