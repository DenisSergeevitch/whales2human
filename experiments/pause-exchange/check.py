"""Small panels where every conditional configuration can be listed."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

from exchange import Batch, assess, one_day, support, trial
from roster import MS, Cluster, Mark, Screen
from weights import tilt


def run():
    empty = frozenset()
    one = frozenset([(1, 1)])
    other = frozenset([(1, 2)])
    a = (0, 0, empty)
    b = (0, 1, empty)
    c = (1, 1, one)
    d = (1, 1, other)
    possibilities = ((a,), (b, c), (c, c, d), (a, c, d), (a, b, c))
    k = 0
    for blocks in product(possibilities, repeat=3):
        choices = list(product(*blocks))
        for observed in choices:
            parts = [Batch(0, i, len(g), len(g), 1, o, Q(0), Q(0), g, 0)
                     for i, (g, o) in enumerate(zip(blocks, observed))]
            t = sum(o[1] for o in observed)
            kept = [v for v in choices if sum(o[1] for o in v) == t]
            all_h = Counter(sum(z[0] for z in v) for v in choices)
            h = Counter(sum(z[0] for z in v) for v in kept)
            assert one_day(parts) == (all_h, h)
            fixed = sum(len(frozenset.intersection(*(v[i][2] for v in kept))) for i in range(3))
            assert support(parts)[1] == fixed
            k += 1
    assert assess(Counter({0: 1, 1: 1}), 1)[3] is None
    h = Counter({0: 99, 1: 1})
    assert assess(h, 1)[3:] == (1, Q(2, 101))
    assert tilt(h, 1, Q(2)) == (Q(2, 101), Q(2, 101), Q(1))

    def mark(i, t, w):
        return Mark(i, '', w, t*MS, 3, (15*MS, 15*MS), (0, 15*MS, 30*MS))

    ws = [mark(i, t, True) for i, t in enumerate((0, 1000, 3000))]
    os = [mark(i+3, t, False) for i, t in enumerate((700, 850, 1149, 1150, 1300))]
    block = Cluster(None, tuple(ws+os), Screen(ws+os), 0, 3030*MS)
    q = trial(block, 0, ws, os, 'ungated')
    assert q.observed[:2] == (1, 3) and len(q.outcomes) == 2
    print('Enumerated configuration checks', k, 'and exact cutoff tests passed.')
