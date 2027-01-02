"""Second score calculation for k <= 5. Share roster reconstruction only."""
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import split


def count_masks(pool):
    # Coefficient of x^10 y^94 in the product of (1+x y^heard)^frequency.
    terms = {(0, 0): 1}
    for heard, n in sorted(Counter(z.stats[1] for z in pool).items()):
        out = Counter()
        for (m, total), count in terms.items():
            for k in range(min(n, 10-m)+1):
                out[m+k, total+heard*k] += count * comb(n, k)
        terms = out
    return terms[10, 94]


def check(path):
    fixed, variable, pool = split(path)
    print("Grouped coefficient", count_masks(pool))
    assert count_masks(pool) == 448833566
    inactive = [z for g in variable for z in g]
    assert all(z.reply is None for z in inactive) and all(z.strict for z in pool)
    cells = defaultdict(list)
    named = defaultdict(list)
    for j, exchange in enumerate(fixed):
        for z in exchange:
            cells[j, z.prior].append(z)
            if z.reply is not None:
                named[z.reply].append(z)
    # In each previously mixed cell all loose cues must turn positive
    # to remove support. Dropping the inactive cells gives a lower bound.
    cost = Counter()
    for cell in cells.values():
        if any(z.strict for z in cell):
            cost[cell[0].tag[:3]] += sum(not z.strict for z in cell)
    print("To lose a date, at least", sorted(cost.items()))
    assert len(cost) == 3 and min(cost.values()) > 5

    all_sums = [set() for _ in range(6)]
    assignments = 0
    for chosen in product(*named.values()):
        assignments += 1
        winners = set(chosen)
        increments = [(0, 0) for z in inactive if not z.strict]
        u = v = 0
        for cell in cells.values():
            n = len(cell)
            scores = [(z in winners, z in winners and z.first) for z in cell]
            h, f = map(sum, zip(*scores))
            # Sum n*y - total over positives for the pairwise numerator.
            for z, (a, b) in zip(cell, scores):
                if z.strict:
                    u += n*a - h
                    v += n*b - f
                else:
                    increments.append((n*a - h, n*b - f))
        assert len(increments) == 42
        totals = [{(u, v)}] + [set() for _ in range(5)]
        for i, j in increments:
            for k in range(5, 0, -1):
                totals[k].update((x+i, y+j) for x, y in totals[k-1])
        for a, b in zip(all_sums, totals):
            a.update(b)
    print("Assignments", assignments)
    assert assignments == 96
    for k, scores in enumerate(all_sums):
        signs = {''.join('-0+'[1+(z > 0)-(z < 0)] for z in pair) for pair in scores}
        bounds = [(min(c), max(c)) for c in zip(*scores)]
        print(k, len(scores), bounds, sorted(signs))
        assert len(signs) == [1, 3, 4, 5, 7, 9][k]
        assert ('+-' in signs) == (k == 5)
    assert (1, -1) in all_sums[5]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run without -O and give one S19A CSV path")
    check(sys.argv[1])
