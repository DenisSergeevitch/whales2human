"""Separate recount and integer geometry. Only file pins come from the main reader."""
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations, product, pairwise
from math import isqrt
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from calibration import DIGEST
from sample import files

T = 10**20  # ticks per local ms
U = 10**6   # nm per mm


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
    controls = [len(recount(sets, 1449720+k*1000)[0]) for k in (-60, -30, -10, 10, 30, 60)]
    b, q, count = fit(votes)
    assert len(votes) >= 4 and max(controls) < len(votes) and abs(q-1)*10**6 <= 50
    deleted = [fit(votes[:i]+votes[i+1:])[:2] for i in range(len(votes))]
    rates = [float((r-1)*10**6) for _, r in deleted]
    print('outside windows', *map(len, sets), 'common', n, 'votes', len(votes),
          'edges', sum(w for x, y, w in votes), 'long pairs', count, 'decoys', *controls)
    print('clock exact', b, q)
    print('block deletions', len(deleted), 'ppm', f'{min(rates):.9f}', f'{max(rates):.9f}')
    cuts = [i for i, (a, c) in enumerate(pairwise(votes), 1) if c[0]-a[0] >= 3600000]
    groups = [fit(votes[:i]+votes[j:])[:2] for i, j in pairwise([0]+cuts+[len(votes)])]
    return (b, q), deleted, groups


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


def deboor(controls, x, d):
    """Coordinates in tenths of mm, denominator 6*d**3."""
    p = controls[:]
    for k in (3, 2, 1):
        for j in range(3, 3-k, -1):
            w = x+(3-j)*d
            p[j] = tuple((k*d-w)*a+w*b for a, b in zip(p[j-1], p[j]))
    return p[3]


def pressure(root):
    data = []
    for letter in 'ab':
        names = ['p', 'fs']
        src = loadmat(root/f'sw15_090{letter}prh10.mat', variable_names=names)
        assert src['fs'].item() == 10 and np.isfinite(src['p']).all()
        data.append(src['p'].ravel())
    return data


