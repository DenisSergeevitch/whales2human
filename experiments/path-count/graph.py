"""Exact threshold graphs for intact series on Lipschitz lag paths."""
from collections import deque
from itertools import combinations_with_replacement, product
from math import inf

from marks import DEN, overlap, threshold, terms


def ms(n):
    return str(n) if abs(n) == inf else f'{n/DEN:.10f}'


def weights(rows, v, block=False):
    result = {}
    for a, b in combinations_with_replacement(rows, 2):
        if block and a != b and overlap(rows[a], rows[b]):
            result[a, b] = inf
        else:
            result[a, b] = max(threshold(i, j, v) for i, j in product(rows[a], rows[b]))
    return result


def graph(w, tol, below=False):
    out = {a: set() for a, b in w if a == b}
    for (i, j), t in w.items():
        if i != j and (t > tol or (below and t == tol)):
            out[i].add(j)
            out[j].add(i)
    return out


def cycle(parent, i, j):
    def ascent(x):
        chain = [x]
        while parent[x] is not None:
            x = parent[x]
            chain.append(x)
        return chain
    a, b = ascent(i), ascent(j)
    pivot = next(x for x in a if x in b)
    return a[:a.index(pivot)+1] + b[:b.index(pivot)][::-1]


def two(g):
    """Component and side, or an odd-cycle witness."""
    labels, parent = {}, {}
    for root in sorted(g):
        if root in labels:
            continue
        labels[root] = root, 0
        parent[root] = None
        q = deque([root])
        while q:
            a = q.popleft()
            for b in sorted(g[a]):
                if b not in labels:
                    parent[b] = a
                    labels[b] = root, 1-labels[a][1]
                    q.append(b)
                elif labels[b] == labels[a]:
                    return None, cycle(parent, a, b)
    return labels, []


def three(g):
    used = {}
    def recurse():
        if len(used) == len(g):
            return True
        forbidden = {x: {used[y] for y in g[x] if y in used} for x in g if x not in used}
        i = max(forbidden, key=lambda x: (len(forbidden[x]), len(g[x]), -x))
        for k in range(min(3, 2+max(used.values(), default=-1))):
            if k not in forbidden[i]:
                used[i] = k
                if recurse():
                    return True
                del used[i]
        return False
    return dict(used) if recurse() else None


def floor(w):
    return max((t for (a, b), t in w.items() if a == b), default=0)


def minimum(w, k):
    if k == 1:
        return max(w.values(), default=0)
    base = floor(w)
    levels = sorted({base} | {t for t in w.values() if base < t < inf})
    left, right = 0, len(levels)
    while left < right:
        mid = (left+right)//2
        g = graph(w, levels[mid])
        if (two(g)[0] if k == 2 else three(g)) is None:
            left = mid+1
        else:
            right = mid
    return levels[left] if left < len(levels) else inf


def strings(labels, start):
    q = list(range(start, start+4))
    if not set(q) <= labels.keys():
        return 'missing'
    options = []
    for bits in product((0, 1), repeat=3):
        want = {}
        for i, choice in zip(q, (0,)+bits):
            root, side = labels[i]
            if want.setdefault(root, side ^ choice) != side ^ choice:
                break
        else:
            options.append('A'+''.join('AB'[v] for v in bits))
    return ','.join(options)


def status(w, tol, q):
    g = graph(w, tol)
    heading = f'edges {sum(map(len, g.values()))//2} '
    if floor(w) > tol:
        return heading+'internal'
    labels, odd = two(g)
    if odd:
        return heading+('three' if three(g) is not None else 'over_three')+' odd '+str(odd)
    m = len({c for c, side in labels.values()})
    return heading+f'count {2**(m-1)} quartet {strings(labels, q)}'


def intersect(a, b):
    return max(a[0], b[0]), min(a[1], b[1])


def union(pairs):
    out = []
    for a, b in sorted(pairs):
        if b < a:
            continue
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a, b))
    return out


def shifted(w, rows, q, tol, rate):
    # The interval coordinate h is 4 times coarser than the threshold grid.
    if floor(w) > tol:
        return 'internal'
    other = {edge: t for edge, t in w.items() if q not in edge}
    g = graph(other, tol)
    labels, odd = two(g)
    all_shifts = (-inf, inf)
    intervals = {}
    for i in g:
        band = all_shifts
        for a, b in product(rows[q], rows[i]):
            center, width = terms(a, b, rate)
            band = intersect(band, (center-width-tol, center+width+tol))
        intervals[i] = band
    result = [] if odd else [all_shifts]
    if not odd:
        groups = {}
        for i, (root, side) in labels.items():
            spans = groups.setdefault(root, [all_shifts, all_shifts])
            spans[side] = intersect(spans[side], intervals[i])
        for spans in groups.values():
            result = union(intersect(a, b) for a, b in product(result, spans))

    # Check every candidate boundary and intervening cell at twice the scale.
    knots = sorted({2*x for band in intervals.values() for x in band})
    probes = knots+[knots[0]-1, knots[-1]+1, 0]
    probes += [(a+b)//2 for a, b in zip(knots, knots[1:])]
    for h in probes:
        trial = {i: s.copy() for i, s in g.items()}
        trial[q] = set()
        for i, (a, b) in intervals.items():
            if not 2*a <= h <= 2*b:
                trial[q].add(i)
                trial[i].add(q)
        ok = two(trial)[0] is not None
        assert ok == any(2*a <= h <= 2*b for a, b in result)
    assert (two(graph(w, tol))[0] is not None) == any(a <= 0 <= b for a, b in result)
    return ' U '.join('['+ms(4*a)+','+ms(4*b)+']' for a, b in result) or 'empty'
