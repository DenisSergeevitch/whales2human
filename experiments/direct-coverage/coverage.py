"""T-3387. Exact direct-counterpart cost for the pairwise relaxation."""
from bisect import bisect_left
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

source = runpy.run_path(str(Path(__file__).with_name('marks.py')))
C, MU = 1500, F(1, 2)  # mm/ms, ms
HASH = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
        '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


def pressure(folder):
    channels = []
    for tag, digest in zip('ab', HASH):
        path = source['checked'](folder / f'sw15_090{tag}prh10.mat', digest)
        data = loadmat(path, variable_names=['fs', 'p'], squeeze_me=True)
        p = data['p']
        if data['fs'] != 10 or p.ndim != 1 or not np.isfinite(p).all():
            raise ValueError('Pressure coverage')
        channels.append(p)
    return channels


def options(t, own, pool, p, side, v, extra, unavailable):
    k = t // 100
    if k <= 30 or k + 1 >= (368510, 324230)[side]:
        raise ValueError('Outside pressure screen')
    z = min(1000 * F(float(p[j])) + 1000 + v * (abs(t - 100*j) + MU)
            for j in (k, k+1))
    if z <= 0:
        raise ValueError('Nonpositive depth ceiling')
    left, right = t - MU - 2*z/(C-v), t + MU
    free = set()
    index = bisect_left(pool, (left - MU,))
    while index < len(pool):
        m, line, ordinal = pool[index]
        if m > right + MU:
            break
        key = line, ordinal
        if key == own or key not in unavailable:
            lo = max(left, m - MU - (extra if key == own else 0))
            free.add((lo, min(right, m + MU)))
        index += 1
    # Intervals contained in another free option can never help.
    keep = [(a, b, 0) for a, b in sorted(free, key=lambda item: (item[1] != right, item))
            if not any(c <= a and b <= d and (a, b) != (c, d) for c, d in free)]
    return keep + [(left, right, 1)]


def states_for(paired, pools, depth, v, extra, exclude):
    unavailable = {r[0][s:s+2] for r in paired for s in (0, 2)} if exclude else set()
    raw = []
    for key, a, b in paired:
        raw.append([options(t, key[2*s:2*s+2], pools[s], depth[s], s, v, extra, unavailable)
                    for s, t in enumerate((a, b))])
    scale = lcm(*(t.denominator for item in raw for channel in item
                  for opt in channel for t in opt[:2]))

    def scaled(opts):
        return [(int(a*scale), int(b*scale), cost) for a, b, cost in opts]

    return scale, [sorted(((a[2]+b[2], a, b) for a, b in product(scaled(x), scaled(y))),
                   key=lambda state: state[0])
            for x, y in raw]


def compatible(x, y, v):
    # Multiply both emission intervals by C. No assumed order.
    lo_a, hi_a = y[1][0] - x[1][1], y[1][1] - x[1][0]
    lo_b, hi_b = y[2][0] - x[2][1], y[2][1] - x[2][0]
    return (C*(lo_a - hi_b) <= v*(abs(lo_a) + abs(hi_b))
            and C*(lo_b - hi_a) <= v*(abs(lo_b) + abs(hi_a)))


def conflicts(states, v):
    bad = {}
    for i, j in combinations(range(len(states)), 2):
        # Entire physical intervals last. Test the two worst corners.
        _, a, b = states[i][-1]
        _, c, d = states[j][-1]
        low = (0, a[:1]*2, b[1:2]*2)
        high = (0, c[1:2]*2, d[:1]*2)
        rev_low = (0, a[1:2]*2, b[:1]*2)
        rev_high = (0, c[:1]*2, d[1:2]*2)
        if compatible(low, high, v) and compatible(rev_low, rev_high, v):
            continue
        forbidden = {(k, l) for k, x in enumerate(states[i])
                     for l, y in enumerate(states[j]) if not compatible(x, y, v)}
        if forbidden:
            bad[i, j] = forbidden
    return bad


