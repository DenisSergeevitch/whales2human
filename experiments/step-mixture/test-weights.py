"""Direct enumeration of every matching in tiny units."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from runpy import run_path

edge_weight = run_path(str(Path(__file__).with_name("weights.py")))["edge_weight"]


def all_matchings(vertices):
    if not vertices:
        yield ()
    elif len(vertices)%2:
        for dropped in vertices:
            yield from all_matchings(vertices-{dropped})
    else:
        start = min(vertices)
        for other in vertices-{start}:
            for tail in all_matchings(vertices-{start, other}):
                yield ((start, other),) + tail


def check(sizes):
    zeros = [{(2*k, 2*k+1) for k in range(c)} for n, c in sizes]
    actual = Counter()
    options = [list(all_matchings(set(range(n)))) for n, c in sizes]
    ways = 0
    for selection in product(*options):
        valid = [(i, e) for i, matching in enumerate(selection) for e in matching if e not in zeros[i]]
        for key in valid:
            actual[key] += Fraction(1, len(valid))
        ways += 1
    assert sum(actual.values()) == ways
    for (i, pair), mass in actual.items():
        removed = sum(not set(pair).isdisjoint(edge) for edge in zeros[i])
        assert mass/ways == edge_weight(sizes, i, removed)
    return ways, len(actual)


units = [((n, c),) for n in range(4, 9) for c in range(n//2)]
units += [((5, 2), (6, 2)), ((4, 2), (5, 1)), ((3, 0), (5, 2), (4, 2))]
cases = [check(sizes) for sizes in units]
print(len(units), "units,", sum(c[0] for c in cases), "matchings,",
      sum(c[1] for c in cases), "edge expectations agree exactly")
