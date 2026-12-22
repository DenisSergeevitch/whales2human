"""Clocked next-start forecast with separate wearer tags. Run from repository root."""
import csv
import hashlib
import itertools
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

S = 10**9
Q = S//4
PAIRS = [('14_119a', '14_119b', -1870161), ('15_078a', '15_078c', -2466838),
         ('15_090a', '15_090b', -1449715), ('15_091a', '15_091b', -2000202)]
SHIFTS = [0, -100, 100, -7000, -5000, -3000, 3000, 5000, 7000]
LABELS = ['own', 'full', 'constant', 'local', 'pause'] + [str(k) for k in SHIFTS[1:]]
DELTA = math.log(.781)


def file(root, name):
    key = hashlib.sha256((root/name).read_bytes()).hexdigest()
    lines = Path(__file__).with_name('inputs.sha256').read_text().splitlines()
    assert any(v.startswith(key+' ') and v.endswith('/'+name) for v in lines)
    return root/name


def ns(x):
    return round(Decimal(x)*S)


def inputs(root):
    own, other, depth, span = defaultdict(dict), defaultdict(dict), {}, {}
    codes = {z[3:] for a, b, _ in PAIRS for z in (a, b)}
    with file(root, 'dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row['Tag'][2:]
            if tag not in codes:
                continue
            wearer = row['Focal'] == '1.0'
            assert wearer == (row['Whale'] == '1')
            g = [ns(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))]
            if min(g) <= 0:
                assert not wearer
                print('skip', i)
                continue
            clicks = tuple(itertools.accumulate(g, initial=ns(row['TsTo'])))
            (own if wearer else other)[tag][i] = (clicks, row['REC'], g)
    flags = set()
    for x, y, _ in PAIRS:
        for code in (x, y):
            tag = code[3:]
            data = loadmat(file(root, 'sw'+code+'prh10.mat'), variable_names=['p', 'fs'],
                           squeeze_me=True)
            assert data['fs'] == 10
            depth[tag] = data['p']
            rows = list(own[tag].values()) + list(other[tag].values())
            span[tag] = min(r[0][0] for r in rows), max(r[0][-1] for r in rows)
            assert len({c[0] for c, _, _ in own[tag].values()}) == len(own[tag])
        for (i, (_, _, g)), (j, (_, _, h)) in itertools.product(
                own[x[3:]].items(), own[y[3:]].items()):
            if len(g) == len(h) and max(abs(r-s) for r, s in zip(g, h)) <= S//500:
                flags.update((i, j))
    print('credits', sum(map(len, own.values())), len(flags))
    return own, other, depth, span, flags


def cue(rows, when):
    # A row becomes visible for this purpose upon its second click.
    last, line, count = 31*S, -1, 0
    for i, (c, _, _) in rows.items():
        k = bisect_right(c, when)
        if k >= 2:
            age = when - c[k-1]
            count += int(2*S <= age <= 30*S)
            if (age, i) < (last, line):
                last, line = age, i
    return int(Q <= last < 2*S), line if last < 2*S else -1, count


def movement(p, t):
    k = t//(S//10)
    if 50 <= k < len(p):
        return [float(p[k])/10, (float(p[k])-float(p[k-50]))/2]
    return [math.nan]*2


