"""Check pulse-anchor outcomes independently from the two external CSVs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from math import fsum
from pathlib import Path
import sys

GRID = tuple(range(-20, 21))
CASES = (2184, 2185, 2187)


def read(p, digest):
    assert sha256(p.read_bytes()).hexdigest() == digest
    with p.open(encoding='utf-8-sig', newline='') as handle:
        return list(DictReader(handle))


def build(root):
    rows = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = [(int(r['line']), int(r['other_line'])) for r in pairs if r['table'] == 'S19A']
    tags = {i: r['Tag'] for i, r in enumerate(rows, 2)}
    streams, series = defaultdict(list), {}
    for i, row in enumerate(rows, 2):
        t = D(row['TsTo'])*1000
        seq = []
        for j in range(1, int(row['nClicks'])+1):
            if j > 1:
                dt = D(row[f'ICI{j-1}'] or '0')
                if not dt.is_finite() or dt <= 0:
                    break
                t += dt*1000
            seq.append((t, D(row[f'IPI{j}'] or '0')))
            streams[tags[i]].append((t, i))
        if len(seq) == int(row['nClicks']):
            series[i] = seq
    for v in streams.values():
        v.sort()

    def alone(i, t):
        s = streams[tags[i]]
        return all(j == i for _, j in s[bisect_left(s, (t-1,)):bisect_right(s, (t+1, sys.maxsize))])

    def usable(i, t, v):
        return v.is_finite() and 1 <= v <= 10 and alone(i, t)

    def ticks(x):
        return int((120*x).to_integral_value(rounding=ROUND_HALF_UP))

    per = Counter((i, tags[j]) for a, b in links for i, j in [(a, b), (b, a)])
    overall = Counter(i for ab in links for i in ab)
    for a, b in links:
        day = tags[a][:-1]
        assert tags[b][:-1] == day
        if per[a, tags[b]] != 1 or per[b, tags[a]] != 1:
            continue
        if a not in series or b not in series or len(series[a]) != len(series[b]) or len(series[a]) < 3:
            continue
        times, delay, values = [], [], {}
        for j, ((t, x), (u, y)) in enumerate(zip(series[a], series[b])):
            times.append(t+u)
            delay.append(u-t)
            if usable(a, t, x) and usable(b, u, y):
                values[j] = (ticks(x), ticks(y), min(x, y))
        span = max(delay)-min(delay)
        yield day, a, b, overall[a] == overall[b] == 1, times, delay, values, span


def average(xs):
    v = list(xs)
    return fsum(v)/len(v)


def residuals(t, d, p):
    keys = list(p)
    triples = [j for j in keys if j-1 in p and j+1 in p]
    if not triples:
        return
    dist = [p[j][1]-p[j][0] for j in keys]
    observations = []
    for j in triples:
        l, r = t[j]-t[j-1], t[j+1]-t[j]
        def bend(a, b, c):
            return float(((b-a)*r - (c-b)*l)/(l+r))
        dt = bend(*d[j-1:j+2])
        shifts = [bend(dist[k-1], dist[k], dist[(k+1) % len(keys)])/120
                  for k in range(len(keys))]
        k = keys.index(j)
        observations.append((dt, shifts[k], shifts[:k]+shifts[k+1:]))
    direct, rotated = {}, {}
    for k in GRID:
        direct[k] = average(abs(dt+v*k/20) for dt, v, _ in observations)
        rotated[k] = average(abs(dt+v*k/20) for dt, _, w in observations for v in w)
    return len(triples), direct, rotated


def audit(src, flag):
    grouped, hits = defaultdict(list), defaultdict(Counter)
    for day, a, b, unique, times, delay, values, span in src:
        if flag == 'global' and not unique or flag == 'no090' and day == 'sw090':
            continue
        if span > (1 if flag == 'tight' else 10):
            continue
        v = {j: g for j, g in values.items() if flag != 'high' or g[2] > D('2.72')}
        test = residuals(times, delay, v)
        if flag == 'main' and a in CASES:
            print('focus', a, b, 'span ms', span, 'available', len(delay),
                  'valid ordinals', [i+1 for i in v])
            print('  relative lag ms', ' '.join(f'{d-delay[0]:.7f}' for d in delay))
            if test:
                n, observed, decoy = test
                print('  windows c0 +1 -1 rotated+1', n,
                      *(f'{x:.9f}' for x in (observed[0], observed[20], observed[-20], decoy[20])))
            for i, (x, y, _) in v.items():
                m, n = sorted((x, y))
                print('  position, abs gaps in ticks: original, /2, /3, ratio',
                      i+1, n-m, abs(n-2*m)/2, round(abs(n-3*m)/3, 4), round(n/m, 5))
        if test is None:
            continue
        grouped[day].append(test)
        for x, y, _ in v.values():
            m, n = sorted((x, y))
            hits[day].update(total=1, one=int(n-m <= 12), two=int(abs(n-2*m) <= 24),
                             loose=int(19*m <= 10*n <= 21*m), three=int(abs(n-3*m) <= 36))
    print(flag, 'links triplets c0 +1 -1 rotated+1, trained c, held, held rotated')
    loss, ctrl = {}, {}
    for day, g in sorted(grouped.items()):
        loss[day] = {i: average(t[1][i] for t in g) for i in GRID}
        ctrl[day] = {i: average(t[2][i] for t in g) for i in GRID}
    allscores = {}
    for day in loss:
        def key(i):
            return (round(average(loss[j][i] for j in loss if j != day), 12), abs(i), i)
        c = min(GRID, key=key)
        m = loss[day]
        allscores[day] = m[0], m[20], m[-20], ctrl[day][20], c/20, m[c], ctrl[day][c]
        print(day, len(grouped[day]), sum(t[0] for t in grouped[day]),
              *(f'{z:.9f}' for z in allscores[day]))
        if flag == 'main':
            print('  clicks, agree, half, loose, third',
                  *(hits[day][k] for k in ('total', 'one', 'two', 'loose', 'three')))
    print('means excluding c', *(f'{average(v):.9f}' for j, v in enumerate(zip(*allscores.values())) if j != 4))
    if flag == 'main':
        for d in loss:
            cols = [average(v) for v in zip(*(row for k, row in allscores.items() if k != d))]
            print('  drop', d, 'held minus 0, held minus shifted',
                  f'{cols[5]-cols[0]:.9f}', f'{cols[5]-cols[6]:.9f}')


if __name__ == '__main__':
    data = list(build(Path(sys.argv[1])))
    for panel in ('main', 'tight', 'high', 'no090', 'global'):
        audit(data, panel)
