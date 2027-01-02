"""Recount #3435 clocks independently (adapted from its audit at 040a3c04).

Read input pairs and geometry through the separate Decimal implementation.
"""
import sys
from bisect import bisect_left, bisect_right
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations
from pathlib import Path

from audit import direct_tests, geometry, parse, pin

DIGEST = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
T = 10**20  # ticks per local ms


def middle(series):
    a = sorted(series)
    return (a[(len(a)-1)//2]+a[len(a)//2])/2


def recount(streams, center):
    groups = {}
    for side, seq in enumerate(streams):
        for x in seq:
            key = (x+side*center*T)//(30000*T)
            groups.setdefault(key, ([], []))[side].append(x)
    # Scan sorted lags with a closed moving window. Visit ties in preference order.
    shifts = sorted(range(-500, 501), key=lambda i: (abs(i), i))
    votes, common = [], 0
    for a, b in groups.values():
        if not a or not b:
            continue
        common += 1
        if min(len(a), len(b)) < 12:
            continue
        edges = sorted((x-y, x, y) for x in a for y in b if abs(x-y-center*T) <= 503*T)
        lag = [z[0] for z in edges]
        winners = []
        for shift in shifts:
            l = bisect_left(lag, (center+shift-3)*T)
            h = bisect_right(lag, (center+shift+3)*T)
            if h-l <= len(winners):
                continue
            pairs = edges[l:h]
            unique = [e for e in pairs if sum(x == e[1] or y == e[2] for _, x, y in pairs) == 1]
            if len(unique) > len(winners):
                winners = unique
        if len(winners) >= max(12, (len(a)+1)//2, (len(b)+1)//2):
            votes.append((middle(F(y, T) for _, _, y in winners),
                          middle(F(d, T) for d, _, _ in winners), len(winners)))
    return sorted(votes), common


def fit(votes):
    slopes = [(b-a)/(y-x) for (x, a, _), (y, b, _) in combinations(votes, 2)
              if y-x >= 3600000]
    slope = middle(slopes)
    return middle(y-slope*x for x, y, _ in votes), 1+slope, len(slopes)


def registration(path):
    with path.open('rb') as src:
        assert file_digest(src, 'sha256').hexdigest() == DIGEST
    sets = (set(), set())
    with path.open() as src:
        for line in src:
            if 'sw15_090' not in line:
                continue
            i, t, tag, z = line.split()
            side = {'"sw15_090a"': 0, '"sw15_090b"': 1}.get(tag)
            if side is None:
                continue
            t = D(t)
            if side == 0 and (12000 <= t <= 13000 or 28700 <= t <= 29600):
                continue
            if side == 1 and (10500 <= t <= 11600 or 27200 <= t <= 28200):
                continue
            tick = t*1000*T
            assert tick == int(tick)
            sets[side].add(int(tick))
    votes, n = recount(sets, 1449720)
    assert len(votes) == 11
    print('common', n, 'votes', len(votes), 'edges', sum(w for x, y, w in votes))
    return [fit(group)[:2] for group in
            [votes]+[votes[:i]+votes[i+1:] for i in range(len(votes))]]


def audit(root):
    def decimal(f):
        return D(f.numerator)/f.denominator

    base = pin(root)
    pairs, focal = parse(root)
    full, *deleted = registration(root/'clall.txt')
    assert tuple(map(decimal, full)) == base[1]
    print('distinct', len(set(deleted)))
    maps = [(full[0]+F(3, 20), full[1])]+deleted
    by_clock = {}
    for i, line in enumerate(maps, -1):
        name = 'shift' if i == -1 else f'block{i}'
        if line in by_clock:
            print(name, 'same clock as', by_clock[line])
            continue
        by_clock[line] = name
        b, q = map(decimal, line)
        assert abs(q-1)*10**6 <= 50
        times = [(q-base[1][1])*t+b-base[1][0] for _, _, t in pairs]
        clock = [base[0], (b, q)]
        r = direct_tests(pairs, focal, clock)
        print(name, 'change ms', f'{min(times):.9f}', f'{max(times):.9f}', 'lower m', f'{r:.9f}')
        if r <= 3:
            cap = geometry(root, pairs, focal, clock, name)
            assert r <= cap <= 3


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(sys.argv[1]))
