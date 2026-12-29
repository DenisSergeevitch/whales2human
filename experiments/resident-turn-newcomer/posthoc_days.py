#!/usr/bin/env python3
"""Post hoc, after the score. Redraw the recorder-day means and report the interval of their mean.

The planned interval is the 2.5th and 97.5th percentiles of the day means themselves.
This program does not change the score or the verdict.
"""
from __future__ import annotations

import csv
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261228
DRAWS = 20000


def percentile(values, q):
    xs = sorted(values)
    n = len(xs)
    rank = (n - 1) * q
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return xs[lo]
    w = rank - lo
    return xs[lo] * (1.0 - w) + xs[hi] * w


def main():
    with open(HERE / "days.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    xs = [float(r["mean_excess"]) for r in rows]
    n = len(xs)
    mean = sum(xs) / n
    rng = random.Random(SEED)
    means = []
    for _ in range(DRAWS):
        total = 0.0
        for _i in range(n):
            total += xs[rng.randrange(n)]
        means.append(total / n)
    lo = percentile(means, 0.025)
    hi = percentile(means, 0.975)
    print(f"days {n}")
    print(f"equal_day_mean {mean:.6f}")
    print(f"day_p025 {percentile(xs, 0.025):.6f}")
    print(f"day_p975 {percentile(xs, 0.975):.6f}")
    print(f"seed {SEED}")
    print(f"draws {DRAWS}")
    print(f"mean_p025 {lo:.6f}")
    print(f"mean_p975 {hi:.6f}")
    print(f"two_degree_outside {hi < 2.0}")


if __name__ == "__main__":
    main()
