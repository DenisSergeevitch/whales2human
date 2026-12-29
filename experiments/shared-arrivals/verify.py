"""Independent finite checks. No inputs or random draws."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import chain, pairwise, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switches as s


def assignments(path, used=2):
    if not path:
        yield ()
        return
    if path[0] == 0:
        choices = range(3, used+2)
    else:
        choices = (1, 2) if path[0] == 3 else (path[0],)
    for k in choices:
        for rest in assignments(path[1:], max(used, k)):
            yield (k,)+rest


def direct(calls):
    change = sum(a != b for a, b in pairwise(calls))
    n = len(calls)
    expected = F(sum(v*(n-v) for v in Counter(calls).values()), n)
    return change-expected


@cache
def brute(path):
    values = [direct(c) for c in assignments(path)]
    return min(values), max(values)


def gap_brute(path):
    curves = [brute(path[:j]+bytes([role])+path[j:]) for role in (0, 1, 2)
              for j in range(1, len(path))]
    return min(x for x, _ in curves), max(y for _, y in curves)


def paths():
    count = gaps = 0
    for n in range(1, 8):
        for path in map(bytes, product(range(4), repeat=n)):
            assert s.limits(path) == brute(path)
            count += 1
            if 1 < n <= 5:
                assert s.one_more(path) == gap_brute(path)
                gaps += 1
    print("All role masks through length seven", count, "insertion checks", gaps)


def possible(marks, calls, delta, ppm):
    lo, hi = 1-F(ppm, 10**6), 1+F(ppm, 10**6)
    for i, j in product(range(len(calls)), repeat=2):
        if (calls[i], calls[j]) != (1, 2):
            continue
        x, y, _ = marks[i]
        xx, yy, _ = marks[j]
        a, b = x-xx-2*delta, y-yy+2*delta
        if b < 0:
            hi = min(hi, F(a, b))
        elif b > 0:
            lo = max(lo, F(a, b))
        elif a > 0:
            return False
    return lo <= hi


def best(marks, delta, ppm):
    table = {}
    for calls in product(range(3), repeat=len(marks)):
        if possible(marks, calls, delta, ppm):
            table[calls] = sum((flag ^ label).bit_count()
                               for (_, _, flag), label in zip(marks, calls, strict=True))
    minimum = min(table.values())
    return minimum, {k for k, v in table.items() if v == minimum}


def expand(masks):
    return {tuple(u if u <= 2 else 0 for u in call)
            for mask in masks for call in assignments(mask)}


def pairs():
    n = 0
    for x, y in [((0, 50001, 100000), (0, 50000, 100000)),
                 ((1, 50003, 101000), (0, 50001, 101004)),
                 ((2, 4, 7), (0, 2, 5)),
                 ((3, 5, 6), (0, 2, 3))]:
        for bits in product(range(4), repeat=3):
            marks = list(zip(x, y, bits, strict=True))
            for delta, ppm in product((0, 1, 3), (0, 20, 200000)):
                edits, masks = s.families(marks, delta, ppm)
                assert (edits, expand(masks)) == best(marks, delta, ppm)
                n += 1
    print("Clocks, edits and all minimizing role assignments", n)


def collection():
    cases = [
        [[(0, 0, 1), (50001, 50000, 3)],
         [(80003, 80000, 2), (90000, 90004, 0)]],
        [[(0, 1, 3), (50000, 50000, 2), (99999, 100000, 3)],
         [(110009, 110000, 1), (140000, 140000, 2)]]]
    small = []
    actual = []
    for paths in cases:
        marks = list(chain.from_iterable(paths))
        edits, roles = best(marks, 1, 20)
        costs, _, curve = s.date_curve(paths, 1, 20)
        assert edits == costs
        actual.append(curve)
        rows = []
        for assignment in roles:
            for add in product((0, 1), repeat=2):
                cuts = (bytes(assignment[:len(paths[0])]), bytes(assignment[len(paths[0]):]))
                ends = [(gap_brute if k else brute)(path)
                        for k, path in zip(add, cuts, strict=True)]
                rows.append((sum(add), sum(a for a, _ in ends), sum(b for _, b in ends)))
        small.append(rows)
    joined = [(a+b, x+y, u+v) for (a, x, u), (b, y, v) in product(*small)]
    for h, interval in enumerate(s.pool(actual)):
        assert interval == (min(x for k, x, _ in joined if k <= h),
                            max(y for k, _, y in joined if k <= h))
    print("Two dates with four paths, all budgets", 5)


if __name__ == "__main__":
    pairs()
    paths()
    collection()
