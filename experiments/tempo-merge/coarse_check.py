"""Independent post hoc check by complete permutation of each occupied bin.

python3 -I experiments/tempo-merge/coarse_check.py R.csv C.csv
The sibling check.py supplies only the independent roster, centering and
validation helpers. No output of the primary program is needed.
"""
import argparse
import csv
from collections import defaultdict
from itertools import groupby, permutations, product
from math import fsum, factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import panel, centered, require, edges, extrema


def backward(z, bins, choose):
    """Enumerate all orders inside one bin, retaining best suffix by first call."""
    suffix = {}
    for block in reversed(bins):
        # For each possible last call in this bin, determine how to continue.
        continuation = {}
        for j in block:
            if suffix:
                continuation[j] = choose(
                    (total + z[j]*z[i], order) for i, (total, order) in suffix.items()
                )
            else:
                continuation[j] = (0, ())
        current = {}
        for perm in permutations(block):
            total, tail = continuation[perm[-1]]
            candidate = (total + edges(z, perm), perm + tail)
            first = perm[0]
            if first not in current:
                current[first] = candidate
            else:
                current[first] = choose(current[first], candidate)
        suffix = current
    value, order = choose(suffix.values())
    require(edges(z, order) == value, "wrong permutation score")
    start = 0
    for block in bins:
        end = start + len(block)
        require(sorted(order[start:end]) == sorted(block), "wrong bin membership")
        start = end
    require(start == len(z) == len(order), "wrong length")
    return value


def synthetic():
    for z in ([2, -1, -3, 0, 2, 1, -1], [8, 8, -4, -4, 0, -4, -4]):
        for widths in [(7,), (1, 3, 3), (2, 3, 2), (4, 1, 2), (1,)*7]:
            blocks = []
            for i, width in enumerate(widths):
                begin = sum(widths[:i])
                blocks.append(tuple(range(begin, begin + width)))
            exact = [edges(z, sum(parts, ()))
                     for parts in product(*(permutations(b) for b in blocks))]
            for choice in (min, max):
                require(backward(z, blocks, choice) == choice(exact), "synthetic")


def analyze(groups):
    by_unit = defaultdict(list)
    count = largest = trials = 0
    result = {}
    for (date, *_), rows in groups:
        n = len(rows)
        z = centered(rows)
        norm = n * sum(x*x for x in z)
        def bucket(i):
            return (rows[i].time - rows[0].time) // 10

        bins = [tuple(seq) for _, seq in groupby(range(n), bucket)]
        require(max(map(len, bins)) <= 18, "abstain: oversized bin")
        count += sum(len(b) for b in bins if len(b) > 1)
        trials += sum(factorial(len(b)) for b in bins)
        largest = max(largest, *map(len, bins))
        scores = []
        for k, choose in enumerate((min, max)):
            score = backward(z, bins, choose)
            # The earlier role-constrained endpoints must remain attainable.
            constrained = []
            for b in bins:
                path = extrema([rows[i].role for i in b], [z[i] for i in b])[k]
                constrained.extend(b[i] for i in path)
            bound = edges(z, constrained)
            require(choose(score, bound) == score, ("nesting", date))
            scores.append((norm//n + n*score)/norm)
        day = date.isoformat()
        result[day] = tuple(scores)
        unit = "2015-03-31" if day == "2015-04-01" else day
        by_unit[unit].append(scores)
        print(day, *scores)
    print("largest, calls in nonsingletons, within-bin permutations:", largest, count, trials)
    units = {d: [fsum(xs)/len(xs) for xs in zip(*table)] for d, table in by_unit.items()}
    omitted = []
    for delete in [None, *sorted(units)]:
        rows = [v for d, v in units.items() if delete != d]
        means = [fsum(xs)/len(xs) for xs in zip(*rows)]
        if delete is None:
            print("overall", *means)
        else:
            omitted.append(means)
    for column in zip(*omitted):
        print("omission range", min(column), max(column))
    return result


def verify(folder, groups, result):
    with (folder/"coarse-scores.csv").open(newline="", encoding="utf-8") as f:
        scores = list(csv.DictReader(f))
    require([r["date"] for r in scores] == list(result), "score dates")
    ordered = defaultdict(list)
    with (folder/"coarse-orders.csv").open(newline="", encoding="utf-8") as f:
        for record in csv.DictReader(f):
            ordered[record["date"]].append(record)
    require(set(ordered) == set(result), "witness dates")
    worst = 0.0
    for ((date, *_), calls), rec in zip(groups, scores):
        day = date.isoformat()
        keys = {item.key: i for i, item in enumerate(calls)}
        z = centered(calls)
        q = sum(x*x for x in z)
        n = len(calls)
        slots = [(c.time-calls[0].time)//10 for c in calls]
        require([int(r["rank"]) for r in ordered[day]] == list(range(1, n+1)), day)
        for name, target in zip(("low", "high"), result[day]):
            indices = [keys[int(r[name])] for r in ordered[day]]
            require(sorted(indices) == list(range(n)), ("permutation", day))
            require([slots[i] for i in indices] == slots, ("bin order", day))
            value = (q + n*edges(z, indices))/(n*q)
            discrepancy = abs(float(rec[name])-target)
            require(discrepancy <= 1e-8 and abs(value-target) <= 1e-8, (day, name))
            worst = max(worst, discrepancy, abs(value-target))
    print(len(result)*2, "witness paths and scores checked. Maximum error", worst)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("R", type=Path)
    args.add_argument("C", type=Path)
    args.add_argument("--pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    args.add_argument("--compare", type=Path, help="folder with coarse-scores.csv and coarse-orders.csv")
    opts = args.parse_args()
    synthetic()
    groups = panel(opts.R, opts.C, opts.pairs)
    result = analyze(groups)
    if opts.compare is not None:
        verify(opts.compare, groups, result)


if __name__ == "__main__":
    main()
