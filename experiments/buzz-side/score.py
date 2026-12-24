"""T-1286. Forecast the pair's activity and which tag has a buzz start."""
import argparse
import csv
import itertools
import runpy
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-within/score.py"))
logistic = parent["logistic"]
EARLY = parent["EARLY"] | {"199": ("199a", "199b")}
LATE = parent["LATE"]
BETA = np.log(1.5)
MODELS = ("H", "C", "F", "D")


def history(tag, end):
    """End is the first row of the hidden minute. Only its first depth is known."""
    if not parent["complete"](tag, end) or not np.isfinite(tag.z[end]):
        return None
    z, strokes, x = tag.z[end-5:end+1], tag.stroke[end-5:end], tag.mark[end-5:end]
    return (z[5], z[5]-z[4], z[5]-z[0], strokes[4], strokes.mean(),
            int(x[4]), int(x[3]), int(x.sum()))


def windows(tags, names, shift=0):
    left, right = (tags[k] for k in names)
    # Exact 60 s grids checked by the reader. Nearest, ties to earlier, in 0.1 s.
    offset = (left.t[0] - right.t[0] - 10*shift + 299) // 600
    screen, lost, records = Counter(), Counter(), []
    for i, t in enumerate(left.t):
        j = i + offset
        if not 0 <= j < len(right.t):
            screen["no match"] += 1
            continue
        delta = (t - right.t[j] - 10*shift)/10
        assert -30 < delta <= 30
        sides = ((left, i), (right, j))
        h = [history(tag, k-1) for tag, k in sides]
        if None in h:
            screen["history"] += 1
            continue
        if min(a[0] for a in h) < 20:
            screen["shallow"] += 1
            continue
        # Remove every mark from the hidden minute onwards.
        for (tag, k), current in zip(sides, h):
            assert current == history(replace(tag, mark=tag.mark[:k-1]), k-1)
        features = []
        for a, b, lag in ((h[0], h[1], delta), (h[1], h[0], -delta)):
            features.append((*a, *b[:5], b[7]-b[5], b[6], abs(a[0]-b[0]), lag))
        # Only now inspect follow-up. Neither gap flag is required to score.
        cue = tuple(a[5] for a in h)
        if not all(tag.base[k-1:k+1].all() for tag, k in sides):
            screen["later mask"] += 1
            lost[cue] += 1
            continue
        if not all(np.isfinite(tag.mark[k]) for tag, k in sides):
            screen["unknown target"] += 1
            lost[cue] += 1
            continue
        rows = tuple(int(tag.row[k]) for tag, k in sides)
        # With staggered clocks step back an extra bin to avoid overlap.
        pre, gap, y = [[tag.mark[k-d] for tag, k in sides]
                       for d in (3 + int(delta != 0), 1, 0)]
        records.append((i, rows, features, cue, y, pre, gap))
    assert len(records) + sum(screen.values()) == len(left.t)
    if not shift:
        print(*names, "left rows", len(left.t), "exclusions", dict(screen),
              "lost by cue", dict(lost), "scored", len(records),
              "lead seconds", 60-abs(records[0][2][0][-1]))
    return records


def design(samples):
    """Stack directions. Each (recipient, row) appears once, including in training."""
    data = {}
    for names, records in samples:
        for _, rows, features, x, y, *_ in records:
            for s in (0, 1):
                key = (names[s], rows[s], names[1-s])
                assert key not in data
                data[key] = features[s], x[1-s], y[s]
    return data


def forecast(train, names, records):
    test = design([(names, records)])

    def fit(n, target):
        return parent["fit"](train, test, n, target).reshape(-1, 2)

    own, context, q = fit(8, 2), fit(17, 2), logistic(fit(17, 1))
    x = np.array([r[3] for r in records])
    surprise = x[:, ::-1] - q
    change = BETA * surprise
    return np.stack([own, context, context+change, own+change]), surprise


def side_loss(difference, y_left):
    return np.logaddexp(0., difference * (1-2*y_left))


def scores(z, y):
    """Nats per window for joint and count, per single for side."""
    full = np.logaddexp(0., z * (1-2*y)).sum(axis=2)
    single = y.sum(axis=1) == 1
    side = side_loss(z[:, single, 0]-z[:, single, 1], y[single, 0])
    count = full.copy()
    count[:, single] -= side
    return full.mean(axis=1), count.mean(axis=1), side


def rotations(indices, diff, step, y, rng):
    # Each run's two increments move together, preserving the paired contrast.
    total = np.zeros(999)
    for ids in np.split(np.arange(len(y)), np.flatnonzero(np.diff(indices) != 1)+1):
        use = ids[y[ids].sum(axis=1) == 1]
        if not len(use):
            continue
        offsets = rng.integers(len(ids), size=(len(total), 1))
        rotated = step[ids[(use-ids[0]-offsets) % len(ids)]]
        total += side_loss(diff[use]+rotated, y[use, 0]).sum(axis=1)
    return total / (y.sum(axis=1) == 1).sum()


def matrix(x, y):
    """Rows and columns in 00, 10, 01, 11 order."""
    table = np.zeros((4, 4), int)
    np.add.at(table, (x @ [1, 2], y @ [1, 2]), 1)
    return table