def build(root):
    own, other, depth, span, flags = inputs(root)
    rows = []
    for x, y, offset in PAIRS:
        for b, a, dt in ((x[3:], y[3:], offset), (y[3:], x[3:], -offset)):
            seq = sorted(own[b], key=lambda k: own[b][k][0][0])
            stat = Counter(terminal=1)
            for k, (i, j) in enumerate(zip(seq, seq[1:])):
                c, rec, _ = own[b][i]
                end = c[-1]
                target, group, _ = own[b][j]
                stop = target[0]
                if rec != group or stop-end > 60*S or stop-end <= Q:
                    stat['boundary' if rec != group else 'long' if stop-end > 60*S else 'early'] += 1
                    continue
                prev, last, _ = own[b][seq[k-1]]
                gap = min((c[0]-prev[0])/S, 10) if k and last == rec else 10
                used = False
                for h in range(1, 21):
                    t = end+h*Q
                    if t >= stop:
                        break
                    at = t+dt*10**6
                    if not (span[b][0] <= t <= span[b][1] and span[a][0] <= at <= span[a][1]):
                        stat['outside_ticks'] += 1
                        continue
                    mb, ma = movement(depth[b], t), movement(depth[a], at)
                    if not all(map(math.isfinite, mb+ma)):
                        stat['missing_ticks'] += 1
                        continue
                    used = True
                    count = sum(0 <= t-p[-1] <= 30*S for p, _, _ in own[b].values())
                    remote, line, active = cue(own[a], at)
                    local = cue(other[b], t)[0]
                    warn = [remote]+[cue(own[a], at-d*10**6)[0] for d in SHIFTS[1:]]
                    clean = not {i, j, line}.intersection(flags)
                    f = [math.log(gap), (end-c[0])/S, len(c)/5, math.log1p(count),
                         *mb, *ma, math.log1p(active)]
                    rows.append((b, i, j, h, int(stop <= t+Q), line, int(clean),
                                 [local, *warn], f))
                stat['waits' if used else 'unused'] += 1
            print('flow', b, len(seq), dict(stat))
    return rows


def predict(x, y, mask):
    train, labels = x[mask], y[mask]
    beta = np.zeros(x.shape[1])
    ridge = np.eye(len(beta))
    ridge[0, 0] = 0
    for _ in range(60):
        p = expit(train @ beta)
        H = (train.T*(p*(1-p))) @ train + ridge
        diff = np.linalg.solve(H, train.T @ (p-labels)+ridge @ beta)
        beta -= diff
        if max(abs(diff)) < 1e-10:
            return x[~mask] @ beta
    raise RuntimeError('fit failed')


def score(label, rows):
    days = np.array([r[0][:3] for r in rows])
    names = sorted(set(days))
    y = np.array([r[4] for r in rows])
    z = np.array([r[7] for r in rows])
    X = np.array([[1]+[int(r[3] == j) for j in range(1, 21)]+r[8] for r in rows])
    losses = []
    for day in names:
        test = days == day
        ids = np.where(test)[0]
        waits = {rows[k][1] for k in ids}
        warned = {rows[k][1] for k in ids if rows[k][7][1]}
        own = predict(X[:, :-3], y, ~test)
        full = predict(X, y, ~test)
        logits = np.column_stack((own, full, full+DELTA, full[:, None]+DELTA*z[test]))
        cost = np.logaddexp(0, logits)-y[test, None]*logits
        loss = cost.sum(0)/len(waits)
        losses.append(loss)
        print('date', label, day, len(waits), len(ids), int(y[test].sum()), len(warned),
              int(z[test, 1].sum()), int(y[test] @ z[test, 1]), round(expit(full) @ z[test, 1], 6),
              *(f'{x:.8f}' for x in loss[:5]))
        if label == 'main':
            for m, k in enumerate(ids):
                r = rows[k]
                print('tick', *r[:7], *r[7], f'{own[m]:.11f}', f'{full[m]:.11f}',
                      f'{cost[m, 1]-cost[m, 4]:.11f}')
    g = np.array(losses)
    gains = g[:, 1]-g[:, 4]
    tail = sum(sum(gains*signs) >= sum(gains)
               for signs in itertools.product((-1, 1), repeat=len(g)))
    print('mean', label, *(f'{v:.8f}' for v in g.mean(0)[:5]), f'{tail}/{2**len(g)}')
    print('gain', label, *(f'{v:.8f}' for v in (g[:, 1, None]-g).mean(0)))


if __name__ == '__main__':
    data = build(Path(sys.argv[1]))
    print('order', *LABELS)
    score('main', data)
    score('clean', [r for r in data if r[6]])
    for day in sorted({r[0][:3] for r in data}):
        score('omit'+day, [r for r in data if r[0][:3] != day])
