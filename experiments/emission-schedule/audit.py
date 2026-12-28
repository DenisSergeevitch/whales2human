"""Rebuild links, pressure and schedules independently. Use inward rounding for positive cases."""
import csv
import json
import sys
from collections import Counter, deque
from decimal import Decimal as D, localcontext
from itertools import combinations, product
from math import isqrt
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from sample import files

T = 10**24    # source units per ms
Q = 10**9     # finer potentials per ms
GRID = 10**6  # plan ticks per ms


def ceil_div(x, y):
    return -(-x//y)


def tables(root):
    """Adapt the alternate #3379 event reader."""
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
            value = D(r['TsTo'])
            for j in range(int(r['nClicks'])):
                if j:
                    dt = D(r.get(f'ICI{j}') or 0)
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
                        chosen.append((x[l], y[k], i, j))
        yield a, chosen


def caps(root, events):
    heights = []
    for side, letter in enumerate('ab'):
        src = loadmat(root/f'sw15_090{letter}prh10.mat', variable_names=['p', 'fs'])
        pressure = src['p'].ravel()
        assert src['fs'].item() == 10 and np.isfinite(pressure).all()
        limits = []
        for row in events:
            index = row[side]//(100*T)
            assert 30 < index-10 and index+10 < [368510, 324230][side]
            value = max(float(pressure[k]) for k in range(index-10, index+11))
            a, b = value.as_integer_ratio()
            limits.append(max(0, ceil_div(1000*a, b))+2010)
        heights.append(limits)
    return heights


def feasible(arcs):
    """Relax a queue of changed nodes. Check every inequality on the result."""
    n = len(arcs)
    work = deque(range(n))
    pending = [True]*n
    v, depth = [0]*n, [0]*n
    while work:
        i = work.popleft()
        pending[i] = False
        for j, c in arcs[i]:
            if v[j] > v[i]+c:
                v[j] = v[i]+c
                depth[j] = depth[i]+1
                assert depth[j] < n, 'negative cycle'
                if not pending[j]:
                    work.append(j)
                    pending[j] = True
    assert all(v[j]-v[i] <= c for i, nbrs in enumerate(arcs) for j, c in nbrs)
    return v


def verify(events, z, record):
    """Emission times and *negative* delays. Restrict to strictly separate emissions."""
    ids = [i for i, (_, _, a, b) in enumerate(events) if a != record['omit']]
    ids.sort(key=lambda k: (events[k][0], k))
    n = len(ids)
    arcs = [[] for _ in range(5*n)]
    images = [set(record[k]) for k in ('A', 'B')]
    assert all(r <= set(ids) for r in images)
    floor = record['floor_ticks']//1000 * (Q//1000)

    def constraint(i, j, low, high):
        assert low <= high
        arcs[i].append((j, high))
        arcs[j].append((i, -low))

    for k, i in enumerate(ids):
        for s in (0, 1):
            t = events[i][s]
            d = k+n*(2*s+1)
            constraint(d+n, d, 0, 2*z[s][i]*Q//1490)
            picked = d+n*(i in images[s])
            constraint(picked, k, ceil_div(t*Q, T)-Q//2, t*Q//T+Q//2)
    for k, l in combinations(range(n), 2):
        i, j = ids[k], ids[l]
        gaps = [events[j][s]-events[i][s] for s in (0, 1)]
        assert all(x % 10000 == 0 for x in gaps)
        error = T+max(map(abs, gaps))//10000
        H = []
        for s, dt in enumerate(gaps):
            a, b = dt-error, dt+error
            cross = 4*z[s][i]*z[s][j]*T**2
            # Lower square roots narrow the admissible interval and delay changes.
            low, high = 10*abs(a), 10*abs(b)
            if i in images[s] and j not in images[s]:
                high = isqrt(high**2+cross)
            if j in images[s] and i not in images[s]:
                low = isqrt(low**2+cross)
            constraint(k, l, max(floor, ceil_div((1500*a-low)*Q, 1510*T)),
                       (1500*b+high)*Q//(1490*T))
            t = abs(dt)+error
            H.append(1500*t+isqrt(100*t*t+cross))
        for s, dt in enumerate(gaps):
            rate = abs(dt)//10000
            cap = ((20*min(H)+rate*1490**2)*Q)//(1490**2*T)
            for path in (0, 1):
                base = n*(2*s+1+path)
                constraint(k+base, l+base, -cap, cap)
    v = feasible(arcs)
    assert all(v[k+1]-v[k] >= floor for k in range(n-1))
    print(record['case'], n, 'distinct emissions, inward grid ms', f'{floor/Q:.3f}')
    return set(ids), floor*1000//Q


def upper(events, z, first, second, tag):
    """Bound either order, ignoring label choices. Rule out a copy before applying a floor."""
    i, j = first, second
    gaps = [abs(events[j][s]-events[i][s]) for s in (0, 1)]
    assert max(gaps)%10000 == 0
    e = T+max(gaps)//10000
    t = gaps[tag]
    zi, zj = z[tag][i], z[tag][j]

    def image(a):
        rad = (10*a)**2 + 4*zi*zj*T*T
        divisor = T//10**9
        x = isqrt(rad)//divisor
        return (x+int((x*divisor)**2 < rad))*divisor

    # Positive lower bound even after rounding. The opposite order has a negative upper bound.
    assert (1500*(t-e)-image(t-e))*GRID > 1510*T
    bound = ceil_div((1500*(t+e)+image(t+e))*GRID, 1490*T)
    print('indices', first, second, 'tag', 'AB'[tag], 'caps mm', zi, zj,
          'gap ms', f'{t/T:.4f}', 'error ms', f'{e/T:.8f}', 'upper ticks', bound)
    return {i, j}, bound//1000


def main(root):
    files(root)
    records = json.loads(Path(__file__).with_name('schedules.json').read_text())
    for first, events in tables(root):
        assert (len(events), len({e[2] for e in events})) == {2092: (156, 34), 2173: (226, 42)}[first]
        z = caps(root, events)
        positives = [verify(events, z, r) for r in records if r['first'] == first]
        if first == 2092:
            continue
        limits = [upper(events, z, 33, 37, 1), upper(events, z, 117, 120, 0)]
        omitted = [None]+sorted({e[2] for e in events})
        passed = []
        lines = Path(__file__).with_name('omissions.txt').read_text().splitlines()[1:]
        for row, drop in zip(lines, omitted, strict=True):
            columns = row.split()
            active = {i for i, e in enumerate(events) if e[2] != drop}
            lo = max(g for subset, g in positives if subset >= active)
            hi = min(g for subset, g in limits if subset <= active)
            assert lo == hi == int(D(columns[5])*1000)
            assert columns[0] == str(drop) and int(columns[2]) == len(active)
            assert lo*1000 >= 17173325 or (hi+1)*1000 < 17173325
            assert (columns[-1] == 'pass') == (lo*1000 >= 17173325)
            if lo*1000 >= 17173325:
                passed.append(drop)
        print('certified grid ceilings', len(lines), 'reference passes', *passed)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with localcontext() as ctx:
        ctx.prec = 80
        main(Path(sys.argv[1]))
