"""Post-score selection and subgroup check for the birth sample in T-114."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import csv
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masked_overlap as check  # noqa: E402
from masked_columns import training  # noqa: E402

GRID = np.linspace(0.0, 1.0, 21)


def shape(t):
    normalized = np.insert(t / t[-1], 0, 0.0)
    return np.concatenate(
        [
            np.log([len(t), t[-1]]),
            np.interp(GRID[1:-1], np.linspace(0, 1, len(normalized)), normalized),
        ]
    )


def record(seq, start, gaps, left, i, right):
    def elapsed(j):
        return np.cumsum(gaps(seq[j])) / 1e6

    def diff(j):
        return abs(start(seq[j]) - start(seq[i])) / 1e6

    around = (left, right, i - 1, i + 1)
    x = np.concatenate(
        [
            np.log1p([diff(j) for j in around]),
            [i - left - 1, right - i - 1],
            *[shape(elapsed(j)) for j in around],
        ]
    )
    assert len(x) == 90
    return x, elapsed(i)


def predictions(train, x, k):
    design = np.stack([r[:k] for r, y in train])
    target = np.stack([shape(y) for r, y in train])
    means = design.mean(axis=0)
    spread = np.where(np.ptp(design, axis=0) > 0, design.std(axis=0), 1.0)

    def features(q):
        return np.c_[np.ones(len(q)), np.clip((q - means) / spread, -5, 5)]

    z = features(design)
    reg = np.diag([0.0] + [len(z) / 10] * k)
    weights = np.linalg.solve(z.T @ z + reg, z.T @ target)
    for y in features(x[:, :k]) @ weights:
        length = int(np.clip(round(np.exp(y[0])), 1, 39))
        duration = np.clip(np.exp(y[1]), 0.02, 10.0)
        curve = np.r_[0, np.sort(np.clip(y[2:], 0, 1)), 1]
        yield duration * np.interp(
            np.arange(1, length + 1) / length, GRID, 0.99 * curve + 0.01 * GRID
        )


def edit(a, b):
    # Minimum cost without crossing assignments. Unit skip cost and
    # 100 ms per unit for an aligned displacement, as in T-114.
    d = np.empty((len(a) + 1, len(b) + 1))
    d[0] = np.arange(len(b) + 1)
    d[:, 0] = np.arange(len(a) + 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            d[i + 1, j + 1] = min(1 + min(d[i, j + 1], d[i + 1, j]), d[i, j] + 10 * abs(u - v))
    return d[-1, -1] / (len(a) + len(b))


def report(birth, dialogue, roles):
    files = check.read(birth)
    counts = {}
    views, truth, _, _ = check.windows(files, False, counts)
    _, alternative, changes, _ = check.windows(files, True)
    inside = {row for row, (length, offset) in truth.items() if length >= offset}
    lost = truth.keys() - alternative.keys()
    retained = truth.keys() & alternative.keys()
    assert inside == truth.keys() & changes and lost <= inside
    print(
        "Original, overlaps, lost, retained, retained overlaps, added",
        len(truth),
        len(inside),
        len(lost),
        len(retained),
        len(retained & inside),
        len(alternative.keys() - truth.keys()),
    )
    for name in sorted(files):
        chosen = [v for v in views if v[0] == name]
        c = Counter(r[3] for r in check.forecasts(chosen))
        print(name, len(chosen), c["open"], c["ended"], c["abstain"])

    train = []

    def take(seq, lft, i, rgt):
        train.append(record(seq, lambda c: c.t, lambda c: c.gaps, lft, i, rgt))

    training(dialogue, roles, take)
    assert len(train) == 326
    with birth.open(encoding="utf-8-sig", newline="") as f:
        gaps = {
            i: [round(float(v[f"ICI{j}"] or 0) * 1e6) for j in range(1, 40)]
            for i, v in enumerate(csv.DictReader(f), 2)
        }
    for row in gaps.values():
        while row and not row[-1]:
            row.pop()
    prepared = {}
    for name, calls in files.items():
        seq = sorted(calls, key=lambda c: (c.us, f"S05:{c.row}"))
        labels = {c.row: c.label for c in seq}
        for i, v in enumerate(seq):
            if v.row not in truth:
                continue
            lft, rgt = check.select(seq, i, labels)
            prepared[v.row] = record(seq, lambda c: c.us, lambda c: gaps[c.row], lft, i, rgt)
    decisions = {r[1]: r[3] for r in check.forecasts(views)}
    keys = [r[1] for r in views]
    x = np.stack([prepared[i][0] for i in keys])
    losses = {}
    settled = np.array([decisions[i] != "abstain" for i in keys])
    added = np.array(
        [counts[i] == 1 and u.n + u.duration_n + check.PAD <= u.right for _, i, _, u in views]
    )
    assert sum(settled) == 397 and sum(added) == 302 and not np.any(settled & added)
    for k in (48, 90):
        scores = []
        correct = 0
        for p, (name, i, _, u) in zip(predictions(train, x, k), views, strict=True):
            scores.append(edit(prepared[i][1], p))
            if decisions[i] != "abstain":
                correct += int((p[-1] * 1e9 >= truth[i][1]) == (i in inside))
        losses[k] = np.array(scores)
        print(
            "Features, mean edit loss, correct side of next start among 397",
            k,
            losses[k].mean(),
            correct,
        )
    for mask in [settled, settled | added]:
        gain = losses[48] - losses[90]
        print(
            "Settled count, gain there, gain elsewhere",
            mask.sum(),
            gain[mask].mean(),
            gain[~mask].mean(),
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    for field in ("birth", "dialogue", "roles"):
        parser.add_argument(field, type=Path)
    report(**vars(parser.parse_args()))
