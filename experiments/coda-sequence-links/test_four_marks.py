"""Literal checks of aligned omissions and of arbitrary second losses."""
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_marks import extra_loss, ranges
from test_matching import brute


def distance_test():
    # Compare range after omission with all pairwise offset differences.
    base = [D(".2")]*4
    cases = 0
    for changes in product((-20, -10, 0, 10, 20), repeat=4):
        shifts = [0]
        for x in changes:
            shifts.append(shifts[-1]+x)

        def spread(omit):
            return max(abs(shifts[i]-shifts[j]) for i, j in combinations(range(5), 2)
                       if omit not in (i, j)) / D(10)
        a = [g + D(x)/10000 for g, x in zip(base, changes)]
        expected = spread(None), tuple(spread(j) for j in range(5))
        assert ranges(a, base) == ranges(base, a) == expected
        cases += 1
    # A single middle mark can move both adjacent gaps.
    full, widths = ranges([D(".2"), D(".21"), D(".19"), D(".2")], base)
    assert full == 10 and widths == (10, 10, 0, 10, 10)
    # Four small consecutive gap changes can accumulate.
    assert min(ranges([D(".201")]*4, base)[1]) == 3
    return cases


def second_test():
    # Treat each graph as the graph after one partner loss. Any remaining
    # edge could be a substitute. Test every other row including isolated rows.
    edges = list(product(range(3), range(3, 6)))
    normal = dict(enumerate(range(6)))
    tied = dict(enumerate([0, 0, 1, 2, 3, 3]))
    cases = 0
    for bits in range(512):
        g = {e for j, e in enumerate(edges) if (bits>>j)&1}
        for t in (normal, tied):
            p, f = extra_loss(g, g, brute(g, t), t)
            all_losses = {v: brute({e for e in g if v not in e}, t) for v in t}
            for witnesses, attr in ((p, "possible"), (f, "forced")):
                eligible = set.union(*(getattr(out, attr) for out in all_losses.values()))
                assert set(witnesses) == eligible
                for e, (v, n) in witnesses.items():
                    assert e in getattr(all_losses[v], attr) and n == all_losses[v].size
            cases += 1
    return cases


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    print(distance_test(), "shift profiles and", second_test(), "graph/order cases agree.")
