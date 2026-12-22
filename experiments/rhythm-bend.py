import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import numpy as np

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
PINS = {
    'S19A/retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01/sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
}


def checked(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    return path


def records(root, name):
    with checked(root/name, PINS[name]).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def clicks(r):
    t = [D(r['TsTo'])]
    for i in range(1, min(41, int(r['nClicks']))):
        dt = D(r[f'ICI{i}'] or '0')
        if dt <= 0:
            break
        t.append(t[-1]+dt)
    return t


def by_date(root):
    def key(r):
        return r['REC'], D(r['TsTo']), int(r['Whale'])
    exact = Counter(map(key, records(root, 'S01/sperm-whale-dialogues.csv')))
    rows = list(records(root, 'S19A/retag.csv'))
    count = Counter(r['codaNUM2018'] for r in rows)
    dates = defaultdict(list)
    credit = defaultdict(list)
    for i, r in enumerate(rows, 1):
        t, times = r['Tag'][2:], clicks(r)
        if r['Focal'] == '1.0':
            credit[t[:3], len(times)].append((t, np.diff(list(map(float, times)))))
        if t in TAGS:
            dates[t].append((times[0], i, r, times))
    for t in TAGS:
        wearer, starts, marks = [], [], []
        for s, i, r, times in sorted(dates[t]):
            if r['Focal'] == '0.0':
                starts.append(s)
                marks.extend(times)
            if r['Focal'] != '1.0':
                continue
            code = r['codaNUM2018']
            why = None
            if int(r['Whale']) != 1 or count[code] != 1:
                why = 'ambiguous'
            elif len(times) < 4:
                why = 'short'
            elif any(tag != t and np.max(abs(g - np.diff(list(map(float, times))))) <= .00200000001
                     for tag, g in credit[t[:3], len(times)]):
                why = 'disputed'
            wearer.append((i, code, times, why, exact[key(r)] == 1))
        yield t, wearer, starts, marks


def fit(rows, name, power, seed=None):
    """One rank-one ridge update per possible exposure vector, including null rotations."""
    if len(set(v['tag'] for v in rows)) < 2:
        print(name, 'insufficient dates')
        return
    x = np.array([r['x'] for r in rows], float)
    y = np.array([r['y'] for r in rows], float)
    tag = np.array([r['tag'] for r in rows])
    dates = np.unique(tag)
    z = np.array([r['z'] for r in rows], float)
    exposures = z[:, None]
    if seed is not None:
        rng = np.random.default_rng(seed)
        rotations = np.empty((len(z), 9999))
        for t in dates:
            idx = np.flatnonzero(tag == t)
            offsets = rng.integers(0, len(idx), 9999)
            rotations[idx] = z[idx[(np.arange(len(idx))[:, None] - offsets) % len(idx)]]
        exposures = np.column_stack([z, rotations])
    base, add, coeff = [], [], []
    for t in dates:
        test = tag == t
        train = ~test
        _, inverse, counts = np.unique(tag[train], return_inverse=True, return_counts=True)
        w = train.sum()/len(counts)/counts[inverse]
        w = w[:, None]
        mean = lambda v: (w.T@v[train])/w.sum()
        def standard(v):
            u = v - mean(v)
            sd = np.sqrt(mean(u*u))
            return u/np.where(sd > 1e-12, sd, 1.)
        X, Z = standard(x), standard(exposures)
        A, B = X[train], Z[train]
        inv = np.linalg.inv(A.T@(w*A) + 10*np.eye(A.shape[1]))
        beta = inv@(A.T@(w[:, 0]*y[train]))
        pred = mean(y)[0] + X@beta
        # Eliminate the baseline coefficients from the augmented normal equations.
        cross = A.T@(w*B)
        adjustment = inv@cross
        scale = (w*B*B).sum(0) + 10 - (cross*adjustment).sum(0)
        effect = ((w[:, 0]*(y[train]-pred[train]))@B)/scale
        augmented = pred[test, None] + (Z[test]-X[test]@adjustment)*effect
        p, q = np.clip(pred[test], 0, 1), np.clip(augmented, 0, 1)
        base.append(np.mean(abs(y[test]-p)**power))
        add.append(np.mean(abs(y[test, None]-q)**power, axis=0))
        coeff.append(effect[0])
        if seed is not None:
            print('date', t, test.sum(), int(z[test].sum()), round(y[test].sum(), 6),
                  *[round(v, 8) for v in (base[-1], add[-1][0], coeff[-1])])
            for i, u, v in zip(np.flatnonzero(test), p, q[:, 0]):
                print('case', t, rows[i]['id'], int(z[i]), y[i], u, v, *x[i])
    delta = base - np.array(add)[:, 0]
    print(name, len(rows), len(dates), int(z.sum()), 'base added gain coefficient',
          *[round(v, 9) for v in (np.mean(base), np.mean(base)-delta.mean(), delta.mean(), np.mean(coeff))])
    if seed is not None:
        null = np.mean(base)-np.mean(add, axis=0)[1:]
        omit = (delta.sum()-delta)/(len(delta)-1)
        print('leave-one-score range', omit.min(), omit.max(), 'null central 95%', np.quantile(null, [.025, .975]),
              'rank', (1+np.sum(null >= delta.mean()-1e-13))/10000)


def thin(rows):
    used = set()
    result = []
    for r in rows:
        ids = set(r['id'].split(','))
        if used.isdisjoint(ids):
            used.update(ids)
            result.append(r)
    return result


def opening(times):
    gaps = [t-s for s, t in zip(times, times[1:4])]
    a, b, c = gaps
    return np.log(np.array(gaps, float)), (b*b > a*c)-(b*b < a*c)


def run(root):
    rows, flow = [], Counter()
    for t, calls, starts, marks in by_date(root):
        flow['wearers'] += len(calls)
        for p, q in zip(calls, calls[1:]):
            flow['pairs'] += 1
            i, _, a, why_a, ma = p
            j, _, b, why_b, mb = q
            u, v = a[0], b[0]
            if not 1 <= v-u <= 12:
                flow['gap'] += 1
                continue
            if why_a or why_b:
                flow[why_a or why_b] += 1
                continue
            if a[3] >= v:
                flow['overlap'] += 1
                continue
            x, left = opening(a)
            current, right = opening(b)
            if not left or not right:
                flow['ties'] += 1
                continue
            z = int(any(u < s < v for s in starts))
            shifted = int(any(u < s+2 < v for s in starts))
            features = [*x, left, *current[:2], v-u, sum(u-10 <= s < u for s in starts),
                        sum(u-10 <= r[2][0] < u for r in calls)]
            near = any(abs(m-s) <= D('.010') for s in a[:4]+b[:4] for m in marks)
            rows.append(dict(tag=t, id=f'{i},{j}', x=features, z=z, y=int(left != right),
                             tiny=min(*x, *current) < np.log(.010), exact=ma and mb, shifted=shifted, near=near))
    print('flow', dict(flow))
    print('counts', Counter((r['z'], r['y']) for r in rows))
    fit(rows, 'main', 2, 3233)
    fit([dict(r, z=r['shifted']) for r in rows], 'shifted', 2)
    fit([r for r in rows if not r['near']], 'no-close', 2)
    fit([r for r in rows if r['exact']], 'S01', 2)
    fit(thin(rows), 'disjoint', 2)
    print('post hoc tiny gaps', [r['id'] for r in rows if r['tiny']])
    fit([r for r in rows if not r['tiny']], 'post hoc >=10ms', 2)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
