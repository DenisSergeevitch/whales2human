"""Exact maximum re-pairing under a moving lag, with optimal-match forensics.

A, B are sorted integer timestamps, same arbitrary units. v is the integer
lag change allowed in ms/s of midpoint. delta is a per-mark bound in the
same integer units as the timestamps. Run with the external data directory to compare all primary supports.
"""
from math import inf

ALL = [(-inf, inf)]


def join(parts):
    out = []
    for a, b in sorted(parts):
        if a > b:
            continue
        if out and out[-1][1] >= a:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a, b))
    return out


def clip(reach, distance, band):
    lo, hi = band
    for x, y in reach:
        a, b = max(x-distance, lo), min(y+distance, hi)
        if a <= b:
            yield a, b


def solve(a, b, v, delta, target, support=False):
    """At least target pairs? If requested, return all edges of optimal paths.

    Exact-target forensics is intended for target equal to optimum. States
    use the number of consumed A, B entries and number of paired entries.
    """
    n, m = len(a), len(b)
    assert target <= min(n, m) and 0 <= v < 2000 and delta >= 0
    assert list(a) == sorted(a) and list(b) == sorted(b)
    a, b = [a[0]]+list(a), [b[0]]+list(b)
    na, nb = n-target, m-target

    def incoming(i, j, k):
        def entries(x, y, z, bounds):
            return (x, y, z), v*((a[i]-a[x])+(b[j]-b[y])), bounds
        if i > k:
            yield entries(i-1, j, k, ALL[0])
        if j > k:
            yield entries(i, j-1, k, ALL[0])
        if k > 0:
            y = 2000*(b[j]-a[i])
            yield entries(i-1, j-1, k-1, (y-4000*delta, y+4000*delta))

    prefix = {(0, 0, 0): ALL}
    for i in range(n+1):
        for j in range(max(0, i-na), min(m, i+nb)+1):
            for k in range(max(0, i-na, j-nb), min(target, i, j)+1):
                if i == j == k == 0:
                    continue
                parts = [span for prev, distance, band in incoming(i, j, k)
                         for span in clip(prefix.get(prev, ()), distance, band)]
                if parts:
                    prefix[i, j, k] = join(parts)
    end = n, m, target
    if not support or end not in prefix:
        return end in prefix
    # Propagate feasible continuation intervals back from the end. A
    # matched step imposes its box at its destination before expansion.
    suffix = {end: ALL}
    pairs, lost_a, lost_b = set(), set(), set()
    for i, j, k in reversed(prefix):
        after = suffix.pop((i, j, k), [])
        if not after:
            continue
        for prev, distance, band in incoming(i, j, k):
            same = [span for x in clip(after, 0, band)
                    for span in clip(prefix.get(prev, ()), 0, (x[0]-distance, x[1]+distance))]
            if same:
                suffix[prev] = join(suffix.get(prev, []) + same)
                if k != prev[2]:
                    pairs.add((i-1, j-1))
                elif i != prev[0]:
                    lost_a.add(i-1)
                else:
                    lost_b.add(j-1)
    # Each A that must be used and has only one possible B yields a forced pair.
    must = {(i,j) for i, j in pairs if i not in lost_a and sum(x == i for x, y in pairs)==1}
    return pairs, lost_a, lost_b, must


def check(root):
    from verify_free import read, S, solve as rank_solver, exhaustive
    from random import Random
    rng = Random(3345)
    for _ in range(800):
        a = sorted(rng.randrange(6000) for _ in range(rng.randint(1, 7)))
        b = sorted(rng.randrange(6000) for _ in range(rng.randint(1, 7)))
        rate = rng.choice([0, 1, 6, 12, 100, 500, 1000, 1900])
        err = rng.randrange(501)
        k, use, must, x, y = exhaustive(a, b, rate, err)
        assert solve(a, b, rate, err, k, True) == (use, x, y, must)
        assert k == min(len(a), len(b)) or not solve(a, b, rate, err, k+1)
    print('800 exhaustive comparisons passed')
    for h, linked, full, _ in read(root):
        for label, pool in [('full', full), ('K', list(map(sorted, zip(*linked))))]:
            a, b = ([t for t, i, j in seq] for seq in pool)
            k, use, must, x, y = rank_solver(a, b, 6, S//2)
            assert not solve(a, b, 6, S//2, k+1)
            assert solve(a, b, 6, S//2, k, True) == (use, x, y, must)
            print(h, label, 'M possible required skipA skipB', k, len(use), len(must), len(x), len(y))


if __name__ == '__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    check(Path(sys.argv[1]))
