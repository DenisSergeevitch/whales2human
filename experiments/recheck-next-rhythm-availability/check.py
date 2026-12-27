"""Independent S429C recount using bisect, scalar quartiles and weighted least squares."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from hashlib import sha256
from math import isfinite, log
import os
from pathlib import Path
from statistics import median

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"
import numpy as np


TABLE = """
140429 sw14_119a sw14_119b 1870.17
150302 sw15_061b sw15_061c 3833.84
150319 sw15_078a sw15_078b 1224.22
150319 sw15_078a sw15_078c 2466.84
150319 sw15_078c sw15_078d 586.55
150331+150401 sw15_090a sw15_090b 1449.72
150331+150401 sw15_091a sw15_091b 2011.47
180520 sw18_140a sw18_140b 2093.46
190829 sw19_241a sw19_241b 4230.11
210803 sw21_215a sw21_215b 13570.05
"""
PAIRS = [line.split() for line in TABLE.strip().splitlines()]
OUTCOMES = ("available", "few_marks", "nonfinite_depth", "few_gaps")


def read_tags(path):
    expected = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    keep = {name: {} for _, left, right, _ in PAIRS for name in (left.encode(), right.encode())}
    with path.open("rb") as handle:
        digest = sha256()
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError("Unexpected clall.txt digest")
        handle.seek(0)
        next(handle)
        for line in handle:
            fields = line.split()
            tag = fields[2][1:-1] if fields[2].startswith(b'"') else fields[2]
            if tag in keep:
                depth = float(fields[3]) if fields[3] != b"NA" else float("nan")
                time = float(fields[1])
                if time not in keep[tag]:
                    keep[tag][time] = depth
    return {name.decode(): sorted(values.items()) for name, values in keep.items()}


def series(records, key, partner, offset=0.):
    marks = records[key]
    if key == "sw15_078c":
        marks = [(t, z) for t, z in marks
                 if (t < 16346.25 if partner.endswith("a") else t > 16346.25)]
    return [t + offset for t, _ in marks], [z for _, z in marks]


def first_clear(clock, opponent):
    for time in clock:
        following = bisect_left(opponent, time)
        before = following > 0 and time - opponent[following - 1] <= .15
        after = following < len(opponent) and opponent[following] - time <= .15
        if not (before or after):
            return time
    raise ValueError("Could not establish grid origin")


def window(track, low, high):
    clock, depth = track
    start = bisect_left(clock, low)
    stop = bisect_left(clock, high)
    return clock[start:stop], depth[start:stop]


def stats(window_data):
    times, depth = window_data
    gaps = [right - left for left, right in zip(times, times[1:])]
    good = [log(gap) for gap in gaps if .25 <= gap <= 2.5]
    invalid = (len(times) < 8, any(not isfinite(z) for z in depth), len(good) < 6)
    return invalid, gaps, sorted(good)


def at(sorted_values, fraction):
    i = fraction * (len(sorted_values) - 1)
    lower = int(i)
    return sorted_values[lower] + (i - lower) * (sorted_values[lower + 1] - sorted_values[lower])


def features(track, start, stop):
    times, depth = window(track, start, stop)
    invalid, gaps, good = stats((times, depth))
    if any(invalid):
        return None
    previous = stats(window(track, start - 30., start))[0]
    width = at(good, .75) - at(good, .25)
    basic = [width, median(good), median(depth), (depth[-1] - depth[0]) / (times[-1] - times[0]),
             len(times), len(good), stop - times[-1]]
    extra = [len(good) / len(gaps), sum(gap < .25 for gap in gaps), sum(gap > 2.5 for gap in gaps),
             times[0] - start, len(times) - bisect_left(times, stop - 10), *previous]
    return basic, extra


def collect(records):
    rows = []
    for group, left, right, offset in PAIRS:
        labels = (left, right)
        tracks = (series(records, left, right), series(records, right, left, float(offset)))
        clock1, clock2 = [track[0] for track in tracks]
        start = max(first_clear(clock1, clock2), first_clear(clock2, clock1))
        last = min(clock1[-1], clock2[-1])
        for bin_id in range(int((last - start) // 30) + 1):
            lo, hi, end = [start + 30 * k for k in (bin_id, bin_id + 1, bin_id + 2)]
            past = [features(track, lo, hi) for track in tracks]
            if None in past:
                continue
            for b in range(2):
                a = 1 - b
                prefix, support = past[b]
                other, other_support = past[a]
                future = window(tracks[b], hi + .15, end)
                flags = stats(future)[0]
                outcome = OUTCOMES[next((i + 1 for i, failed in enumerate(flags) if failed), 0)]
                key = f"{labels[a]}>{labels[b]} k={bin_id}"
                rows.append((group, key, outcome, not future[0], tracks[b][0][-1] < end,
                             prefix + other[1:] + support + other_support, other[0]))
    return rows


def checked_fit(train, evaluate, y):
    means = train.mean(axis=0)
    dispersion = ((train - means) ** 2).mean(axis=0) ** .5
    scale = np.maximum(dispersion, 1e-12)
    scale[dispersion <= 1e-12] = 1.
    design = np.c_[np.ones(len(train)), (train - means) / scale]
    out = np.c_[np.ones(len(evaluate)), (evaluate - means) / scale]
    beta = np.zeros(design.shape[1])
    beta[0] = log(y.sum() / (len(y) - y.sum()))
    penalty = np.eye(design.shape[1])[1:]
    def objective(coef):
        margin = (2 * y - 1) * (design @ coef)
        return np.logaddexp(0, -margin).sum() + .5 * np.dot(coef[1:], coef[1:])

    for _ in range(80):
        predicted = 1. / (1. + np.exp(-np.clip(design @ beta, -700., 700.)))
        root = np.sqrt(np.maximum(predicted * (1 - predicted), 1e-15))
        working = np.r_[(y - predicted) / root, -beta[1:]]
        update = np.linalg.lstsq(np.r_[design * root[:, None], penalty], working, rcond=None)[0]
        if np.max(np.abs(update)) < 1e-9:
            return 1. / (1. + np.exp(-np.clip(out @ beta, -700., 700.)))
        initial = objective(beta)
        for damping in range(40):
            candidate = beta + np.ldexp(update, -damping)
            if objective(candidate) <= initial + 1e-12:
                beta = candidate
                break
        else:
            raise ArithmeticError("Independent weighted fit step failed")
    raise ArithmeticError("Independent weighted fit did not converge")


def verify(rows, local_releases):
    groups = np.array([row[0] for row in rows])
    y = np.array([row[2] != "available" for row in rows], dtype=float)
    features = np.array([row[5] for row in rows])
    augmented = np.c_[features, [row[6] for row in rows]]
    predictions = np.zeros((len(rows), 2))
    mean = []
    for group in sorted(set(groups)):
        holdout = groups == group
        for i, model in enumerate((features, augmented)):
            predictions[holdout, i] = checked_fit(model[~holdout], model[holdout], y[~holdout])
        brier = ((y[holdout, None] - predictions[holdout]) ** 2).mean(axis=0)
        mean.append(brier)
        print(group, int(holdout.sum()), int(y[holdout].sum()), *brier)
    average = np.mean(mean, axis=0)
    print("Equal-group baseline, augmented:", *average)
    print("Relative Brier gain (%):", 100 * (1 - average[1] / average[0]))
    print("Reasons:", dict(Counter(row[2] for row in rows)))
    if len(rows) != 7990 or int(y.sum()) != 188:
        raise AssertionError("Independent reconciliation failed")
    if not np.allclose(average, (0.015205265045707088, 0.015215291989238528), rtol=0, atol=1e-8):
        raise AssertionError("Independent Brier losses differ from the reported result")
    if local_releases:
        with local_releases.open(encoding="utf-8", newline="") as handle:
            saved = {(row["group"], row["release"]): row for row in csv.DictReader(handle)}
        if len(saved) != len(rows):
            raise AssertionError("Release counts differ")
        biggest = 0.
        for row, risk in zip(rows, predictions):
            other = saved[row[:2]]
            if (other["outcome"], other["zero_marks"], other["ends"]) != (
                    row[2], str(row[3]), str(row[4])):
                raise AssertionError("Release reason or diagnostic flags differ")
            biggest = max(biggest, *(abs(value - float(other[field]))
                                     for value, field in zip(risk, ("baseline_risk", "augmented_risk"))))
        if biggest > 1e-8:
            raise AssertionError(f"Prediction mismatch {biggest:.3g}")
        print(f"Per-release flags, labels and risks agree. Max risk difference {biggest:.3g}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--compare-releases", type=Path)
    args = parser.parse_args()
    verify(collect(read_tags(args.source)), args.compare_releases)
