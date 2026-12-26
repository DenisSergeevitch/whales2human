"""Eliminate signed emission times pairwise. Each mark has four two-tag states."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import S, D, BASE, LOOSE, raw, sample, read_depth, points

N = D//10**6      # ticks per nanosecond
GAPS = [0, 10000000, 17173325, 25000000, 50000000]
CAP = 200001000
STATES = list(product(range(4), repeat=2))  # tag A high bit


def below(a, b, c):
    """Is a <= sqrt(b) + sqrt(c) including equality?"""
    if b is None or c is None or a <= 0:
        return True
    r = a*a-b-c
    return r <= 0 or r*r <= 4*b*c


def tag(t, err, z, cfg):
    lo, hi = t-err, t+err
    c, u, v = cfg[:3]
    rows = []
    for i, j in product(range(2), repeat=2):
        l, r = (v*lo)**2, (v*hi)**2
        if i < j:
            l = None if z is None else l+z
        if i > j:
            r = None if z is None else r+z
        g = CAP if r is None else min(CAP, (c*hi+isqrt(r))//((c-u)*N))
        rows.append((c*lo, l, c*hi, r, g, below(c*lo, l, 0)))
    return rows


def score(p, q, cfg, uncapped=False, copies=True):
    delta = [(q[k]-p[k])*(D//S) for k in (1, 2)]
    err = 2*cfg.mu*(D//1000)+cfg.ppm*(max(map(abs, delta))//10**6)
    c, u = cfg[:2]
    den, top = c-u, c+u
    caps = [-1]*16
    for s in (1, -1):
        a, b = [tag(t*s, err, None if uncapped else 4*p[k]*q[k]*D**2, cfg)
                for k, t in enumerate(delta, 3)]
        for i, j in STATES:
            k = 4*i+j if s > 0 else 4*j+i
            l, r = a[2*(i//2)+(j//2)], b[2*(i%2)+(j%2)]
            g = min(l[4], r[4])
            if g < 0:
                continue
            if copies and l[5] and r[5]:
                caps[k] = CAP
                continue
            if g <= caps[k]:
                continue
            # Every lower bound must meet every upper bound. Scale
            # by positive denominators before squaring radicals.
            if all(below(x[0]*den-y[2]*top,
                         None if x[1] is None else x[1]*den**2,
                         None if y[3] is None else y[3]*top**2)
                   for x, y in product((l, r), repeat=2)):
                caps[k] = g
    return tuple(caps)


def solve(n, constraints, gap):
    adj = defaultdict(list)
    for i, j, caps in constraints:
        if max(caps) < gap:
            return None
        if min(caps) >= gap:
            continue
        adj[i].append((j, tuple(sum((caps[4*a+b] >= gap) << b for b in range(4))
                                for a in range(4))))
        adj[j].append((i, tuple(sum((caps[4*b+a] >= gap) << b for b in range(4))
                                for a in range(4))))

    def dfs(x, todo):
        while todo:
            i = todo.pop()
            for j, masks in adj[i]:
                v = 0
                for k in range(4):
                    if x[i] & (1 << k):
                        v |= masks[k]
                if not x[j] & v:
                    return None
                if x[j] & v != x[j]:
                    x[j] &= v
                    todo.add(j)
        free = [i for i in adj if x[i].bit_count() > 1]
        if not free:
            return [int(m & -m).bit_length()-1 for m in x]
        i = min(free, key=lambda i: (x[i].bit_count(), -len(adj[i]), i))
        for a in range(4):
            if x[i] >> a & 1:
                z = x.copy()
                z[i] = 1 << a
                out = dfs(z, {i})
                if out is not None:
                    return out

    result = dfs([15]*n, set(adj))
    if result is not None:
        assert all(c[4*result[i]+result[j]] >= gap for i, j, c in constraints)
    return result


def matching(edges):
    @lru_cache(None)
    def choose(pool):
        if not pool:
            return ()
        a, b = pool[0]
        with_edge = ((a, b),)+choose(tuple(e for e in pool if a not in e and b not in e))
        if len(with_edge) == len(pool):
            return with_edge
        return max(with_edge, choose(pool[1:]), key=len)
    return choose(tuple(sorted(set(edges))))


def report(pts, edges, primary):
    local = min(max(caps) for i, j, caps in edges)//1000
    lo, hi = -1, min(local+1, 200001)
    while hi > lo+1:
        k = (hi+lo)//2
        if solve(len(pts), edges, k*1000) is not None:
            lo = k
        else:
            hi = k
    print('grid us local, common', min(local, 200000), lo)
    if primary and local <= 200000:
        i, j = min((i, j) for i, j, c in edges if max(c) < 1000*(local+1))
        p, q = pts[i], pts[j]
        print('first local failure us', local+1, 'retained A pairs', p[0], q[0],
              'delta ms', *(f'{(q[k]-p[k])/S:.9f}' for k in (1, 2)),
              'caps mm', *p[3:], *q[3:])
    for g in GAPS:
        broken = [(pts[i][0], pts[j][0]) for i, j, c in edges if max(c) < g]
        ok = solve(len(pts), edges, g) is not None
        print(g, 'ns', 'local fail', len(broken), 'common pass', ok)
        if primary and broken:
            byline = Counter((i[0], j[0]) for i, j in broken)
            print('series', sorted(byline.items()))
            for x in (broken, byline):
                m = matching(x)
                print('disjoint', len(m), m)


def run(root):
    depth = read_depth(root)
    for (a, series), (n, total) in zip(sample(raw(root)), [(34, 156), (42, 226)], strict=True):
        for label, cfg in [('primary', BASE), ('uncapped', BASE),
                           ('300m', BASE._replace(control=300)), ('distinct', BASE),
                           ('combined', LOOSE)]:
            pts = points(series, depth, cfg)
            assert (len(series), len(pts)) == (n, total)
            edges = []
            for i, j in combinations(range(total), 2):
                caps = score(pts[i], pts[j], cfg, label == 'uncapped', label != 'distinct')
                if min(caps) < CAP:
                    edges.append((i, j, caps))
            print(a, label)
            report(pts, edges, label == 'primary')


if __name__ == '__main__':
    run(sys.argv[1])
