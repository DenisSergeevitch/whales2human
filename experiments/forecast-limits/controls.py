"""Optional controls. How much does a rotation test actually vary?"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import ceil, floor, prod
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import acceleration
from design import period, show
import entry_motion
import listener
from recipient import forecast


def departures(data):
    calls = forecast.dialogues(data, {day[:3] for day in forecast.EARLY + forecast.LATE})
    for first in (False, True):
        train = forecast.collect(data, calls, forecast.EARLY, first, False, False)
        test = forecast.collect(data, calls, forecast.LATE, first, False, False)
        days = defaultdict(str)
        for e in test:
            p, _ = forecast.forecast(train, e)
            if p != float(Fraction(1, 22)):
                raise ValueError("unexpected base probability")
            days[e.call.tag] += "1" if e.fast else "0"
        print("#2", dict(days), "departures", sum(e.left for e in test))
        show(list(days.values()))


def depth(data):
    calls = listener.dialogues(data)
    rows = [e for tag, *_ in listener.VIEWS
            for e in listener.select(data, tag, calls[tag], False, False, False)]
    x = np.array([e.features for e in rows])
    y = np.array([e.delta >= 3 for e in rows])
    fast = np.array([e.fast for e in rows])
    day = np.array([e.day for e in rows])
    folds = [day == d for d in np.unique(day)]
    w = sum(g.astype(float) / g.sum() / len(folds) for g in folds)

    def loss(features):
        predictions = np.empty(len(y))
        for g in folds:
            predictions[g], _ = listener.forecast(features, y, ~g)
        return float(w @ (predictions - y)**2)

    base = loss(x)
    gains = []
    for shifts in product(*(range(g.sum()) for g in folds)):
        rotated = fast.copy()
        for g, k in zip(folds, shifts):
            rotated[g] = np.roll(fast[g], k)
        gains.append(base - loss(np.column_stack((x, rotated))))
    print("#1", len(rows), "best", max(gains), "observed", gains[0],
          "tail", sum(v >= gains[0]-1e-12 for v in gains), "/", len(gains))


def entry(data):
    calls = entry_motion.calls(data)
    rows = [r for tag in entry_motion.TAGS
            for r in entry_motion.select(data, tag, calls[tag]) if r.motion[0] is not None]
    y, *features = np.array([r.motion[0]+r.context for r in rows]).T
    x = np.column_stack(features)
    train = np.array([r.tag != "103a" for r in rows])
    cue = np.array([float(r.age <= 1) for r in rows])
    recs = defaultdict(list)
    for i in np.flatnonzero(~train):
        recs[rows[i].rec].append(i)
    groups = [g for g in recs.values() if len(set(cue[g])) > 1]
    baseline, _ = entry_motion.predict(x, y, train, ~train)
    scores = []
    for shifts in product(*(range(len(g)) for g in groups)):
        z = cue.copy()
        for g, k in zip(groups, shifts):
            z[g] = np.roll(cue[g], k)
        estimate, _ = entry_motion.predict(np.column_stack((x, z)), y, train, ~train)
        scores.append(float(np.mean((baseline-y[~train])**2 - (estimate-y[~train])**2)))
    print("#37 fixed training", [len(g) for g in groups],
          "tail", sum(v >= scores[0]-1e-12 for v in scores), "/", len(scores))


def rank_bounds(values, threshold):
    """Outward rounding on a 2^-64 lattice. Values are exact dyadic fractions."""
    if not values:
        return (int(threshold <= 0),) * 2
    scale = 2**64
    rows = [[floor(x*scale) for x in row] for row in values]
    max_total = sum(max(map(abs, r)) for r in rows)
    if max_total + abs(floor(threshold*scale)) + len(rows) >= 2**63:
        raise OverflowError("unsafe integer range")
    halves = [[], []]
    for row in sorted(rows, key=len, reverse=True):
        min(halves, key=lambda group: prod(map(len, group))).append(row)

    def partial(group):
        if prod(map(len, group)) > 35_000_000:
            raise ValueError("larger than the checked memory budget")
        sums = np.array([0], dtype=np.int64)
        for row in sorted(group, key=len):
            sums = np.add.outer(sums, np.array(row, dtype=np.int64)).ravel()
        sums.sort()
        return sums

    left, right = map(partial, halves)

    def count(cut):
        pairs = 0
        for start in range(0, len(left), 200_000):
            chunk = left[start:start+200_000][::-1]
            pairs += int((len(right)-np.searchsorted(right, cut-chunk)).sum())
        return pairs

    # Each term loses strictly less than one lattice unit.
    return count(ceil(threshold*scale)), count(floor(threshold*scale)-len(rows)+1)


def movement(data):
    events = acceleration.events(data)[0]
    residual = np.array([e.target for e in events]) - acceleration.predict(events)
    gains = residual**2 - (residual-acceleration.LOG_INCREASE)**2
    for name, keep in (("primary", lambda e: True), ("isolated", lambda e: e.isolated),
                       ("stable", lambda e: e.features[1]-e.features[0] <= acceleration.LOG_INCREASE)):
        by_block = defaultdict(list)
        counts = Counter()
        for i, e in enumerate(events):
            if keep(e):
                by_block[e.date, e.block].append(i)
                if e.fast:
                    counts[e.date] += 1
        values = []
        for (day, _), g in sorted(by_block.items()):
            flags = np.array([events[i].fast for i in g])
            if flags.all() or not flags.any():
                continue
            n = period("".join("1" if flag else "0" for flag in flags))
            terms = [Fraction(float((np.roll(flags, k) @ gains[g]) / counts[day] / len(counts)))
                     for k in range(n)]
            values.append([t-terms[0] for t in terms])
        lo, hi = rank_bounds(values, -Fraction(1, 10**12))
        total = prod(map(len, values))
        print("#18", name, "rank interval", lo, hi, "of", total, "lower fraction", lo/total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--large", action="store_true", help="also run #18 (allow 1 GiB)")
    args = parser.parse_args()
    departures(args.data)
    depth(args.data)
    entry(args.data)
    if args.large:
        movement(args.data)
