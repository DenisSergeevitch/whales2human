"""Cross-check by circular gap signatures and integer products."""
from collections import Counter
from itertools import combinations, product
from math import comb, prod


def gap_key(points, n):
    gaps = tuple(b-a for a, b in zip(points, points[1:] + (points[0]+n,)))
    rotations = [gaps[i:] + gaps[:i] for i in range(len(gaps))]
    return min(rotations), rotations.count(gaps)


def options(n, f, k):
    if not k:
        return [(n, n), (n, n), (1, 1)]
    values = []
    for tail in combinations(range(1, n), f-1):
        # Equivalent subsets share a gap necklace. Symmetry multiplies offsets.
        freq = Counter(gap_key(m, n) for m in combinations((0,) + tail, k))
        values.append(min(sym*c for (_, sym), c in freq.items()))
    return [(min(values), n), (max(values), n), (comb(f, k), comb(n, k))]


sizes = [(13, 1), (5, 1), (7, 2), (12, 5)]
choices = [[options(n, f, k) for k in range(f+1)] for n, f in sizes]
for mode in range(3):
    for total in range(10):
        winners = []
        for a in product(range(2), range(2), range(3), range(6)):
            if sum(a) != total:
                continue
            odds = [day[k][mode] for day, k in zip(choices, a)]
            # Removing a day can only increase the tail.
            if all(20*prod(x for x, y in triple) <= prod(y for x, y in triple)
                   for triple in combinations(odds, 3)):
                winners.append(a)
        if winners:
            print(mode, total, winners)
            break
