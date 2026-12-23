"""Reconstruct in seconds with sorted click streams and augmented least squares."""
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

ROOT = Path(sys.argv[1])
CLOCKS = [('119a', '119b', -1870.161), ('078a', '078c', -2466.838),
          ('090a', '090b', -1449.715), ('091a', '091b', -2000.202)]
OFFSET = [-.1, .1, -7, -5, -3, 3, 5, 7]
R = math.log(.781)


def raw():
    marks, local, gaps, rec = {}, {}, {}, {}
    streams = defaultdict(list)
    span, depth, times = {}, {}, {}
    tags = {t for x, y, _ in CLOCKS for t in (x, y)}
    with next(ROOT.glob('dswp-2014-2016-retagged-maor-2025.csv')).open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            t = row['Tag'][-4:]
            if t not in tags:
                continue
            g = [float(row['ICI'+str(k)]) for k in range(1, int(row['nClicks']))]
            if 0 in g:
                assert i == 3641
                continue
            rec[i], gaps[i] = row['REC'], g
            c = np.cumsum([float(row['TsTo'])]+g)
            times[i] = (c[0], c[-1])
            streams[t].append(i)
            pool = marks if row['Whale'] == '1' else local
            pool.setdefault(t, []).extend((x, i) for x in c[1:])
    for tag in tags:
        span[tag] = (min(times[i][0] for i in streams[tag]), max(times[i][1] for i in streams[tag]))
        depth[tag] = loadmat(next(ROOT.glob(f'sw??_{tag}prh10.mat')), squeeze_me=True)['p']
        streams[tag] = sorted({i for _, i in marks[tag]}, key=lambda i: times[i][0])
        marks[tag].sort()
        local[tag].sort()
    bad = set()
    aligned = defaultdict(set)
    links = {}
    for x, y, delta in CLOCKS:
        for i in streams[x]:
            for j in streams[y]:
                if len(gaps[i]) == len(gaps[j]) and all(abs(u-v) < .002000001
                                                        for u, v in zip(gaps[i], gaps[j])):
                    bad.update((i, j))
                    ms = round(1000*(times[j][0]-times[i][0]-delta), 4)
                    print('link', i, j, ms, round(1000*max(abs(u-v) for u, v in zip(gaps[i], gaps[j])), 6))
                    links[i, j] = links[j, i] = abs(ms)
                    for shift, width in [(0, 20), (0, 250), (-3000, 250), (3000, 250)]:
                        bucket = aligned[shift, width]
                        if abs(ms-shift) <= width:
                            bucket.update((i, j))
    aligned['any', 0] = bad
    return marks, local, rec, streams, span, depth, times, bad, aligned, links


def warning(stream, now):
    ages = {}
    for when, line in stream:
        if when > now + 1e-8:
            break
        ages[line] = round(now-when, 7)
    delay, ix = min(((age, key) for key, age in ages.items()), default=(math.inf, -1))
    return int(.25 <= delay < 2), ix if delay < 2 else -1, sum(2 <= v <= 30 for v in ages.values())


def rebuild():
    marks, local, rec, streams, span, depth, times, bad, aligned, links = raw()
    data = {}
    for x, y, delta in CLOCKS:
        for b, a, dt in ((x, y, delta), (y, x, -delta)):
            prev = None
            for i, j in zip(streams[b], streams[b][1:]):
                start, end = times[i]
                history = 10 if prev is None or rec[i] != rec[prev] else min(10, start-times[prev][0])
                prev = i
                length = round(times[j][0]-end, 7)
                if rec[i] != rec[j] or not .25 < length <= 60:
                    continue
                for tick in range(1, min(21, math.ceil(4*length))):
                    mb, ma = end+tick/4, end+tick/4+dt
                    f = [math.log(history), end-start, (1+sum(line == i for _, line in marks[b]))/5,
                         math.log1p(sum(0 <= round(mb-times[u][1], 7) <= 30 for u in streams[b]))]
                    for tag, t in ((b, mb), (a, ma)):
                        idx = math.floor(10*t+1e-7)
                        if not span[tag][0]-1e-8 <= t <= span[tag][1]+1e-8 or idx < 50:
                            break
                        f.extend([float(depth[tag][idx])/10,
                                  (float(depth[tag][idx])-float(depth[tag][idx-50]))/2])
                    if len(f) != 8 or not np.isfinite(f).all():
                        continue
                    w, line, count = warning(marks[a], ma)
                    clean = int(i not in bad and j not in bad and line not in bad)
                    local_w = warning(local[b], mb)[0]
                    extras = [warning(marks[a], ma-z)[0] for z in OFFSET]
                    key = (b, i, j, tick, int(length <= (tick+1)/4), line, clean, local_w, w, *extras)
                    data[key] = (rec[i], [1]+[int(tick == h) for h in range(1, 21)]
                                 +f+[math.log1p(count)])
    for width in [20, 250]:
        hits = [k for k in data if k[8] and not k[7] and links.get((k[1], k[5]), 1e9) <= width]
        print('anchor', width, len(hits), len({k[1] for k in hits}))
    clocks = {b: (a, dt, sign) for x, y, d in CLOCKS
              for b, a, dt, sign in ((x, y, d, 1), (y, x, -d, -1))}
    for shift in (-.005, 0., .005):
        selected = Counter()
        for key in data:
            b, i, j, h, hit, _, clean, loc, w = key[:9]
            if loc or i in bad or j in bad:
                continue
            a, dt, sign = clocks[b]
            at = times[i][1]+h/4+dt+sign*shift
            active, line, _ = warning(marks[a], at)
            if active and line not in bad:
                selected['kept' if w and clean else 'new'] += 1
                age = at-max(t for t, k in marks[a] if k == line and t <= at+1e-8)
                print('residual', shift, b, i, h, line, round(age, 7), hit)
        print('jitter', shift, selected['kept'], selected['new'])
    for mode, flags in sorted(aligned.items(), key=str):
        only = [k for k in data if k[8] and not k[7]]
        codes = Counter(''.join(letter for letter, index in [('B', 1), ('T', 2), ('A', 5)]
                                if k[index] in flags) or '-' for k in only)
        cues = {k[5] for k in only}
        print('only', *mode, len(flags), len(only), len(cues), len(cues & flags), dict(codes))
    return data, aligned[0, 250]