def screen(cases, depth, clock, groups):
    """Decimal roots of the original quadratic. Check margins far above roundoff."""
    b, q = clock
    data = []
    for a, events in cases:
        for j, (x, y, i, k) in enumerate(events):
            data.append(((a, j, i, k), D(x)/T, D(y)/T))

    def bounds(rate, d, omit=None, first=None):
        scale = D(rate.numerator)/rate.denominator
        limits = []
        for label, x, y in data:
            if label[2] == omit or first and label[0] != first:
                continue
            z = []
            for seq, t, r in zip(depth, (x, y), (1, scale)):
                k = int(t//100)
                z.append(min((D.from_float(float(seq[u]))+1)*1000
                             + 5*r*(abs(t-100*u)+D('.5')) for u in (k, k+1)))
            # Positive quadratic root plus the two timestamp budgets.
            aa, bb, cc = 1500**2-25, -10*d, -d*d-4*z[0]*z[1]
            w = ((bb*bb-4*aa*cc).sqrt()-bb)/(2*aa)+(1+scale)/2
            limits.append((x-scale*y, w, label))
        left = max((c-w, t) for c, w, t in limits)
        right = min((c+w, t) for c, w, t in limits)
        return left[0], right[0], left[1], right[1]

    lines = Path(__file__).with_name('bounds.txt').read_text().splitlines()[1:]
    omitted = sorted({label[2] for label, x, y in data})
    assert len(lines) == 77 and len(omitted) == 76
    for row, omit in zip(lines, [None]+omitted):
        key, lo, hi, i, j = row.split()
        assert str(omit) == key and int(hi) == int(lo)+1
        l, h, s, t = bounds(1, int(lo), omit)
        assert l-h > D('1e-15') and int(lo) >= 20000
        assert [s, t] == [tuple(map(int, v.split(','))) for v in (i, j)]
        l, h, _, _ = bounds(1, int(hi), omit)
        assert h-l > D('1e-15')
    print('constant brackets and limiting pairs', len(lines))
    for name, r in [('constant', 1), ('fitted', q), ('reversed', 2-q)]:
        lo, hi, s, t = bounds(r, 20000)
        print(name, '20m', f'{lo:.9f}', f'{hi:.9f}', s, t)
    x = D(b.numerator)/b.denominator
    for first, _ in cases:
        a, d = -1, 20000
        while d-a > 1:
            c = (d+a)//2
            lo, hi, _, _ = bounds(q, c, first=first)
            if lo <= x <= hi:
                d = c
            else:
                a = c
        lo, hi, _, _ = bounds(q, d, first=first)
        assert lo+D('1e-15') < x < hi-D('1e-15')
        if d:
            lo, hi, _, _ = bounds(q, d-1, first=first)
            assert max(lo-x, x-hi) > D('1e-15')
        print('fixed map', first, 'first surviving whole mm', d)
    for intercept, slope in groups:
        lo, hi, _, _ = bounds(slope, 20000)
        x = D(intercept.numerator)/intercept.denominator
        print('group omitted ppm', f'{float((slope-1)*10**6):.9f}',
              '20m margin ms', f'{min(x-lo, hi-x):.9f}')


def location(track, t):
    base, step, curve = track
    knot, u = divmod(t/step, 1)
    assert 0 <= knot-base <= len(curve)-4
    d = u.denominator
    r, z = deboor(curve[knot-base:knot-base+4], u.numerator, d)
    return F(r, 60*d**3), F(z, 60*d**3)


def joint(tracks, clocks, domain, n):
    """Reconstruct each cubic hull from samples at thirds. Use the cosine rule."""
    assert type(n) is int and n >= 1
    left, right = domain
    times = {left, right}
    for (base, step, curve), (b, q) in zip(tracks, clocks):
        for k in range(len(curve)-3):
            t = b+q*(base+k)*step
            if left < t < right:
                times.add(t)

    def sample(t):
        return [coord for track, (b, q) in zip(tracks, clocks)
                for coord in location(track, (t-b)/q)]

    def squared(v):
        a, z, u, w = v
        return (a-u)**2+(z-w)**2+4*a*u/(1+n*n)

    def hull(a, b, c, d):
        x, y = 27*b-8*a-d, 27*c-8*d-a
        return (2*x-y)/18, (2*y-x)/18

    a = left
    start = sample(a)
    peak = squared(start)
    for d in sorted(times)[1:]:
        end = sample(d)
        points = (start, sample((2*a+d)/3), sample((a+2*d)/3), end)
        u, v = zip(*(hull(*seq) for seq in zip(*points)))
        peak = max(peak, squared(end), squared(u), squared(v))
        a, start = d, end
    assert peak <= 20000**2
    return peak


def replay(w, events, depth, clock):
    """Check bounds before deciding whether each possible emission interval overlaps."""
    b, q = clock
    clocks = ((F(0), F(1)), (b, q))
    source, step = w['source_mm'], w['step_ms']
    assert type(source) is int and 0 < source <= 10**6 and step in (500, 250)
    times = [list(F(t, T) for t in side) for side in list(zip(*events))[:2]]
    left = min(b+q*(min(t)-F(1, 2)) for t, (b, q) in zip(times, clocks))
    right = max(b+q*(max(t)+F(1, 2)) for t, (b, q) in zip(times, clocks))
    tracks, intervals = [], [[] for _ in events]
    for side, (seq, (b, q)) in enumerate(zip(times, clocks)):
        start = (min(seq)-F(1, 2))//100-1
        stop = -(-(max(seq)+F(1, 2))//100)+1
        assert 30 < start < stop < (368510, 324230)[side]
        assert b+q*start*100 <= left < right <= b+q*stop*100
        curve = w['controls_tenth_mm'][side]
        assert len(curve) == stop*100//step-start*100//step+4
        assert all(r > 0 and z >= 10 and r*r+(10*source+z)**2 <= 20_000_000**2
                   for r, z in curve)
        for j, limit in ((1, 50*step*q), (2, (step*q)**2/50)):
            diff = np.diff(np.array(curve, dtype=object), n=j, axis=0)
            assert max(x*x+y*y for x, y in diff) <= limit**2
        track = (start*100//step, step, curve)
        tracks.append(track)
        for k in range(start, stop+1):
            _, z = location(track, F(100*k))
            assert abs(z-1000*F(float(depth[side][k]))) <= 1000
        images = w['returns'][side]
        assert sorted(set(images)) == images and set(images) <= set(range(len(events)))
        for i, t in enumerate(seq):
            bounds = []
            for sign in (-1, 1):
                tick = t+F(sign, 2)
                r, z = location(track, tick)
                sq = U**2*(r*r+(source+(z if i in images else -z))**2)
                dist = isqrt(sq.numerator//sq.denominator) + (sign > 0)
                bounds.append(1500*U*(b+q*tick)-dist)
            intervals[i].append(bounds)
    peak = joint(tracks, clocks, (left, right), w['bearing_den'])
    chosen, failed = [], 0
    for (l1, h1), (l2, h2) in intervals:
        lo, hi = max(l1, l2), min(h1, h2)
        if lo > hi+2:
            failed += 1
            continue
        value = round((lo+hi)/2)
        assert lo < value < hi
        chosen.append(value)
    if failed:
        return failed, peak, None
    assert len(set(chosen)) == len(events)
    seq = sorted(chosen)
    return 0, peak, min(y-x for x, y in zip(seq, seq[1:]))/(1500*U)


def main(root):
    files(root)
    cases = list(tables(root))
    assert [(len({i for x, y, i, k in e}), len(e)) for a, e in cases] == [(34, 156), (42, 226)]
    clock, deleted, groups = registration(root/'clall.txt')
    depths = pressure(root)
    screen(cases, depths, clock, groups)
    for a, rows in cases:
        for name in (['2092'] if a == 2092 else ['2173', '2173-alt']):
            w = json.loads(Path(__file__).with_name(name+'.json').read_text())
            assert w['first'] == a
            errors, peak, gap = replay(w, rows, depths, clock)
            assert errors == 0
            um = (D(peak.numerator)*10**6/peak.denominator).sqrt()
            print(name, 'distinct emissions', len(rows), 'min gap ms', f'{gap:.9f}',
                  'separation upper um', int(um.to_integral_value(rounding='ROUND_CEILING')))
            tests = {alt: replay(w, rows, depths, alt)[0] for alt in set(deleted)}
            counts = [tests[alt] for alt in deleted]
            print('failures per block deletion', *counts,
                  'distinct maps passing', list(tests.values()).count(0), '/', len(tests))
            print('disjoint per group deletion', *(replay(w, rows, depths, g)[0] for g in groups))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with localcontext() as ctx:
        ctx.prec = 80
        main(Path(sys.argv[1]))
