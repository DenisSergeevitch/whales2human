"""Endpoint estimation given assigned prefixes. No raw audio segmentation here.

The loss is integrated squared error of *finished* status, summed over prefixes,
not the time from a true ending to a detection. Units are milliseconds of loss
per eligible labelled row. The oracle is a retrospective lower bound.
"""

from __future__ import annotations
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

import numpy as np

U = 10**22
CAP = 9


def inputs(path):
    grouped = defaultdict(list)
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            ticks = tuple(map(int, row["ticks"].split()))
            assert ticks and min(ticks) > 0
            grouped[row["domain"]].append((row["day"], ticks, int(row["edge"])))
    return grouped


class Estimate:
    """Empirical end fraction among prefixes still waiting at the queried age."""

    def __init__(self, sequences):
        last = Counter()
        gaps = defaultdict(list)
        for row in sequences:
            last[min(CAP, len(row) + 1)] += 1
            for rank, g in enumerate(row, 1):
                gaps[min(rank, CAP)].append(g)
        self.gaps = {i: sorted(gaps[i]) for i in range(1, CAP + 1)}
        self.ends = last
        self.count = sum(last.values())
        self.every = sorted(g for seq in self.gaps.values() for g in seq)
        assert self.count

    def p(self, rank, age, with_count=True):
        assert rank > 0 and age >= 0
        k = min(CAP, rank)
        pooled = self.count / (
            self.count + len(self.every) - bisect_right(self.every, age)
        )
        if not with_count:
            return pooled
        times = self.gaps[k]
        more = len(times) - bisect_right(times, age)
        return (self.ends[k] + pooled) / (self.ends[k] + more + 1)


class Integral:
    """Integrate the fitted step function over all its exact breakpoints."""

    def __init__(self, estimate):
        self.knots = sorted({0, U // 4, U} | {x for x in estimate.every if x < U})
        self.fits = {}
        for k in range(1, CAP + 1):
            parts = []
            for t in self.knots:
                q = (estimate.p(k, t), estimate.p(k, t, False), float(t >= U // 4))
                parts.append([((p - y) ** 2) for p in q for y in (0, 1)])
            height = np.asarray(parts)
            widths = np.asarray(
                [(v - u) * 1000 / U for u, v in zip(self.knots, self.knots[1:])]
            )
            prefix = np.vstack(
                (np.zeros(6), np.cumsum(height[:-1] * widths[:, None], axis=0))
            )
            self.fits[k] = prefix, height

    def loss(self, k, length, y):
        k = min(CAP, k)
        values, slopes = self.fits[k]
        idx = bisect_right(self.knots, length) - 1
        return (
            values[idx, y::2]
            + ((length - self.knots[idx]) * 1000 / U) * slopes[idx, y::2]
        )

    def one(self, gaps, first, horizon):
        n = len(gaps) + 1
        assert n >= first
        err = np.zeros((3, 2))
        for k in range(first, n):
            err[:, 0] += self.loss(k, min(gaps[k - 1], horizon), 0)
        err[:, 1] = self.loss(n, horizon, 1)
        return err


def floor_loss(rows, ordered_gaps):
    """Each row contributes an end, each surviving gap a continuation.

    Sorted gap lengths are truncated at the horizon. There are no continuation
    losses after the longest one. Several falling together give zero widths.
    """
    assert rows > 0
    if len(ordered_gaps) == 0:
        return 0.0
    risk = np.arange(len(ordered_gaps), 0, -1, dtype=float)
    return float(np.diff(ordered_gaps, prepend=0) @ (risk / (rows + risk)))


def evaluate(rows, fitted, first, horizon, include_edges=False, by_date=False):
    per_day = defaultdict(list)
    ends, dayids = [], []
    index = {}
    for date, g, edge in rows:
        if len(g) + 1 < first or (edge and not include_edges):
            continue
        idx = index.setdefault(date, len(index))
        per_day[date].append(fitted.one(g, first, horizon))
        for t in g[first - 1 :]:
            ends.append(min(t, horizon) * 1000 / U)
            dayids.append(idx)
    ix = np.argsort(ends)
    times = np.asarray(ends)[ix]
    stamps = np.asarray(dayids)[ix]
    daily = [np.sum(v, axis=0) for v in per_day.values()]
    n = sum(len(v) for v in per_day.values())
    total = np.sum(daily, axis=0)
    lower = floor_loss(n, times)
    point = total.sum(axis=1) / n
    stats = {
        "rows": n,
        "days": len(daily),
        "prefixes": len(ends) + n,
        "count": float(point[0]),
        "pooled": float(point[1]),
        "hard": float(point[2]),
        "oracle": lower,
        "gap": float(lower - point[0]),
        "reduction": float(1 - point[0] / lower) if lower else None,
        "components_ms": (total / n).tolist(),
    }
    assert min(point[1:]) + 1e-9 >= lower
    if by_date and len(daily) > 1:
        daily_diff = []
        omit = []
        for date, idx in index.items():
            nhere = len(per_day[date])
            total_here = float(daily[idx][0].sum())
            daily_diff.append(
                floor_loss(nhere, times[stamps == idx]) - total_here / nhere
            )
            omit.append(
                floor_loss(n - nhere, times[stamps != idx])
                - (total[0].sum() - total_here) / (n - nhere)
            )
        stats.update(
            dates_better=sum(g > 0 for g in daily_diff),
            mean_daily=float(np.mean(daily_diff)),
            daily_range=[float(min(daily_diff)), float(max(daily_diff))],
            delete_one=[float(min(omit)), float(max(omit))],
        )
    return stats


def run(grouped):
    training = grouped["S19A"]
    assert (len(training), len(set(d for d, _, _ in training))) == (2341, 14)
    fitted = Integral(Estimate(s for d, s, z in training))
    table = {}
    for name, first, h, edges in (
        ("main", 3, U, False),
        ("short", 3, U // 2, False),
        ("all_ranks", 1, U, False),
        ("edges", 3, U, True),
    ):
        table[name] = {
            domain: evaluate(rows, fitted, first, h, edges, name == "main")
            for domain, rows in grouped.items()
            if domain != "S19A"
        }
    return table


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gaps", type=Path)
    print(json.dumps(run(inputs(cli.parse_args().gaps)), allow_nan=False, indent=2))