def fit(X, y, mask):
    A = X[mask]
    z = y[mask]
    reg = np.eye(X.shape[1])[1:]
    coef = np.zeros(X.shape[1])
    for _ in range(50):
        pred = A @ coef
        p = expit(pred)
        w = np.sqrt(p*expit(-pred))
        lhs = np.vstack((w[:, None]*A, reg))
        rhs = np.r_[w*pred+(z-p)/w, np.zeros(len(reg))]
        new = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
        if max(abs(new-coef)) < 1e-9:
            return X[~mask] @ new, new[-1]
        coef = new
    raise RuntimeError('no convergence')


def check(data, logs, label):
    keys = sorted(data)
    days = np.array([k[0][:3] for k in keys])
    y = np.array([k[4] for k in keys])
    local = np.array([k[7] for k in keys])
    w = np.array([k[8] for k in keys])
    X = np.array([data[k][1] for k in keys])
    results = []
    for day in sorted(set(days)):
        train = days != day
        ids = np.flatnonzero(~train)
        own = fit(X[:, :-3], y, train)[0]
        full = fit(X, y, train)[0]
        plus, coeff = fit(np.column_stack((X, w)), y, train)
        m1, c1 = fit(np.column_stack((X, local)), y, train)
        m2, c2 = fit(np.column_stack((X, local, w)), y, train)
        n = len({keys[i][1] for i in ids})
        def loss(u):
            return sum(np.logaddexp(0, u*(1-2*y[ids])))/n
        cut = R*w[ids]
        loc = local[ids]
        if label == 'main':
            for j, i in enumerate(ids):
                e, f, gain = logs[keys[i]]
                p = expit(f)
                assert abs(e-own[j]) < 1e-6 and abs(f-full[j]) < 1e-6
                assert abs(gain-(y[i]*cut[j]-math.log1p(p*math.expm1(cut[j])))) < 1e-8
        effects = [loss(full)-loss(full+cut), loss(own)-loss(full+cut),
                   loss(full)-loss(plus), loss(m1)-loss(m2), loss(m1)-loss(m1+cut),
                   loss(full)-loss(full+cut*(1-loc))]
        results.append(effects)
        print('fit', label, day, n, round(coeff, 5), round(c2, 5), *(round(z, 8) for z in effects))
        for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            use = (w[ids] == a) & (loc == b)
            print('cross', label, day, a, b, sum(use), sum(y[ids][use]),
                  round(sum(expit(full[use])), 6))
        groups = defaultdict(list)
        for j, i in enumerate(ids):
            k = keys[i]
            groups[k[0], data[k][0], k[3]].append(j)
        events = contrast = 0
        gain = 0
        for js in groups.values():
            if len(js) < 2:
                continue
            p, q = expit(full[js]), expit((full+cut)[js])
            m = y[ids[js]]
            events += sum(m)
            contrast += sum(m)*int(len(set(cut[js])) > 1)
            gain += m @ (np.log(q/q.sum())-np.log(p/p.sum()))
        print('matched', label, day, events, contrast, round(gain/max(events, 1), 8))
    print('average', label, *(f'{z:.8f}' for z in np.mean(results, axis=0)))


if __name__ == '__main__':
    data, close = rebuild()
    logs = {}
    for line in Path(sys.argv[2]).read_text().splitlines():
        if line.startswith('tick '):
            _, tag, *v = line.split()
            logs[(tag, *map(int, v[:-3]))] = list(map(float, v[-3:]))
    assert data.keys() == logs.keys(), list(data.keys() ^ logs.keys())[:3]
    print('verified', len(data))
    check(data, logs, 'main')
    check({k: r for k, r in data.items() if k[6]}, logs, 'clean')
    check({k: r for k, r in data.items() if not {k[1], k[2], k[5]} & close}, logs, 'aligned')
