"""Post hoc. How much does the choice of non-overlapping triplets matter?"""
import csv
import sys
from bisect import bisect_left, bisect_right
from functools import cache
from itertools import product
from collections import defaultdict
from fractions import Fraction
from math import prod
from statistics import mean
from typing import NamedTuple


class Best(NamedTuple):
    size: int
    count: int
    low: Fraction
    average: Fraction
    high: Fraction


def choices(component):
    """Intervals have length three on one chronological REC/role stream."""
    best = [Best(0, 1, 0, 0, 0)]
    for i, (lines, g) in enumerate(component):
        # Earlier incompatible intervals must form a suffix within a component.
        j = i
        while j and component[j-1][0] & lines:
            j -= 1
        if any(s & lines for s, _ in component[:j]):
            raise ValueError("Check CSV order")
        n, k, lo, avg, hi = best[j]
        take = Best(n+1, k, lo+g, avg+g, hi+g)
        skip = best[-1]
        if take.size == skip.size:
            count = take.count + skip.count
            take = Best(take.size, count, min(take.low, skip.low),
                        (take.average*take.count + skip.average*skip.count)/count,
                        max(take.high, skip.high))
        best.append(take if take.size >= skip.size else skip)
    return best[-1]


def audit(rows):
    # The latest triple cannot connect two disjoint earlier length-three
    # intervals. Independent components multiply the numbers of choices.
    groups, seen = [], {}
    for row in rows:
        lines = {row[k] for k in ("u", "v", "w")}
        previous = {seen[i] for i in lines if i in seen}
        if len(previous) > 1:
            raise ValueError("Check CSV order")
        if not previous:
            groups.append([])
        group = next(iter(previous), len(groups)-1)
        groups[group].append((lines, Fraction(row["gain"])))
        seen.update(dict.fromkeys(lines, group))
    solutions = [choices(g) for g in groups]
    size = sum(b.size for b in solutions)
    if size != sum(r["disjoint"] == "True" for r in rows):
        raise ValueError("Greedy count differs from maximum")
    return Best(size, prod(b.count for b in solutions),
                *(sum(b[i] for b in solutions)/size for i in (2, 3, 4)))


def enumerate_day(rows):
    """Separate conflict-graph calculation. Return each maximum selection's sum."""
    triples = [{r[key] for key in ("u", "v", "w")} for r in rows]
    conflicts = [sum(1 << j for j, b in enumerate(triples) if a & b) for a in triples]
    gains = [Fraction(r["gain"]) for r in rows]

    @cache
    def solve(mask):
        if not mask:
            return 0, [Fraction(0)]
        i = mask.bit_length()-1
        skip, without = solve(mask ^ (1 << i))
        n, with_i = solve(mask & ~conflicts[i])
        take = n+1
        sums = without.copy() if skip >= take else []
        if take >= skip:
            sums.extend(g + gains[i] for g in with_i)
        return max(skip, take), sums

    n, sums = solve((1 << len(rows))-1)
    return n, [x/n for x in sums]


def later_check(dates):
    # Direct per-date enumeration is feasible on the six smaller dates.
    sides = [[], []]
    greedy = 0
    for tag in ("100b", "097a", "115b", "103a", "133a", "134a"):
        rows = dates[tag]
        n, scores = enumerate_day(rows)
        if Best(n, len(scores), min(scores), mean(scores), max(scores)) != audit(rows):
            raise ValueError(f"Different maximum sets for {tag}")
        greedy += mean(Fraction(r["gain"]) for r in rows if r["disjoint"] == "True")
        sides[int(tag in ("097a", "115b", "103a"))].append(scores)
    # Split the six-date sum into two triples, then count by binary search.
    left, right = [sorted(map(sum, product(*side))) for side in sides]
    total = len(left)*len(right)
    positive = sum(len(right)-bisect_right(right, -x) for x in left)
    at_least = sum(len(right)-bisect_left(right, greedy-x) for x in left)
    print("later graph check", total, "positive", positive, "at least greedy", at_least)


def show(path):
    dates = defaultdict(list)
    with open(path, newline="") as src:
        for row in csv.DictReader(src):
            dates[row["tag"]].append(row)
    result = []
    print("tag   max_n #selections min_G mean_G max_G greedy_G clean20_n clean20_G")
    for tag, rows in dates.items():
        b = audit(rows)
        greedy = [float(r["gain"]) for r in rows if r["disjoint"] == "True"]
        clean = [float(r["gain"]) for r in rows if r["clean20"] == "True"]
        result.append(b)
        print(tag, b.size, b.count, *(f"{float(e):+.9f}" for e in b[2:]),
              f"{mean(greedy):+.9f}", len(clean), f"{mean(clean):+.9f}")
    print("panel", sum(b.size for b in result), prod(b.count for b in result),
          *(f"{float(mean(b[j] for b in result)):+.9f}" for j in (2, 3, 4)))
    if dates.keys() == {"097a", "100b", "103a", "115b", "133a", "134a"}:
        later_check(dates)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        show(name)
