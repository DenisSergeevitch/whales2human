"""Exhaustive weighted component search. Exact times until the ray check."""
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import dist, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import S, raw, sample

U = 2*S
J = 2500
STEPS = (1, 10, 25, 50, 75, 100)


def ms(x):
    whole, frac = divmod(abs(x)*10**17//U, 10**17)
    return ('-' if x < 0 else '')+f'{whole}.{frac:017d}'.rstrip('0').rstrip('.')


def components(rules, weights):
    """Each forbidden pair of literals implies two forced choices."""
    adjacent = defaultdict(set)
    propagate = defaultdict(set)
    for i, u, j, v in rules:
        adjacent[i].add(j)
        adjacent[j].add(i)
        propagate[i, u].add((j, 1-v))
        propagate[j, v].add((i, 1-u))

    def best(todo, values, cost):
        if not todo:
            return cost, tuple(sorted(i for i, x in values.items() if x))
        i = max(todo, key=lambda n: (len(adjacent[n]), -n))
        answer = None
        for x in (0, 1):
            assigned, extra = dict(values), 0
            stack = [(i, x)]
            while stack:
                j, y = stack.pop()
                if j in assigned:
                    if assigned[j] != y:
                        break
                    continue
                assigned[j] = y
                extra += y*weights[j]
                stack.extend(propagate[j, y])
            else:
                if answer is not None and cost+extra > answer[0]:
                    continue
                result = best(todo-assigned.keys(), assigned, cost+extra)
                if result is not None:
                    # At equal cost, prefer zero at the first differing line.
                    if answer is None or result[0] < answer[0] or (
                            result[0] == answer[0] and result[1] > answer[1]):
                        answer = result
        return answer

    seen, reflected = set(), []
    for start in sorted(adjacent):
        if start in seen:
            continue
        part, stack = set(), [start]
        while stack:
            q = stack.pop()
            if q not in part:
                part.add(q)
                stack.extend(adjacent[q]-part)
        seen.update(part)
        result = best(part, {}, 0)
        if result is None:
            return None
        reflected.extend(result[1])
    return sum(weights[i] for i in reflected), tuple(sorted(reflected))


def model(points):
    weights = Counter(i for i, t, lag in points)
    conflict, near = set(), set()
    for (i, t, lag), (j, s, other) in combinations(points, 2):
        if 1000*abs(lag-other) > 6*abs(t-s):
            conflict.add((i, j))
        if abs(t-s) <= 500*U:
            near.add((i, j, t-s))
    lo, hi = 60*U, 300*U

    @lru_cache(None)
    def evaluate(gap):
        g = gap*U
        same = conflict | {(i, j) for i, j, d in near if abs(d) < g}
        if any(i == j for i, j in same):
            return [], None
        base = {(i, x, j, x) for i, j in same for x in (0, 1)}
        cuts, intervals = {lo, hi}, []
        for i, j, d in near:
            if i == j:
                continue
            for x in (0, 1):
                c = (2*x-1)*d
                if c+g < lo or c-g > hi:
                    continue
                intervals.append((2*(c-g), 2*(c+g), (i, x, j, 1-x)))
                cuts.update(z for z in (c-g, c+g) if lo < z < hi)
        cuts = sorted(cuts)
        spans, witness = [], None
        for a, b in sorted([(c, c) for c in cuts]+list(zip(cuts, cuts[1:]))):
            rules = base | {r for l, u, r in intervals if l < a+b < u}
            outcome = components(rules, weights)
            if outcome is None:
                continue
            cost, ones = outcome
            if spans and a == spans[-1][1]:
                spans[-1] = spans[-1][0], b
            else:
                spans.append((a, b))
            # Any open-cell solution works also at its left endpoint.
            if witness is None or (cost, a) < witness[:2]:
                witness = cost, a, ones
        return spans, witness

    return evaluate


def check_rays(points, gap, witness):
    cost, shift, ones = witness
    H = shift/U
    assert sum(i in ones for i, t, lag in points) == cost
    by_path = [sorted((t, lag) for i, t, lag in points if (i in ones) == p)
               for p in range(2)]
    times = sorted(t-(i in ones)*shift for i, t, lag in points)
    actual = min(b-a for a, b in zip(times, times[1:]))
    assert actual >= gap*U
    print('shared example g H reflected realized_gap', gap, ms(shift), cost, ms(actual))
    print('reflected A lines', *ones)
    for seq in by_path:
        assert all(1000*abs(y-z) <= 6*(b-a)
                   for (a, y), (b, z) in combinations(seq, 2))
    print('direct and reflected by bout',
          [tuple(sum((i in ones) == p and (i < 2150) == first for i, _, _ in points)
                 for p in range(2)) for first in (True, False)])
    M = max(abs(lag) for _, _, lag in points)/U
    q = 4*M/J
    speed = sqrt(2)*.006/1.994/(1-q)
    assert q < .5 and H > M and speed < 1
    print('M contraction speed/c ceiling', M, f'{q:.8f}', f'{speed:.9f}')
    targets = [(J, 0), (0, J+H)]
    count, max_range, max_emission = 0, 0., 0.
    for sign in (-1, 1):
        grids = [[(2*t+sign*lag, lag) for t, lag in seq] for seq in by_path]

        def interpolate(grid, z):
            k = bisect_left(grid, (z,))
            if k == 0 or k == len(grid):
                return grid[0 if k == 0 else -1][1]/U
            x, f = grid[k-1]
            y, g = grid[k]
            return (f*(y-z)+g*(z-x))/((y-x)*U)

        for i, t, lag in points:
            p = int(i in ones)
            z = 2*t+sign*lag
            radii = [J+s*H+sign*interpolate(grid, z)/2 for s, grid in enumerate(grids)]
            a, b = 0., 0.
            for _ in range(24):
                a, b = (a + dist((a, b), targets[0])-radii[0],
                        b + dist((a, b), targets[1])-radii[1])
            if sign == 1:
                nx, ny = 1/J, 1/(J+H)
                step = 2*(1-a*nx-b*ny)/(nx**2+ny**2)
                a += step*nx
                b += step*ny
            measured = [dist((a, b), s) for s in targets]
            assert measured[1] > measured[0]
            max_range = max(max_range, *(abs(x-y) for x, y in zip(measured, radii)))
            max_emission = max(max_emission, abs(z/(2*U)-measured[p]-(t/U-J-p*H)))
            count += 1
    assert max(max_range, max_emission) <= 1e-6
    print('receptions', count, 'all ranges and emissions within 0.000001 ms')


def run(root):
    parts = list(sample(raw(root)))
    assert [(len(d), sum(map(len, d.values()))) for _, d in parts] == [(34, 156), (42, 226)]
    offsets = [b-a for _, s in parts for seq in s.values() for a, b in seq]
    assert (min(offsets)+max(offsets)) % 2 == 0
    center = (min(offsets)+max(offsets))//2
    print('B offset subtracted', ms(center*2))
    pools = [[(i, a+b-center, 2*(b-a-center)) for i, seq in s.items() for a, b in seq]
             for _, s in parts]
    for case, points in zip(('first', 'second', 'both'), pools+[pools[0]+pools[1]]):
        evaluate = model(points)
        low, high = 0, 201
        while high-low > 1:
            mid = (high+low)//2
            if evaluate(mid)[0]:
                low = mid
            else:
                high = mid
        print(case, 'largest g through 200', low)
        for gap in sorted(set(STEPS) | ({low} if low else set())):
            spans, witness = evaluate(gap)
            print(case, gap, 'minimum reflected', witness[0] if witness else None,
                  'H intervals', ' '.join(f'[{ms(a)},{ms(b)}]' for a, b in spans) or 'empty')
        if case == 'both' and low:
            gap = 50 if low >= 50 else low
            check_rays(points, gap, evaluate(gap)[1])


if __name__ == '__main__':
    run(sys.argv[1])
