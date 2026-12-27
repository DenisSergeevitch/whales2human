"""Check primary joint results with rational bounds on each projected reading.

No fitting or angular functions. The only shared code reads and pins files.
The rounded center and weights in primary.txt are proposals to be checked.
"""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys

from inputs import tag_data

S = 10**15
DISPLAY = 10**10


def root(x, scale=S):
    return F(isqrt(int(x * scale**2)), scale)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def enclose(a, m):
    a, m = [list(map(F.from_float, v)) for v in (a, m)]
    q2 = dot(a, a)
    d = dot(a, m)
    r2 = d*d/dot(m, m)
    # Independently use squared lengths and dot products.
    x, z = root(r2), root(q2-r2)
    left = x if d >= 0 else -x-F(1, S)
    return q2, (left, z)


def verify(aa, mm, center, weights, i, j):
    assert set(weights) <= set(range(i, j+1)) and min(weights.values()) > 0
    assert len(center) == 2 and j < len(aa)
    a, b, worst = F(0), [F(0), F(0)], F(0)
    for k in range(i, j+1):
        q2, lo = enclose(aa[k], mm[k])
        high = [x+F(1, S) for x in lo]
        bound = sum(max((x-y)**2, (z-y)**2) for x, z, y in zip(lo, high, center))/q2
        worst = max(worst, bound)
        if k in weights:
            v = weights[k]/q2
            a += v
            for h in (0, 1):
                b[h] += v*lo[h]
    # Minimum of the weighted sum of squared losses, normalized by sum weights.
    b2 = sum(max(x*x, (x+a/S)**2) for x in b)
    low = root(max(F(0), 1-b2/(a*sum(weights.values()))), DISPLAY)
    upper = root(worst, DISPLAY)+F(1, DISPLAY)
    assert 0 <= low <= upper < 1 and upper-low < F(1, 10**8)
    return low, upper


def main(data):
    source = Path(__file__).with_name('primary.txt').read_text()
    blocks = source.split('window ')[1:]
    ranges = {('2092', 'a'): (123899, 125283), ('2173', 'a'): (290703, 291851),
              ('2092', 'b'): (109401, 110785), ('2173', 'b'): (276206, 277354)}
    previous = None
    for block in blocks:
        header, scores, y, indices, weights = block.splitlines()[:5]
        key, tag, _, size = header.split()
        if tag != previous:
            aa, mm, _ = tag_data(data, tag)
            previous = tag
        i, j = ranges.pop((key, tag[-1]))
        assert tag[:8] == 'sw15_090' and int(size) == j-i+1
        center = list(map(F, y.split()[1:]))
        lam = dict(zip(map(int, indices.split()[1:]), map(F, weights.split()[1:]), strict=True))
        low, high = verify(aa, mm, center, lam, i, j)
        assert low <= F(scores.split()[-1]) <= high
        print(tag, key, f'{float(low):.10f} <= J <= {float(high):.10f}')
    assert not ranges


if __name__ == '__main__':
    main(*sys.argv[1:])
