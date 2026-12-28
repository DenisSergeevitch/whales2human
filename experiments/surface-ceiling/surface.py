"""Necessary cross-ray constraints. See plan.md. Exact timing and integer mm."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import isqrt
from pathlib import Path
from typing import NamedTuple
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import raw, sample, S

D = 2*S*10**6    # units in a millisecond. All increments and errors exact.
GRID = D//1000
DIGESTS = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
           '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


class Config(NamedTuple):
    C: int = 1500
    U: int = 10
    V: int = 10
    w: int = 1000       # ms
    error: int = 1000   # mm
    mu: int = 500       # microseconds
    ppm: int = 100
    rate: bool = True
    control: int = 0


BASE = Config()
LOOSE = Config(1450, 20, 20, 11270, 5000, 1000, 200)
TRIALS = [('primary', BASE)] + [(k+'='+str(n), BASE._replace(**{k: n}))
    for k, nums in [('U', [0]), ('V', [20]), ('w', [100, 11270]),
                    ('error', [5000]), ('mu', [0, 1000]), ('ppm', [0, 200]),
                    ('C', [1450, 1550]), ('control', [300])]
    for n in nums] + [('combined', LOOSE), ('free', BASE._replace(rate=False)),
                      ('combinedFree', LOOSE._replace(rate=False))]


def read_depth(directory):
    out = []
    for tag, check in zip('ab', DIGESTS):
        path = Path(directory)/'S06'/f'sw15_090{tag}prh10.mat'
        assert sha256(path.read_bytes()).hexdigest() == check
        src = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
        p = src['p']
        assert src['fs'] == 10 and p.ndim == 1 and np.isfinite(p).all()
        out.append(p)
    return out


def z(p, t, end, cfg):
    i, j = [(t+s*cfg.w*S)//(100*S) for s in (-1, 1)]
    assert 30 < i <= j < min(10*end, len(p))
    a, b = max(0., float(p[i:j+1].max())).as_integer_ratio()
    return cfg.control*1000 or (a*1000+b-1)//b + cfg.error + 101*cfg.V


def points(series, depths, cfg):
    return [((line, k), x, y, z(depths[0], x, 36851, cfg),
             z(depths[1], y, 32423, cfg))
            for line, clicks in series.items() for k, (x, y) in enumerate(clicks, 1)]


class Pair(NamedTuple):
    i: tuple
    j: tuple
    same: bool       # same ray allowed
    de: int          # last allowed H in D units
    ed: int


def limit(b, m, c, u):
    # cH - u|m-H| <= b has positive slopes on either side of m.
    return (b+u*m)//(c+u) if b <= c*m else (b-u*m)//(c-u)


def score(first, second, cfg, extra=0):
    i, x, y, a, b = first
    j, X, Y, A, B = second
    c, u, v = cfg[:3]
    t, s = (X-x)*(D//S), (Y-y)*(D//S)
    m, f = (t+s)//2, (s-t)//2
    error = 2*cfg.mu*GRID + cfg.ppm*(max(abs(t), abs(s))//10**6)
    same = not cfg.rate or 1000*(abs(f)-error) <= 3*abs(m)
    same &= c*(abs(f)-error) <= u*(abs(m)+error)+v*(min(abs(t), abs(s))+error)
    def budget(dt, l, r):
        return isqrt((v*(abs(dt)+error))**2 +
                     4*(l+extra)*(r+extra)*D**2) + (c+u)*error
    left = budget(t, a, A)
    right = budget(s, b, B)
    return Pair(i, j, same, limit(min(left+c*f, right-c*f), m, c, u),
                limit(min(left-c*f, right+c*f), -m, c, u))


def collapse(edges, key):
    out = {}
    for i, j, same, de, ed in edges:
        x, y = key(i), key(j)
        prev = out.get((x, y))
        if prev:
            same &= prev.same
            de, ed = min(prev.de, de), min(prev.ed, ed)
        out[x, y] = Pair(x, y, same, de, ed)
    return list(out.values())


def bans(edges, h):
    for i, j, same, de, ed in edges:
        if not same:
            yield i, 0, j, 0
            yield i, 1, j, 1
        if h is not None:
            if de < h:
                yield i, 0, j, 1
            if ed < h:
                yield i, 1, j, 0


def sat(edges, h):
    idx = {}
    adj = defaultdict(int)
    for i, a, j, b in bans(edges, h):
        u = idx.setdefault(i, 2*len(idx))+a
        v = idx.setdefault(j, 2*len(idx))+b
        adj[u] |= 1 << (v ^ 1)
        adj[v] |= 1 << (u ^ 1)
    n = 2*len(idx)
    row = [adj[k] for k in range(n)]
    for k in range(n):
        if row[k]:
            mask = 1 << k
            for i in range(n):
                if row[i] & mask:
                    row[i] |= row[k]
    return not any(row[i] >> (i+1) & row[i+1] >> i & 1 for i in range(0, n, 2))


def last_true(ok):
    lo, hi = -1, 300001
    while hi-lo > 1:
        k = (lo+hi)//2
        if ok(k):
            lo = k
        else:
            hi = k
    return lo


def disjoint(edges):
    # Establish bipartiteness instead of assuming it.
    graph = defaultdict(set)
    for e in edges:
        graph[e.i].add(e.j)
        graph[e.j].add(e.i)
    col = {}
    for v in graph:
        if v in col:
            continue
        stack = [v]
        col[v] = 0
        while stack:
            u = stack.pop()
            for w in sorted(graph[u]):
                if w not in col:
                    col[w] = 1-col[u]
                    stack.append(w)
                assert col[w] != col[u]
    matched = {}

    def augment(u, seen):
        for w in sorted(graph[u]):
            if w in seen:
                continue
            seen.add(w)
            if w not in matched or augment(matched[w], seen):
                matched[w] = u
                return True
        return False
    for x in sorted(col):
        if col[x] == 0:
            augment(x, set())
    # Independent size certificate by an alternating-path vertex cover.
    left = {x for x in col if col[x] == 0}
    reach = left-set(matched.values())
    stack = list(reach)
    while stack:
        v = stack.pop()
        for w in graph[v]:
            if w in reach:
                continue
            reach.add(w)
            reach.add(matched[w])
            stack.append(matched[w])
    cover = (left-reach) | (reach-left)
    assert len(cover) == len(matched)
    assert all(e.i in cover or e.j in cover for e in edges)
    return sorted(matched.items())


def line(k):
    return k[0]


def ceiling(e):
    return max(e.de, e.ed)//GRID


def vertices(pts):
    return {k: (x, y, a, b) for k, x, y, a, b in pts}


def after_deletion(pts, clicks, conflicts, key):
    keys = {key(p[0]) for p in pts}
    survivors = []
    for x in sorted(keys):
        if any(key(e.i) != x and key(e.j) != x for e in conflicts):
            continue  # A four-way local contradiction still remains at both resolutions.
        kept = [e for e in clicks if key(e.i) != x and key(e.j) != x]
        for name, edges in [('series', collapse(kept, line)), ('click', kept)]:
            if sat(edges, 60*D):
                survivors.append((x, name))
    print('single deletions', len(keys), 'feasible by series / click',
          sum(n == 'series' for _, n in survivors), sum(n == 'click' for _, n in survivors))


def detail(pts, clicks):
    conflicts = [e for e in clicks if not e.same and ceiling(e) < 60000]
    by_row = defaultdict(list)
    data = vertices(pts)
    for e in conflicts:
        by_row[line(e.i), line(e.j)].append(e)
    print('four-way conflicts (clicks, series)', len(conflicts), len(by_row))
    for edges in (conflicts, collapse(conflicts, line)):
        pairs = disjoint(edges)
        print('maximum disjoint', len(pairs), pairs)
    print('edges, A-line ordinal twice, increments ms, Z mm (A,B twice), DD DE ED EE, DE ED floor us')
    for ij, pool in sorted(by_row.items()):
        e = min(pool, key=lambda e: (ceiling(e), e.i, e.j))
        x, y, a, b = data[e.i]
        X, Y, A, B = data[e.j]
        print(len(pool), *e.i, *e.j, f'{(X-x)/S:.9f} {(Y-y)/S:.9f}', a, b, A, B,
              e.same, e.de >= 60*D, e.ed >= 60*D, e.same, e.de//GRID, e.ed//GRID)
    for key in (line, lambda k: k):
        after_deletion(pts, clicks, conflicts, key)
    for h in [60*D, 171779675*(D//10**6)]:
        def fails(mm):
            return not sat(collapse((score(i, j, BASE, mm)
                                    for i, j in combinations(pts, 2)), line), h)
        print('H ms', h/D, 'first extra mm (300001 = right censored)', 1+last_true(fails))


def run(root):
    depths = read_depth(root)
    parts = list(sample(raw(root)))
    for (a, series), (n, count) in zip(parts, [(34, 156), (42, 226)], strict=True):
        assert len(series) == n and sum(map(len, series.values())) == count
        print('first A', a, 'series, clicks', n, count)
        print('cfg, no depth cap series/click, H=60 series/click, series H us (-1 none, 300000 censored)')
        for name, cfg in TRIALS:
            pts = points(series, depths, cfg)
            clicks = [score(i, j, cfg) for i, j in combinations(pts, 2)]
            rows = collapse(clicks, line)
            ok = [sat(g, h) for h in (None, 60*D) for g in (rows, clicks)]
            print(name, *ok, last_true(lambda x: sat(rows, x*GRID)))
            if name == 'primary':
                for tag in (3, 4):
                    zs = [p[tag] for p in pts]
                    print('Z mm', 'AB'[tag-3], min(zs), max(zs))
                detail(pts, clicks)


if __name__ == '__main__':
    run(sys.argv[1])
