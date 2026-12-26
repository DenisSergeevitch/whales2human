"""Independent mask and integer replay. Shares file pins only with the main check."""
import csv
import json
import sys
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from sample import files

T = 10**16 * 2**24  # ticks per ms. All source times and bisections are integral.
U = 10**6           # nm per mm


def tables(root):
    def read(name):
        with (root/name).open(encoding='utf-8-sig', newline='') as src:
            return list(csv.DictReader(src))

    tags = ('sw090a', 'sw090b')
    data = read('s19a.csv')
    key, events, veto = {}, {}, set()
    for tag in tags:
        stream = []
        for i, r in enumerate(data, 2):
            if r['Tag'] != tag:
                continue
            key[i] = tag, r['REC'], r['Bout']
            events[i] = []
            value = Decimal(r['TsTo'])
            for j in range(int(r['nClicks'])):
                if j:
                    dt = Decimal(r.get(f'ICI{j}') or 0)
                    if not dt.is_finite() or dt <= 0:
                        break
                    value += dt
                t = value * 1000 * T
                assert t == int(t)
                events[i].append(int(t))
                stream.append((int(t), i))
        stream.sort()
        for k, (t, i) in enumerate(stream):
            j = k + 1
            while j < len(stream) and stream[j][0] <= t+T:
                if i != stream[j][1]:
                    veto.update((stream[k], stream[j]))
                j += 1

    links = []
    for r in read('pairs.csv'):
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(tags):
            i, j = int(r['line']), int(r['other_line'])
            links.append((i, j) if key[i][0] == tags[0] else (j, i))
    freq = Counter(i for pair in links for i in pair)
    for a, b in [(2092, 2377), (2173, 2460)]:
        chosen = []
        for i, j in sorted(links):
            if freq[i] != 1 or freq[j] != 1 or key[i] != key[a] or key[j] != key[b]:
                continue
            x, y = events[i], events[j]
            edges = [(l, k) for l, k in product(range(len(x)), range(len(y)))
                     if abs(x[l]-x[0]-y[k]+y[0]) <= T]
            for l, k in edges:
                if sum(m == l or n == k for m, n in edges) == 1:
                    if (x[l], i) not in veto and (y[k], j) not in veto:
                        chosen.append((x[l], y[k]))
        yield a, chosen


def deboor(controls, x, d):
    """Coordinates in tenths of mm, denominator 6*d**3."""
    p = controls[:]
    for k in (3, 2, 1):
        for j in range(3, 3-k, -1):
            w = x+(3-j)*d
            p[j] = tuple((k*d-w)*a+w*b for a, b in zip(p[j-1], p[j]))
    return p[3]


def replay(root, w, pairs):
    step = w['step_ms']
    source = w['source_mm']
    assert step == 500 and 0 < source <= 10**6
    h = step*T
    den = 60*h**3
    lags = [b-a for a, b in pairs]
    offsets = (0, (min(lags)+max(lags))//2)
    intervals = [[] for _ in pairs]
    for tag, times in enumerate(zip(*pairs)):
        lo = (min(times)-T//2)//(100*T)
        hi = -(-(max(times)+T//2)//(100*T))
        base = lo*100//step
        curve = w['controls_tenth_mm'][tag]
        assert len(curve) == hi*100//step-base+4
        assert all(r >= 5_000_000 and z >= 10 for r, z in curve)
        assert all(r*r+(10*source+z)**2 <= 20_000_000**2 for r, z in curve)
        for j, limit in ((1, 50*step), (2, step**2//50)):
            diff = np.diff(np.array(curve, dtype=object), n=j, axis=0)
            assert max(x*x+y*y for x, y in diff) <= limit**2

        def point(t):
            knot, x = divmod(t, h)
            assert 0 <= knot-base <= len(curve)-4
            return deboor(curve[knot-base:knot-base+4], x, h)

        letter = 'ab'[tag]
        src = loadmat(root/f'sw15_090{letter}prh10.mat', variable_names=['p', 'fs'])
        pressure = src['p'].ravel()
        assert src['fs'].item() == 10 and 30 < lo <= hi < [368510, 324230][tag]
        for k in range(lo, hi+1):
            _, z = point(100*k*T)
            num, div = float(pressure[k]).as_integer_ratio()
            assert abs(z*div-1000*num*den) <= 1000*den*div

        for i, t in enumerate(times):
            endpoints = []
            for sign in (-1, 1):
                tick = t + sign*(T//2)
                r, z = point(tick)
                z = source*den + (z if i in w['returns'][tag] else -z)
                sq = r*r+z*z
                assert 0 < sq <= (2_000_000*den)**2
                distance = isqrt((sq*U**2)//den**2) + (sign == 1)
                endpoints.append(1500*(tick-offsets[tag])*U-distance*T)
            intervals[i].append(endpoints)
    chosen = []
    for (l1, h1), (l2, h2) in intervals:
        left, right = max(l1, l2), min(h1, h2)
        value = round(Fraction(left+right, 2*T))
        assert left < value*T < right
        chosen.append(value)
    assert len(set(chosen)) == len(pairs)
    ordered = sorted(chosen)
    smallest = min(y-x for x, y in zip(ordered, ordered[1:]))
    print('returns', sum(map(len, w['returns'])), 'distinct emissions', len(set(chosen)),
          'min gap ms', f'{smallest/(1500*U):.9f}')


def main(root):
    files(root)
    for first, pairs in tables(root):
        assert len(pairs) == {2092: 156, 2173: 226}[first]
        for v in (5, 10):
            faults = []
            for (i, (x, y)), (j, (a, b)) in combinations(enumerate(pairs), 2):
                q = 1500*(abs(x-y-a+b)-2*T)-v*(abs(x-a)+abs(y-b)+2*T)
                if q > 0:
                    faults.append((q, i, j))
            worst, i, j = max(faults, key=lambda z: z[0])
            print(first, 'speed', v, 'conflicts', len(faults), 'indices', i, j,
                  'excess ms', f'{worst/(1500*T):.9f}')
        for n in ([3] if first == 2092 else [15, 14]):
            file = Path(__file__).with_name(f'{first}-{n}.json')
            replay(root, json.loads(file.read_text()), pairs)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with localcontext() as ctx:
        ctx.prec = 80
        main(Path(sys.argv[1]))
