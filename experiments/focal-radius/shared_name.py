"""Known control, not a wearer fit. Run shared_name.py D 2173-third.json (#3461).

All direct paths. Times in ms, distances in mm. Check the same emission
and both arrival times across four new assignments. These times need
not agree with the original one-source example.
"""
import json
import sys
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import isqrt
from pathlib import Path

from sample import C, CLOCK, V, selected
from geometry import grid

PIN = 'ef7ba927e40669dd40304c1229c498b327a30183054d05328d56a9730d6f0645'
ERR = F(469, 1000)


def sq(x, y):
    return sum((a-b)**2 for a, b in zip(x, y))


def check(directory, path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == PIN
    w = json.loads(data)
    p, focal = selected(directory)
    src = w['direct_mm'] + [w['third_mm']]
    assert all(sq(a, b) >= 50000**2 for a, b in combinations(src, 2))
    assert all(0 < z <= 1000000 for x, y, z in src)
    h = w['step_ms']
    start, last = grid(p, h)
    tracks = [[[F(v, 10000) for v in row] for row in t] for t in w['controls_tenth_um']]

    def at(t, r):
        k, rem = divmod(t, h)
        u = rem/h
        weights = ((1-u)**3, 4-6*u*u+3*u**3, 1+3*u+3*u*u-3*u**3, u**3)
        assert start <= k <= last-3
        return [sum(a*b for a, b in zip(weights, col))/6
                for col in zip(*r[k-start:k-start+4])]

    for r, (i, z), (b, q) in zip(tracks, p.pressure, CLOCK):
        assert len(r) == last-start+1 and min(v[2] for v in r) > 0
        assert all(sq(x, y) <= (V*h)**2 for x, y in zip(r, r[1:]))
        for x, y, v in zip(r, r[1:], r[2:]):
            assert sum((l-2*m+n)**2 for l, m, n in zip(x, y, v))*10**6 <= 4*h**4
        assert all(abs(at(b+100*j*q, r)[2]-d) <= 1000 for j, d in enumerate(z, i))
    assert all(sq(x, y) <= 20000**2 for x, y in zip(*tracks))

    lines = {a[1] for a, _ in p.marks}
    maps = []
    for quartet, third in product(('ABBA', 'BABA'), (0, 2)):
        m = {i: int(i in w['use_B']) for i in lines}
        m.update({i: 'AB'.index(l) for i, l in enumerate(quartet, 2173)})
        m[2190], m[2191], m[2184] = 1, 0, third
        assert {m[i] for i in focal} == {0}
        maps.append(m)

    groups = {i: [] for i in lines}
    emissions = set()
    for pair in p.marks:
        line = pair[0][1]
        s = src[maps[0][line]]
        low, high = [], []
        for mark, r, (b, q) in zip(pair, tracks, CLOCK):
            lo, hi = (b+q*(mark[0]+u) for u in (-ERR, ERR))
            # Squared-range difference is affine. Entire reception window agrees.
            for x in r[lo//h-start:hi//h-start+4]:
                assert all(sq(x, s) == sq(x, src[m[line]]) for m in maps)
            for t, bounds in ((lo, low), (hi, high)):
                d = F(isqrt(int(sq(at(t, r), s)*10**12)), 10**6)
                bounds.append(C*t-d)
        # Round each slant down to a nanometre. C*t-range increases strictly.
        left, right = max(low), min(high)-F(1, 10**6)
        assert left < right
        e = (left+right)/2
        for mark, (b, q) in zip(pair, CLOCK):
            assert 1000000 < C*(b+q*(mark[0]-ERR))-e
            assert C*(b+q*(mark[0]+ERR))-e < 2000000
        emissions.add(e)
        groups[line].append((pair[0][0], pair[1][0], e))
    assert len(emissions) == 226
    for rows in groups.values():
        for x, y in zip(rows, rows[1:]):
            assert all(u < v for u, v in zip(x, y))
    for m in maps:
        for i, j in combinations(lines, 2):
            if m[i] != m[j]:
                continue
            l, r = groups[i], groups[j]
            assert any(l[-1][k] <= r[0][k] or r[-1][k] <= l[0][k] for k in (0, 1))
            assert l[-1][2] < r[0][2] or r[-1][2] < l[0][2]
        print(''.join('ABC'[m[i]] for i in range(2173, 2177)), '2184', 'ABC'[m[2184]],
              'focal A', len(focal), 'common pairs', len(emissions), 'error < 0.469 ms')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(*sys.argv[1:])
