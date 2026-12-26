"""Independent uncertainty audit by permutation of whole deadline blocks.

python3 -I experiments/tempo-merge/time_check.py R.csv C.csv
The sibling check.py supplies the independent panel. coarse_check.py checks
the nested fixed-bin extrema. No primary estimates are read.
"""
import argparse
import csv
from collections import defaultdict
from itertools import groupby, permutations
from math import fsum
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import centered, edges, panel, require
from coarse_check import backward


def windows(times):
    end = 0
    for start, time in enumerate(times):
        while end < len(times) and times[end] <= time + 10:
            end += 1
        yield end - start


def valid_order(times, order):
    """Construct latest feasible timestamps backwards, allowing equal times."""
    deadline = max(times) + 5
    for i in reversed(order):
        deadline = min(deadline, times[i] + 5)
        if deadline < times[i] - 5:
            return False
    return True


def add(store, key, lo, hi):
    if key in store:
        left, right = store[key]
        lo = min(left, lo)
        hi = max(right, hi)
    store[key] = lo, hi


def blocks(z, i, width):
    """All ordered subsets in the closed window, each followed by i.

    The mask keeps the original indices of any later events consumed in
    this block. For fixed mask and first event, only two orders matter.
    """
    results = {}
    for length in range(width):
        for prefix in permutations(range(i+1, i+width), length):
            mask = sum(1 << j for j in prefix)
            path = prefix + (i,)
            pair = edges(z, path), path
            add(results, (mask, path[0]), pair, pair)
    return results


def optimize(times, z):
    # A state holds the later indices already consumed and the previous
    # block endpoint. Advance by original index, skipping those already used.
    states = {(0, None): ((0, ()), (0, ()))}
    for i, width in enumerate(windows(times)):
        require(width <= 18, "abstain: more than 18 events in a closed window")
        options = blocks(z, i, width)
        following = {}
        for (used, prior), (lo, hi) in states.items():
            if used & (1 << i):
                add(following, (used ^ (1 << i), prior), lo, hi)
                continue
            for (mask, first), (a, b) in options.items():
                if mask & used:
                    continue
                crossing = 0 if prior is None else z[prior] * z[first]
                # The new endpoint is i for every permutation of this block.
                key = (mask | used, i)
                lower, upper = lo[0] + a[0] + crossing, hi[0] + b[0] + crossing
                if key in following:
                    old_lo, old_hi = following[key]
                    if lower >= old_lo[0] and upper <= old_hi[0]:
                        continue
                add(following, key, (lower, lo[1] + a[1]), (upper, hi[1] + b[1]))
        states = following
    require(all(used == 0 for used, prior in states), "unexpected final mask")
    answers = []
    for k, choose in enumerate((min, max)):
        value, path = choose(v[k] for v in states.values())
        require(sorted(path) == list(range(len(z))), "missing or repeated event")
        require(valid_order(times, path), "infeasible endpoint")
        require(edges(z, path) == value, "rescore")
        answers.append(value)
    return tuple(answers)


def tests():
    for times in ((0,), (0, 0, 10, 10, 11), (1, 2, 11, 12, 13, 21, 22),
                  (0, 4, 5, 10, 11, 14, 15, 22), (1, 3, 9, 10, 10, 11)):
        n = len(times)
        z = [(i*i + 5*i + 2) % 11 - 4 for i in range(n)]
        scores = []
        for path in permutations(range(n)):
            feasible = all(times[path[j]] <= times[path[k]] + 10
                           for k in range(n) for j in range(k))
            require(feasible == valid_order(times, path), "time assignment")
            if feasible:
                scores.append(edges(z, path))
        require(optimize(times, z) == (min(scores), max(scores)), "exhaustive")
    require(valid_order([0, 10], [1, 0]), "closed boundary")
    require(not valid_order([0, 11], [1, 0]), "past boundary")


def analysis(groups):
    widest = max(max(windows([c.time for c in calls])) for _, calls in groups)
    print("Largest closed window", widest)
    require(widest <= 18, "abstain: closed window")
    units = defaultdict(list)
    result = {}
    for (day, *_), calls in groups:
        z = centered(calls)
        times = [c.time for c in calls]
        n, q = len(z), sum(x*x for x in z)
        lo, hi = optimize(times, z)
        bins = [tuple(seq) for _, seq in
                groupby(range(n), lambda i: (times[i]-times[0])//10)]
        require(lo <= backward(z, bins, min) <= backward(z, bins, max) <= hi, day)
        pair = tuple((q + n*v)/(n*q) for v in (lo, hi))
        key = day.isoformat()
        result[key] = pair
        unit = "2015-03-31" if key == "2015-04-01" else key
        units[unit].append(pair)
        print(key, max(windows(times)), *pair)

    for k, label in enumerate(("lower", "upper")):
        print(label, "dates with positive endpoint", sum(v[k] > 0 for v in result.values()))
        vals = [fsum(p[k] for p in items) / len(items) for items in units.values()]
        total = fsum(vals)
        drops = [(total-v)/(len(vals)-1) for v in vals]
        print(label, "mean, min and max after omission", total/len(vals), min(drops), max(drops))
    return result


def compare(folder, groups, result):
    with (folder/"time-scores.csv").open(newline="", encoding="utf-8") as f:
        scores = list(csv.DictReader(f))
    require([row["date"] for row in scores] == list(result), "score dates")
    ordered = defaultdict(list)
    with (folder/"time-orders.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ordered[row["date"]].append(row)
    require(set(ordered) == set(result), "witness dates")
    worst = 0.0
    for ((day, *_), calls), rec in zip(groups, scores):
        key = day.isoformat()
        names = {c.key: i for i, c in enumerate(calls)}
        times = [c.time for c in calls]
        z = centered(calls)
        n, q = len(calls), sum(x*x for x in z)
        require([int(r["rank"]) for r in ordered[key]] == list(range(1, n+1)), day)
        for name, target in zip(("low", "high"), result[key]):
            path = [names[int(r[name+"_key"])] for r in ordered[key]]
            require(sorted(path) == list(range(n)), ("permutation", day))
            require(valid_order(times, path), ("interval feasibility", day))
            value = (q + n*edges(z, path))/(n*q)
            error = abs(float(rec[name])-target)
            require(error <= 1e-8 and abs(value-target) <= 1e-8, (day, name))
            worst = max(worst, error, abs(value-target))
    print(len(result)*2, "witness paths and scores checked. Maximum error", worst)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("R", type=Path)
    parser.add_argument("C", type=Path)
    parser.add_argument("--pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    parser.add_argument("--compare", type=Path, help="folder with time-scores.csv and time-orders.csv")
    args = parser.parse_args()
    tests()
    groups = panel(args.R, args.C, args.pairs)
    result = analysis(groups)
    if args.compare is not None:
        compare(args.compare, groups, result)


if __name__ == "__main__":
    main()
