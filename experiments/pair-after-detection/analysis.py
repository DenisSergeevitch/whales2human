"""Recompute the comparisons in the adjacent plan from the pinned release."""

from itertools import product
from fractions import Fraction
import re
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('overlap-loss/output.txt',
            '097e280d1bf08bfdaaf7b16ca623798ba1924687f4f75e134c0164e75f4c111a')


def possible(rate, n):
    return [k for k in range(n+1) if abs(Fraction(k, n) - Fraction(rate)) <= Fraction(1, 2000)]


def margins(n, pair, host, donor):
    low, high, loose = [], [], []
    for p, h, d in product(*(possible(x, n) for x in [pair, host, donor])):
        # At least h+d-n trials had both individual detections.
        lo, hi = max(h+d-n, p)-p, min(h, d)-p
        loose.append(max(0, h+d-n-p))
        cells = []
        for neither in range(n+1):
            both = h + d - n + neither
            if both >= p and min(h-both, d-both) >= 0:
                cells.append(both-p)
        if lo > hi:
            assert not cells
            continue
        assert cells == list(range(lo, hi+1))
        low.append(lo)
        high.append(hi)
    if not low:
        raise ValueError('inconsistent margins')
    return min(low), max(high), min(loose)


print('group lag N lower upper lower-without-nesting')
by = {}
for row in rows:
    if 'pair kept' not in row:
        continue
    group, lag = row.split(':')[0].split(',')
    n, p, h, d = re.findall(r'[0-9.]+', row)
    bounds = margins(int(n), p, h, d)
    by[group.strip(), lag.strip()] = [100*x/int(n) for x in bounds]
    print(group.strip(), lag.strip(), n, *bounds)
assert len(by) == 6
for g in ('close', 'wide', 'groups'):
    near, local = by[g, 'near'], by[g, 'local']
    print(g, 'near minus local in points', round(near[0]-local[1], 4),
          round(near[1]-local[0], 4))
    print('minimum near percent without', g,
          round(min(x[0] for (k, lag), x in by.items() if k != g and lag == 'near'), 4))
