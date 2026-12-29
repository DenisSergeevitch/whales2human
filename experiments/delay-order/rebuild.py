"""Common off-label offset per permanent run and fresh ten-second cuts."""

from fractions import Fraction as Q
from itertools import groupby

from bounds import SECOND, reference


def score_at(series, delay):
    """Both fixed and rebuilt scores, minimized over ties at this delay.

    For D < 10 s no mark crosses a pre-existing long gap. The changing
    partition only needs a new check on edges in the shifted order.
    """
    assert 0 <= delay < 10*SECOND
    shifted = []
    piece = 0
    for i, (t, b) in enumerate(zip(series.t, series.x)):
        if i and t-series.t[i-1] > 10*SECOND:
            piece += 1
        shifted.append((t-(delay if b == 0 else 0), b, piece))
    shifted.sort()
    clusters = []
    splits = joins = 0
    for t, records in groupby(shifted, key=lambda x: x[0]):
        group = list(records)
        k = group[0][2]
        assert all(g[2] == k for g in group)
        assert len(group) == 1 or [g[1] for g in group] == [0, 1]
        old = not clusters or k != clusters[-1][1]
        new = not clusters or t-clusters[-1][0] > 10*SECOND
        splits += new and not old
        joins += old and not new
        clusters.append((t, k, old, new, tuple(g[1] for g in group)))

    def score(index):
        # At a tie there is at most one mark of each label.
        choices, s, u, n, a = {}, 0, Q(0), 0, 0
        for c in clusters:
            if c[index]:
                if choices:
                    s += min(choices.values())
                    u += reference(n, a)
                    n = a = 0
                choices = {-1: 0}
            word = c[-1]
            n += len(word)
            a += sum(word)
            orders = (word,) if len(word) == 1 else (word, word[::-1])
            choices = {v[-1]: min(val+(b >= 0 and b != v[0])+len(v)-1
                                  for b, val in choices.items()) for v in orders}
        return s+min(choices.values())-u-reference(n, a)

    return score(2), score(3), joins, splits


def sweep(series, D):
    cuts = {0, D}
    y, x = series.streams
    for a in y:
        for b in x:
            for delta in (-10*SECOND, 0, 10*SECOND):
                h = a-b+delta
                if 0 < h < D:
                    cuts.add(h)
    probes = sorted(cuts)
    probes.extend(Q(a+b, 2) for a, b in zip(sorted(cuts), sorted(cuts)[1:]))
    values = [score_at(series, d) for d in probes]
    best = min(values, key=lambda z: (z[1], z[2]+z[3], z[2]))
    fixed = min(v[0] for v in values)
    return fixed, best[1], best[2], best[3], len(values)


def minima(panel, D):
    return tuple(map(sum, zip(*(sweep(g, D) for g in panel))))