def fmt(a):
    return " ".join(f"{v:.7f}" for v in a)

def evaluate(group, names, tags, train, rng, writer):
    records = windows(tags, names)
    z, surprise = forecast(train, names, records)
    indices, keys, _, x, y, pre, gap = map(np.asarray, zip(*records))
    x, y = x.astype(int), y.astype(int)
    full, count, side = scores(z, y)
    conditional = side.mean(axis=1)
    single = y.sum(axis=1) == 1
    delta = z[:, :, 0] - z[:, :, 1]
    slope = ((logistic(delta[1, single])-y[single, 0]) *
             (surprise[single, 0]-surprise[single, 1])).mean()
    null = rotations(indices, delta[1], delta[2]-delta[1], y, rng)
    assert np.allclose(full, count + single.mean()*conditional)
    misses = ((delta[:, single] >= 0) != y[single, 0]).sum(axis=1)
    fixed = (delta[1, single] >= 0) != y[single, 0]
    wrong = (delta[2, single] >= 0) != y[single, 0]
    print(group, "H C F D full", fmt(full), "count", fmt(count), "side", fmt(conditional))
    print(group, "singles", int(single.sum()), "misses", *misses, "fixed/introduced",
          (fixed & ~wrong).sum(), (~fixed & wrong).sum(), "slope", slope)
    print(group, "X by Y", matrix(x, y).tolist())
    for label, other in (("pre", pre), ("gap", gap), ("target", y)):
        both = (x.sum(axis=1) == 1) & (other.sum(axis=1) == 1)
        print(group, label, "opposite/singles", (x[both, 0] != other[both, 0]).sum(),
              both.sum(), "unknown after one cue",
              ((x.sum(axis=1) == 1) & ~np.isfinite(other.sum(axis=1))).sum())
    if writer:
        for rows, a, b, pred in zip(keys, x, y, logistic(z).transpose(1, 0, 2)):
            writer.writerow([group, *rows, *a, *b, *pred.ravel()])

    gains = [conditional[1]-conditional[2]]
    for shift in (-15, 15):
        alt = windows(tags, names, shift)
        zz, _ = forecast(train, names, alt)
        yy = np.array([r[4] for r in alt])
        ss = scores(zz, yy)[2].mean(axis=1)
        gains.append(ss[1]-ss[2])
        common = {r[1] for r in alt} & {r[1] for r in records}
        print(group, "clock", shift, "windows/common/singles", len(alt), len(common),
              (yy.sum(axis=1) == 1).sum(), "C-F", gains[-1])
    support = single.sum() >= 20 and y[single].sum(axis=0).min() > 0
    return full, count, conditional, slope, null, gains, support


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", type=Path)
    parser.add_argument("--dev", action="store_true", help="read earlier deployments only")
    args = parser.parse_args()
    tags = parent["source"]["read"](args.folder, args.dev)
    train = design([(m, windows(tags, m)) for m in EARLY.values()])
    if args.dev:
        # Check all paths on the third training deployment only.
        data = {k: v for k, v in train.items() if k[0] not in EARLY["186"]}
        evaluate("186", EARLY["186"], tags, data, np.random.default_rng(241), None)
        return
    rng = np.random.default_rng(241)
    out = args.details.open("w", newline="", encoding="utf-8") if args.details else None
    try:
        writer = csv.writer(out) if out else None
        if writer:
            writer.writerow(["group", "left", "right", "xL", "xR", "yL", "yR",
                             *(f"{m}_{s}" for m in MODELS for s in "LR")])
        results = [evaluate(g, m, tags, train, rng, writer) for g, m in LATE.items()]
    finally:
        if out:
            out.close()
    full, count, side, slope, null, gains, support = map(np.array, zip(*results))
    for name, score in zip(("joint", "count", "side"), (full, count, side)):
        print("equal pair", name, fmt(score.mean(axis=0)))
    saved = gains[:, 0]
    omit = (saved.sum()-saved)/3
    boot = np.mean(list(itertools.product(saved, repeat=4)), axis=1)
    clocks = np.mean(list(itertools.product(*gains)), axis=1)
    rotated = null.mean(axis=0)
    tail = (rotated <= side[:, 2].mean()+1e-12).sum()
    print("side C-F", saved.mean(), "omit", fmt(omit),
          "resample 2.5/97.5%", fmt(np.quantile(boot, [.025, .975])))
    print("slope", slope.mean(), "clock range", clocks.min(), clocks.max(),
          "nonpositive", (clocks <= 0).sum(), "of", len(clocks))
    print("rotation mean", rotated.mean(), "tie or beat", tail, "of", len(rotated))
    if not support.all():
        print("INCONCLUSIVE on support")
    elif min(side.mean(axis=0)[:2])-side[:, 2].mean() < .002 or (saved > 0).sum() < 3:
        print("RETIRE")
    elif (full[:, 2].mean() < full[:, 1].mean() and omit.min() > 0
          and clocks.min() > 0 and tail <= .05*len(rotated)):
        print("CANDIDATE on reused pairs")
    else:
        print("INCONCLUSIVE on controls")


if __name__ == "__main__":
    main()
