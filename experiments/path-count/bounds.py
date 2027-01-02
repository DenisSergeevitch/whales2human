"""Replay path limits, certificates and shift intervals."""
from itertools import pairwise
from math import inf
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import DEN, sample, raw
from graph import weights, floor, minimum, status, graph, two, shifted, ms

BUDGET = DEN//2


def cert(w, value, emit):
    g = graph(w, value, below=value == inf)
    labels, odd = two(g)
    if value == inf:
        assert odd
    else:
        assert not odd and floor(w) <= value
        assert all(labels[i] != labels[j] and labels[i][1] != labels[j][1]
                   for i in g for j in g[i])
        if emit:
            print('  second color', sorted(i for i, (_, x) in labels.items() if x))
    if value > floor(w):
        g = graph(w, value, below=True)
        _, odd = two(g)
        assert len(odd) % 2 == 1
        assert all(v in g[u] for u, v in pairwise(odd+odd[:1]))
        if emit:
            print('  limiting cycle', odd)
    elif emit:
        print('  internal limit', [i for (i, j), z in w.items() if i == j and z == value][:5])


def bounds(rows, first, full):
    for v in ((0, 1, 6, 12) if full else (6,)):
        for overlap in (False, True):
            w = weights(rows, v, overlap)
            limits = [floor(w)]+[minimum(w, k) for k in (1, 2, 3)]
            assert limits[0] <= limits[3] <= limits[2] <= limits[1]
            print('speed', v, 'span_veto', overlap, 'floor 1 2 3', *map(ms, limits))
            cert(w, limits[2], full)
            for tol in ((0, DEN//20, BUDGET, DEN) if full else (BUDGET,)):
                print(' ', ms(tol), status(w, tol, first))
                if first == 2173 and not overlap and full:
                    for q in (2184, 2193):
                        print('   shift', q, shifted(w, rows, q, tol, v))
            if full and v == 6:
                small = {pair: z for pair, z in w.items() if all(first <= i < first+4 for i in pair)}
                print('  isolated', status(small, BUDGET, first))


if __name__ == '__main__':
    src = raw(sys.argv[1])
    for rad, count in ((1, 1), (10, 1), (1, 3)):
        for q, g in sample(src, rad, count):
            bounds(g, q, (rad, count) == (1, 1))
