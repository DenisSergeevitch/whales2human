"""Rebuild paired controls from integer-indexed data, without importing the first analysis."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def read(directory):
    table = defaultdict(dict)
    name = 'dswp-2014-2016-retagged-maor-2025.csv'
    with (directory/name).open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n, t = int(r['nClicks']), D(r['TsTo'])
            g = [D(r['ICI'+str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
            role = {'1.0': 1, '0.0': 0}.get(r['Focal'], -1)
            if not r['Whale'] or role != int(r['Whale'] == '1'):
                role = -1
            table[r['Tag'][2:]][i] = (t, g, role, t+sum(g), t+D(r['Duration']))
    return table


def matches(x, y, d):
    if any(not any(v[2] == 1 for v in rows.values()) for rows in (x, y)):
        return []
    adjacent, dual, found = Counter(), set(), []
    for i, (s, g, a, end, _) in x.items():
        for j, (t, h, b, finish, _) in y.items():
            if not g or len(g) != len(h) or max(abs(v-w) for v, w in zip(g, h)) > D('.002'):
                continue
            if min(g+h) <= 0:
                continue
            if a == b == 1:
                dual.update([i, j])
            if max(abs(t-s-d), abs(finish-end-d)) > D('.5'):
                continue
            adjacent.update([i, j])
            if a == 1 and b == 0:
                found.append((i, j, end, finish+1))
    return sorted([row for row in found if row[0] not in dual and
                   adjacent[row[0]] == adjacent[row[1]] == 1], key=lambda v: v[3])


def sensor(root, tag, records):
    path = next(root.glob(f'sw??_{tag}prh10.mat'))
    a = loadmat(path, variable_names=['head', 'p', 'pitch'], squeeze_me=True)
    stop = dict(zip(['119a', '119b', '078a', '090b'], [33440, 31590, 35570, 32455]))
    p, v, h = [a[s][:10*stop.get(tag, 99999)] for s in ['p', 'pitch', 'head']]
    unit = np.column_stack([np.cos(v)*np.cos(h), np.cos(v)*np.sin(h), np.sin(v)])
    bad = np.r_[0, np.cumsum(~np.isfinite(p*unit[:, 0]))]
    swing = np.full(len(p), np.nan)
    chord = np.linalg.norm(unit[80:]-unit[:-80], axis=1)
    swing[80:] = np.rad2deg(2*np.arcsin(np.minimum(1, chord/2)))
    intervals = [(v[0], v[4]) for v in records.values()]

    def at(t, move, future):
        j = int((t+move)*10)
        right = j+future
        if j < 160 or right >= len(p) or bad[right+1] != bad[j-160]:
            return
        if move and any(a <= t+move and b >= t+move-3 for a, b in intervals):
            return
        return p[j], p[j]-p[j-80], swing[j-80], swing[j], swing[right]
    return at


def cost(r, s):
    if s is None or abs(s[0]-r[0]) > max(5, abs(r[0])/4):
        return np.inf
    if (r[1] > 2.4) != (s[1] > 2.4) or (r[1] < -2.4) != (s[1] < -2.4):
        return np.inf
    return abs(log((1+r[3])/(1+s[3])))+abs(r[1]-s[1])/5


def controls(root, data, a, b, offset):
    A, B = sensor(root, a, data[a]), sensor(root, b, data[b])
    last = -100
    for i, j, s, t in matches(data[a], data[b], D(offset)):
        if t-last < 8:
            continue
        u, v = A(s, 0, 0), B(t, 0, 80)
        if u is None or v is None:
            continue
        last = t
        pool = []
        for dt in range(10, 61):
            for shift in (-dt, dt):
                w = B(t, shift, 80)
                c = cost(u, A(s, shift, 0))+cost(v, w)
                if np.isfinite(c):
                    pool.append((c, shift, w))
        if pool:
            yield i, j, t, v, sorted(pool, key=lambda x: x[0])


def measure(root, logfile):
    published, totals = {}, {}
    decisions = defaultdict(list)
    for line in logfile.read_text().splitlines():
        if line.startswith('result both-'):
            fields = line.split()
            totals[fields[1][5:]] = list(map(float, fields[2:-1]))
        if line.startswith('case '):
            u = line.split()
            key = int(u[3]), int(u[4])
            assert key not in published
            published[key] = u
    n = len(published)
    data, matrix = read(root), defaultdict(list)
    assert not matches(data['133a'], data['133b'], D('-109.238'))
    assert not matches(data['133b'], data['133a'], D('109.238'))
    for a, b, d in [('119a', '119b', '-1870.161'), ('078a', '078c', '-2466.838'),
                    ('090a', '090b', '-1449.715'), ('091a', '091b', '-2000.202')]:
        if a == '091a' and 'later' not in totals:
            continue
        for x, y, gap in ((a, b, d), (b, a, d[1:])):
            for i, j, t, v, pool in controls(root, data, x, y, gap):
                row = published.pop((i, j))
                assert int(row[6]) == pool[0][1] and abs(float(row[5])-float(t)) < 1e-6
                assert np.allclose([*v[2:], *pool[0][2][2:]], list(map(float, row[8:14])),
                                   atol=1e-6, rtol=0)
                outcomes = []
                for pred in (lambda k: True, lambda k: k < 0, lambda k: abs(k) <= 30,
                             lambda k: -30 <= k < 0):
                    w = next((w for _, k, w in pool if pred(k)), None)
                    if w is None:
                        outcomes.append(np.nan)
                    else:
                        diff = (v[4]-v[3])-(w[4]-w[3])
                        outcomes.append(.5 if abs(diff) <= 1e-8 else float(diff > 0))
                w = pool[0][2]
                prior = v[3]-v[2]-(w[3]-w[2])
                raw = v[4]-w[4]
                flags = [.5 if abs(x) <= 1e-8 else float(x > 0) for x in (prior, raw)]
                triple = [*flags, outcomes[0]]
                assert list(map(float, row[-3:])) == triple
                decisions[a[:3]].append(triple)
                matrix[a[:3]].append(outcomes)
    assert not published
    print('checked', n)
    for name, days in [('early', ['119', '078', '090']), ('later', ['091'])]:
        if name == 'later' and name not in totals:
            continue
        by_day = [np.mean(decisions[d], axis=0) for d in days]
        before, raw, win = np.mean(by_day, axis=0)
        loss = log(3)-win*log(2)
        all_cases = [row for d in days for row in decisions[d]]
        result = [len(all_cases), len(days), sum(v[2] for v in all_cases),
                  win, before, raw, loss, log(2)-loss]
        assert np.allclose(result, totals[name], atol=5.1e-8, rtol=0)
        print('verified', name, *np.round(result, 7))
    for date, tests in matrix.items():
        block = np.array(tests)
        common = block[np.isfinite(block).all(axis=1)]
        print('date', date, 'counts', *np.isfinite(block).sum(0), 'wins', *np.nansum(block, 0),
              'common', len(common), *common.sum(0), 'all-win', int(common.min(1).sum()))


if __name__ == '__main__':
    measure(Path(sys.argv[1]), Path(sys.argv[2]))
