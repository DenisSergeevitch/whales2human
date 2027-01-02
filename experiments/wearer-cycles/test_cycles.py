"""Post hoc cross-check by exhaustive enumeration on up to three names and days."""
import sys
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from posthoc import order_error
from score import minimum

NAMES, DAYS = "abc", "123"


def paths():
    # One orientation and origin per cycle. A day describes a pair of names.
    for k in (2, 3):
        for names in combinations(NAMES, k):
            for days in permutations(DAYS, k):
                if k == 2 and days[0] > days[1]:
                    continue
                yield tuple((name, day) for i, day in enumerate(days)
                            for name in (names[i], names[(i+1) % k]))


def brute(c, cycles):
    error = max((abs(sum(c[e] for e in p[::2]) - sum(c[e] for e in p[1::2]))/len(p)
                 for p in cycles if all(e in c for e in p)), default=Q(0))
    # For a proposed order, halve its largest inverted difference.
    def cost(order):
        return max([Q(0)] + [(c[a, d]-c[b, d])/2 for d in DAYS
                             for a, b in combinations(order, 2)
                             if (a, d) in c and (b, d) in c])

    return error, min(map(cost, permutations(NAMES)))


if __name__ == "__main__":
    cycles = list(paths())
    assert len(cycles) == 15
    for i, values in enumerate(product((None, Q(0), Q(1)), repeat=9)):
        cells = {edge: y for edge, y in zip(product(NAMES, DAYS), values) if y is not None}
        assert (minimum(cells)[0], order_error(cells)[0]) == brute(cells, cycles)
    print(i+1, "layouts (missing, zero, one) passed")
