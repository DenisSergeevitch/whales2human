"""Audit raw-index overlap and repeat the two tasks under both training masks."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import movement as mv

import records as rec


def indices(t):
    j = np.floor(10 * np.asarray(t)[..., None] + np.arange(-3, 2)).astype(int)
    return j[..., None] + np.arange(4)


def fit_support(n, train):
    used = np.zeros(n, bool)
    for shift in mv.JOINT[:3]:
        used[indices(train + shift)] = True
    return used


def overlaps(used, test):
    touched = np.zeros(len(test), bool)
    n = []
    for shift in mv.JOINT[:3]:
        for t in (test, mv.reverse(test)):
            touched |= used[indices(t + shift)].reshape(len(test), -1).any(axis=1)
        n.append(touched.sum())
    return n[0], n[-1]


def separated(train, test):
    left = train[:, :1] - 17.4
    right = train[:, -1:] + 17.4
    shared = (left <= test[:, -1] + 17.4) & (right >= test[:, 0] - 17.4)
    return train[~shared.any(axis=1)]


def displacement(t):
    return np.median(abs(t - mv.reverse(t))[..., 1:-1], axis=-1)


def regular_scores(d, weights, test):
    s = np.stack([mv.features(d, test + q) @ weights for q in mv.JOINT])
    reversed_s = np.stack([mv.features(d, mv.reverse(test) + q) @ weights for q in mv.JOINT[:3]])
    order = mv.votes(s[:3] - reversed_s)
    timing = mv.votes(s[:1] - s[1:])
    return np.concatenate([order, timing]).sum(axis=1).T


def calibrate(root, marks):
    models, counts, dates = {}, [], defaultdict(list)
    moves = [[], []]
    print("tag original reduced test shared0 sharedAll | original 48 wins (0 -17 +17)")
    for k, t in rec.regular(root):
        blocks = rec.windows(k, t, marks[k], 48)
        hold = np.arange(len(blocks)) % 5 == 4
        train, test = blocks[~hold], blocks[hold]
        smaller = separated(train, test)
        if len(smaller) < 20 or len(test) < 5:
            raise ValueError(f"{k} insufficient support")
        m = loadmat(root / "S06" / (rec.full(k) + "prh10.mat"), variable_names=["fs", "A"])
        x = m["A"].astype(float)
        if x.ndim != 2 or x.shape[1] != 3 or m["fs"].item() != 10:
            raise ValueError("sensor schema")
        masks = [fit_support(len(x), v) for v in (train, smaller)]
        n = [len(train), len(smaller), len(test), *overlaps(masks[0], test)]
        if overlaps(masks[1], test) != (0, 0):
            raise ValueError("shared indices after interval cut")
        counts.append(n)
        d = np.diff(x, 2, axis=0)
        weights = np.column_stack([mv.fit(d, b) for b in (train, smaller)])
        models[k] = (d, weights, masks)
        scores = []
        for i, times in enumerate((test, test[:, 21:26])):
            moves[i].extend(displacement(times))
            scores.append(regular_scores(d, weights, times))
        print(k, *n, "|", *(f"{v:g}" for v in scores[0][0, :3]))
        dates[k[:3]].append(np.array(scores) / len(test))
    print("sum", *np.sum(counts, axis=0), "reduced shared 0")
    print("median interior move ms 48/5", *(f"{np.median(v) * 1e3:.3f}" for v in moves))
    avg = {k: np.mean(v, axis=0) for k, v in sorted(dates.items())}
    print("regular: length fit | order 0 -17 +17 | time vs -17 +17 -.25 +.25")
    for day, values in [*avg.items(), ("all", np.mean(list(avg.values()), axis=0))]:
        for length, v in zip((48, 5), values):
            for fit, rates in zip(("orig", "cut"), v):
                print(day, length, fit, "|", mv.describe(rates[:3]), "|", mv.describe(rates[3:]))
    return models


def read(model, t, j):
    d, weights, masks = model
    settings = np.stack(
        [t + q for q in mv.JOINT]
        + [mv.reverse(t)]
        + [t + q if j == a else t for a in range(2) for q in (-0.1, 0.1)]
    )
    idx = indices(settings)
    shared = np.array([[m[idx[0]].any(), m[idx].any()] for m in masks])
    scores = (mv.features(d, settings) @ weights).T
    return shared, scores


def inspect(group, tags, models):
    shared, wins, within, moves, sides = [], [], [], [], []
    for e in group:
        if e.side is None:
            continue
        sides.append(e.side)
        views = [read(models[k], t, j) for j, (k, t) in enumerate(zip(tags, e.times))]
        moves.extend(displacement(t) for t in e.times)
        shared.append(views[0][0] | views[1][0])
        if views[0][0].any() or views[1][0].any():
            print("shared lines", *e.lines)
        v = np.stack([views[e.side][1], views[1 - e.side][1]], axis=1)
        wins.append(mv.votes(v[:, 0, :] - v[:, 1, :]))
        within.append(mv.votes(v[:, :, :1] - v[:, :, 1:6]))
    return np.array(sides), np.array(wins), np.array(within), np.array(shared), moves


def main(root):
    rec.verify(root)
    data, marks = rec.calls(root)
    models = calibrate(root, marks)
    pooled, touched, moves = [], [], []
    eligible = defaultdict(list)
    print("calls: n, changed choices, paired raw counts original then cut")
    for tags, group in sorted(data.items()):
        s, hit, local, shared, m = inspect(group, tags, models)
        if not len(s):
            continue
        pooled.extend(hit)
        touched.extend(shared)
        moves.extend(m)
        print(
            *tags,
            len(s),
            sum(hit[:, 0, 0] != hit[:, 1, 0]),
            "|",
            *(" ".join(f"{z:g}" for z in v) for v in hit.sum(axis=0)),
        )
        if min(np.bincount(s, minlength=2)) < 3:
            print("  excluded from balance")
            continue
        scores = np.concatenate([hit, local.reshape(len(s), 2, 10)], axis=2)
        eligible[tags[0][:3]].append(np.mean([scores[s == j].mean(axis=0) for j in (0, 1)], axis=0))
    print("calls", len(pooled), "shared original0/all cut0/all", *np.sum(touched, axis=0).ravel())
    print(
        "changed",
        sum(row[0, 0] != row[1, 0] for row in pooled),
        "median interior move ms",
        f"{np.median(moves) * 1000:.3f}",
    )
    for v in np.sum(pooled, axis=0):
        print("pooled", *(f"{z:g}" for z in v))
    avg = {k: np.mean(v, axis=0) for k, v in sorted(eligible.items())}
    print("paired", mv.NAMES, "| credited then other time vs -17 +17 -.25 +.25 reverse")
    for day, values in [*avg.items(), ("all", np.mean(list(avg.values()), axis=0))]:
        for fit, v in zip(("orig", "cut"), values):
            print(
                day, fit, mv.describe(v[:10]), "|", mv.describe(v[10:15]), "|", mv.describe(v[15:])
            )
    for k in avg:
        print(
            "omit",
            k,
            "original/cut",
            mv.describe(np.mean([q[:, 0] for d, q in avg.items() if k != d], axis=0)),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