def components(bad):
    adj = {}
    for i, j in bad:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    while adj:
        pending, seen = {min(adj)}, set()
        while pending:
            i = pending.pop()
            seen.add(i)
            pending.update(adj.pop(i) - seen)
        yield sorted(seen)


def solve(states, bad):
    """If the cheapest choices conflict, at least one must change.

    Domains are cost-sorted suffixes. Explore both ways of dropping
    a cheapest state. The current total cost is a lower bound.
    """
    solution = [0] * len(states)
    nodes = 0
    for group in components(bad):
        edges = [(i, j, bad[i, j]) for i, j in combinations(group, 2) if (i, j) in bad]
        best, arg, visited = 1 + 2*len(group), None, set()
        pick = [0] * len(states)

        def search(cost):
            nonlocal best, arg, nodes
            key = tuple(pick[i] for i in group)
            if cost >= best or key in visited:
                return
            nodes += 1
            visited.add(key)
            failed = [(i, j) for i, j, block in edges if (pick[i], pick[j]) in block]
            if not failed:
                best, arg = cost, key
                return
            degree = {}
            for i, j in failed:
                degree[i] = degree.get(i, 0) + 1
                degree[j] = degree.get(j, 0) + 1
            i, j = max(failed, key=lambda ij: sum(degree[k] for k in ij))
            for k in sorted((i, j), key=lambda k: -degree[k]):
                old = pick[k]
                if old + 1 < len(states[k]):
                    pick[k] += 1
                    search(cost + states[k][old+1][0] - states[k][old][0])
                    pick[k] -= 1

        search(0)
        if arg is None:
            return None, nodes
        for i, j in zip(group, arg):
            solution[i] = j
    return solution, nodes


def label(key):
    a, i, b, j = key
    return f'{a}.{i}/{b}.{j}'


def run(folder):
    depth = pressure(folder)
    for bout, (paired, pools, counts) in enumerate(source['rebuild'](folder), 1):
        print('exchange', bout, 'pool', *map(len, pools), counts, 'kept', len(paired))
        for v, extra, exclude in product((5, 10), (0, 1), (False, True)):
            scale, states = states_for(paired, pools, depth, v, extra, exclude)
            bad = conflicts(states, v)
            picked, nodes = solve(states, bad)
            full = all((len(states[i])-1, len(states[j])-1) not in f
                       for (i, j), f in bad.items())
            print('V', v, 'extra', extra, 'exclude', int(exclude), 'all-missing', full,
                  'multi-option', sum(len(s) > 4 for s in states), 'nodes', nodes)
            if picked is None:
                print('infeasible')
                continue
            chosen = [s[k] for s, k in zip(states, picked)]
            assert all(compatible(x, y, v) for x, y in combinations(chosen, 2))
            forced_edges = [(i,j) for (i,j), block in bad.items()
                            if all((k,l) in block for k,x in enumerate(states[i]) if not x[0]
                                   for l,y in enumerate(states[j]) if not y[0])]
            print(' minimum', sum(s[0] for s in chosen), 'zero-cost conflicts', len(forced_edges))
            for tag, k in [('A', 1), ('B', 2)]:
                print(' ', tag, *(label(row[0]) for row, x in zip(paired, chosen) if x[k][2]))
            for idx, (_, x, y) in enumerate(paired):
                for k, t in enumerate((x, y)):
                    left, right, cost = chosen[idx][k+1]
                    if not cost and not left <= t*scale <= right:
                        candidates = [(row,j) for u,row,j in pools[k]
                                      if (u+MU)*scale >= right and (u-MU)*scale <= left]
                        print(' alternative', label(paired[idx][0]), 'AB'[k], candidates)
            if not extra and not exclude:
                print(' edges', *(label(paired[i][0])+'--'+label(paired[j][0])
                                  for i,j in forced_edges))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
