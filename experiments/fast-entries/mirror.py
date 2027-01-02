"""Within-piece support for LSS versus SSL, without choosing a favorable pairing."""

from collections import Counter, defaultdict
from itertools import chain, islice, pairwise, product
from math import expm1

import numpy as np
from scipy.optimize import linear_sum_assignment

S = 1_000_000_000
TEN_MS = 10_000_000


def extrema(edges):
    """List of (LSS, SSL) trials -> maximum pairs, min and max hit difference."""
    if not edges:
        return 0, None, None
    left, right = {}, {}
    for x, y in edges:
        left.setdefault(x.key, len(left))
        right.setdefault(y.key, len(right))
    weight = np.zeros((len(left), len(right)), dtype=int)
    # Nonedges fill unused slots at zero. One more edge outweighs the entire
    # possible swing in hit difference, in either direction.
    bonus = 2*min(weight.shape) + 1

    def bound(sign):
        for x, y in edges:
            delta = int(x.b is not None) - int(y.b is not None)
            weight[left[x.key], right[y.key]] = bonus + sign*delta
        chosen = weight[linear_sum_assignment(weight, maximize=True)]
        n = np.count_nonzero(chosen)
        return n, sign*(int(chosen.sum()) - bonus*n)

    n, low = bound(-1)
    _, high = bound(1)
    return n, low, high


def _report(label, strata):
    # No trial occurs in two strata, so cardinalities and both bounds add.
    groups = Counter()
    count = low = high = 0
    for edges in strata.values():
        n, lo, hi = extrema(edges)
        groups[edges[0][0].group] += n
        count += len(edges)
        low += lo
        high += hi
    breakdown = ' '.join(f'{g}:{groups[g]}' for g in sorted(groups))
    bounds = f'{low:+d}..{high:+d}' if count else 'NA (no pairs)'
    print(f'  {label} edges={count} max disjoint={sum(groups.values())}',
          f'groups={len(groups)} [{breakdown}] hits(LSS-SSL)={bounds}')


def _span(row):
    return row.a.clicks[3] - row.a.t


def _context(x, y, pressure):
    if abs(expm1(x.history[1]) - expm1(y.history[1])) > .5 + 1e-10:
        return False
    if pressure is None:
        return True
    d, v = pressure[x.key]
    depth, speed = pressure[y.key]
    return abs(d-depth) <= 10 and abs(v-speed) <= .15


def support(rows, arm, pressure=None):
    for source in ('G', 'M') if pressure is None else ('G',):
        strata = defaultdict(lambda: {1: [], -1: []})
        for r in rows:
            if not r.group.startswith(source) or (pressure is not None and r.key not in pressure):
                continue
            side = arm(r)
            if side:
                gaps = tuple(b-a for a, b in pairwise(r.a.clicks[:4]))
                strata[r.piece, r.a.role][side].append((r, gaps))

        total = exact = close = 0
        mirror, final = defaultdict(list), defaultdict(list)
        for key, sides in strata.items():
            for (x, gx), (y, gy) in product(sides[1], sides[-1]):
                if x.a.t <= y.a.clicks[3]+S and y.a.t <= x.a.clicks[3]+S:
                    continue
                total += 1
                diff = abs(_span(x) - _span(y))
                exact += diff == 0
                if diff > TEN_MS:
                    continue
                close += 1
                if all(abs(a-b) <= TEN_MS for a, b in zip(gx, reversed(gy))):
                    mirror[key].append((x, y))
                    if _context(x, y, pressure):
                        final[key].append((x, y))

        mode = ' pressure' if pressure is not None else ''
        print(f'{source}{mode} nonoverlapping LSS/SSL edges={total}',
              f'exact span={exact} span within 10ms={close}')
        _report('+ reversed gaps within 10ms', mirror)
        _report('+ B age' + mode, final)
        for x, y in islice(chain.from_iterable(final.values()), 15):
            print(f'    {x.piece[0]} role={x.a.role} LSS:{x.a.line} SSL:{y.a.line}',
                  f'span(LSS-SSL)={_span(x)-_span(y):+d}ns',
                  f'hits={int(x.b is not None)}/{int(y.b is not None)}')
