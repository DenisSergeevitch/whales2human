"""Alternative opening enumeration, boundary, coloring and deletion checks."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screen as s
from panel import MS, panel


def firsts(a, b):
    # Fix the first pair, then search under every possible *upper*
    # lag. All surviving later pairs within 5 ms are compatible.
    lengths = {}
    lim = 5*MS
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            lag = y - x
            later = [v-u for u in a[i+1:] for v in b[j+1:]
                     if abs((v-u)-lag) <= lim]
            upper = {lag, *(z for z in later if z >= lag)}
            n = 1 + max(sum(t-lim <= z <= t for z in later) for t in upper)
            if n >= 3 and 5*n >= 3*min(len(a), len(b)):
                lengths[x, y] = n
    return ({pt for pt, n in lengths.items() if n == max(lengths.values())},
            set(lengths))


def limit(edges):
    # Two incompatible intervals suffice to exclude a point.
    q = F(0)
    for a, b in combinations(edges, 2):
        t = max(a.lo-b.hi, b.lo-a.hi)/2
        q = max(q, min(t, a.until, b.until))
    live = [e for e in edges if e.until > q]
    if live:
        assert max(e.lo-q for e in live) <= min(e.hi+q for e in live)
    return q


def exhaustive(n, edges, q):
    @lru_cache(None)
    def cover(pairs):
        if not pairs:
            return 0
        x = pairs[0] & -pairs[0]
        return 1 + min(cover(tuple(p for p in pairs if not p & v))
                       for v in [x, pairs[0]^x])
    tests = [e for e in edges if e.until > q]
    # For any nonempty surviving set, its leftmost feasible point
    # is one of these lower ends. With no survivors any point works.
    ends = {e.lo-q for e in tests} or {F(0)}
    k = min(cover(tuple(e.rows for e in tests if not e.lo-q <= t <= e.hi+q))
            for t in ends)
    if n <= 14:
        for m in range(k+1):
            for rows in combinations(range(n),m):
                gone = sum(1 << i for i in rows)
                alive = [e for e in tests if not e.rows & gone]
                if not alive or max(e.lo for e in alive)-min(e.hi for e in alive) <= 2*q:
                    assert m == k
                    return k
        raise AssertionError('missing witness')
    return k


def bipartite(n, edges, q):
    # Equalities among each vertex's neighbors, then inequalities.
    masks = [e.rows for e in edges if e.until > q]
    labels = list(range(n))
    for j in range(n):
        targets = {labels[(e^(1<<j)).bit_length()-1] for e in masks if e & (1<<j)}
        labels = [min(targets) if x in targets else x for x in labels]
    return all(labels[(e & -e).bit_length()-1] != labels[e.bit_length()-1] for e in masks)


def main():
    rows, skip = panel(*sys.argv[1:], quiet=True)
    assert (rows, skip) == panel(*sys.argv[1:], method=firsts, quiet=True)
    n = cells = small = 0
    for spec in s.CASES.values():
        for block in rows.values():
            edges = list(s.strips(block,spec))
            assert limit(edges) == s.threshold(edges)
            n += 1
            for r in ((0,1,5,10) if spec == s.CASES['main'] else (5,)):
                q = spec.allowance()*r
                assert s.deletions(edges,q) == exhaustive(len(block),edges,q)
                assert s.two_colors(edges,q) == bipartite(len(block),edges,q)
                cells += 1
                small += len(block) <= 14
    print('OK openings. Radius boundaries, deletion/color cells, small cells',n,cells,small)


if __name__ == '__main__':
    main()
