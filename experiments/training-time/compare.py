"""Fit T-2648 at three early offsets and keep every late comparison fixed."""

from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trained-shift"))
import replay
from replay import credit, order, shift, template, vector

CONTROLS = (-30, 30)


def check_parent(rows):
    primary = [r for r in rows if r["primary"]]
    sizes = (len(rows), sum(r["wear"] for r in rows), len(primary),
             sum(replay.other(r["tag"]) is not None for r in primary))
    if sizes != (2426, 940, 784, 545) or len({(r["tag"], r["rank"]) for r in rows}) != len(rows):
        raise ValueError(("pair inventory", sizes))
    for sample, expected in ((primary, [191, 79]), (rows, [515, 220])):
        votes = credit(np.stack([r["A"] for r in sample]))
        a, b = votes[:, 0, 0], votes[:, 1, 0]
        np.testing.assert_array_equal((abs(a - b) == 1).sum(axis=0), expected)
        if sample is primary:
            np.testing.assert_array_equal([a[:, 0].sum(), b[:, 0].sum()], [506, 509])


def coverage(early, late, on, off):
    pad = max(map(abs, CONTROLS)) + 17.4
    end = early[-1][-1] + pad
    if early[0][0] - pad < on or end > off or end >= late[0][0] - 17.4:
        raise ValueError("training times outside wear or overlapping late samples")


def nearby(times, centers, rate):
    # Compare in seconds, without rounding the times to samples.
    i = np.searchsorted(times, centers)
    left = times[np.maximum(0, i - 1)]
    right = times[np.minimum(i, len(times) - 1)]
    return np.count_nonzero(np.minimum(abs(centers - left), abs(centers - right)) <= 1 / rate)


def fit(d, rate, early, delta):
    # Shift before vector() forms the two background views for template().
    return template(np.stack([vector(d, t + delta, rate) for t in early]))


def collect(root):
    rows = replay.collect(root)
    check_parent(rows)
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    inputs = order.inputs(root / "S429C/clall.txt")
    if set(by_tag) != {tag for day in order.DAYS for tag in day}:
        raise ValueError("missing training deployment")
    total = 0
    hits = np.zeros(len(CONTROLS), dtype=int)
    for tag, part in by_tag.items():
        raw, rate, early, late = order.record(tag, root / "S06", *inputs)
        times, bounds = inputs[0][tag], inputs[1][tag]
        coverage(early, late, *bounds)
        centers = np.concatenate(early)
        total += len(centers)
        hits += [nearby(times, centers + delta, rate) for delta in CONTROLS]
        for sensor in ("A", "M"):
            d = np.diff(raw[sensor].astype(float), 2, axis=0)
            controls = [fit(d, rate, early, delta) for delta in CONTROLS]
            for row in part:
                i = row["rank"] - 1
                t = times[i:i + 49]
                scores = [replay.scores(d, rate, w, t) for w in controls]
                row[sensor] = np.stack([row[sensor], *scores])
    print("training tags, marks, nearby at -30, +30", len(by_tag), total, *hits)
    return rows


def summarize(scores):
    """Return pair x metric x fit x reversal, with separate votes before averaging."""
    votes = credit(scores)
    a, b = votes[:, :, 0, 0], votes[:, :, 1, 0]
    gain = (a == 0) & (b == 1)
    loss = (a == 1) & (b == 0)
    return np.stack([(a + b) / 2, votes[:, :, :, 1:].mean(axis=(2, 3)),
                     gain, loss], axis=1)


def lead(x):
    return x[..., 0] - x[..., 1:].mean(axis=-1)


def report(groups, minimum):
    if len(groups) < 2:
        print("insufficient groups")
        return False
    x = np.stack(list(groups.values()))
    # Compute the sign check on group contrasts, never on individual pairs.
    gaps = lead(x[:, 0])
    leave = replay.omit(gaps)
    positive = int((gaps > 0).sum())
    signs = np.array(list(product((-1, 1), repeat=len(gaps))))
    tail = int(((signs * gaps).mean(axis=1) >= gaps.mean() - 1e-12).sum())
    listed, background, gain, loss = x.mean(axis=0)
    for key, row, gap in zip(groups, x, gaps, strict=True):
        print(key, *np.round(100 * row[0], 5), "lead", round(100 * gap, 5))
    print("listed, background, switches %", np.round(100 * listed, 5),
          np.round(100 * background, 5), np.round(100 * (gain + loss), 5))
    print("lead, background lead, difference pp", *np.round(100 * np.array(
        [gaps.mean(), lead(background), gaps.mean() - lead(background)]), 5))
    print("positive, total, omission pp, signs", positive, len(gaps),
          round(100 * leave.min(), 5), round(100 * leave.max(), 5), tail, len(signs))
    return bool(len(gaps) >= minimum and 2 * positive > len(gaps) and gaps.mean() >= .05
                and leave.min() >= .05 and (listed[0] > listed[1:]).all())


def counts(rows, votes):
    """Listed late times, pooled counts. Ties form their own cell."""
    for start in range(2):
        zero, minus, plus = votes[:, :, start].T
        for delta, control in zip(CONTROLS, (minus, plus), strict=True):
            cells = [((zero == a) & (control == b)).sum()
                     for a, b in ((1, 0), (0, 1), (1, 1), (0, 0))]
            print("start, offset, zero only, control only, both, neither, tie",
                  start + 1, delta, *cells, len(rows) - sum(cells))
        if start == 0:
            for win in (1, 0):
                selected = (zero == win) & (minus == 1 - win) & (plus == 1 - win)
                if selected.any():
                    r = rows[np.flatnonzero(selected)[0]]
                    print("zero", win, "opposite to both", selected.sum(), "first", r["tag"], r["rank"])
    diffs = votes[:, :, 1] - votes[:, :, 0]
    print("pooled gains, losses", (diffs == 1).sum(axis=0), (diffs == -1).sum(axis=0))


def joined(tag):
    return "May12-13" if tag in ("sw16_133a", "sw16_134a") else replay.date(tag)


def named(tag):
    return replay.other(tag) if tag in shift.NAMED else None


def main(root):
    rows = collect(root)
    passed = []
    for which in ("primary", "wear", "broad"):
        part = [r for r in rows if which == "broad" or r[which]]
        for sensor in ("A", "M"):
            scores = np.stack([r[sensor] for r in part])
            metrics = summarize(scores)
            for j, reversal in enumerate(("R", "F")):
                print(which, len(part), sensor, reversal)
                counts(part, credit(scores)[:, :, :, 0, j])
                tags = defaultdict(list)
                for r, values in zip(part, metrics[..., j], strict=True):
                    tags[r["tag"]].append(values)
                means = {tag: np.mean(values, axis=0) for tag, values in tags.items()}
                primary = (which, sensor, reversal) == ("primary", "A", "R")
                for key, minimum in ((replay.date, 5), (replay.other, 4)):
                    print(key.__name__)
                    ok = report(shift.grouped(means, key), minimum)
                    if primary:
                        passed.append(ok)
                if primary:
                    for key in (joined, named):
                        print(key.__name__)
                        report(shift.grouped(means, key), 4)
    print("primary date, other wearer", passed, "supported", passed == [True, True])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
