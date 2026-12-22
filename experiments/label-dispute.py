import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b': 26830, '078a': 35600, '085a': 34260, '106a': 30655, '119a': 33470}
PINS = {
    'S19A/retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01/sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'experiments/translator/sensors.sha256': '5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35',
}


def checked(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    return path


def records(root, name):
    with checked(root/name, PINS[name]).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def history(root, tag):
    name = 'experiments/translator/sensors.sha256'
    files = [line.split() for line in checked(Path(name), PINS[name]).read_text().splitlines()]
    (pin, file), = [(pin, f) for pin, f in files if f[5:9] == tag]
    mat = loadmat(checked(root/'S06'/file, pin), variable_names=['fs', 'p', 'pitch'], squeeze_me=True)
    if mat['fs'] != 10:
        raise ValueError(tag)
    x = np.column_stack([mat['p'], mat['pitch']])
    return x[:10*(END[tag]-30)] if tag in END else x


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
            elif len(times) < 3:
                why = 'short'
            elif any(tag != t and np.max(abs(g - np.diff(list(map(float, times))))) <= .00200000001
                     for tag, g in credit[t[:3], len(times)]):
                why = 'disputed'
            wearer.append((i, code, times, why, exact[key(r)] == 1))
        yield t, wearer, starts, marks, history(root, t)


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
    previous = {}
    used = set()
    result = []
    for r in rows:
        ids = set(r['id'].split(','))
        if r['s']-previous.get(r['tag'], -100) >= 5 and used.isdisjoint(ids):
            previous[r['tag']] = r['s']
            used.update(ids)
            result.append(r)
    return result

PINS.update({
    'S58B/codamd.csv': 'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
    'S58B/codasp.csv': '770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b',
})


def labels(root, file, field):
    data = defaultdict(list)
    for r in records(root, 'S58B/'+file):
        if r['focal'] == 'True':
            data[r['codanum']].append(r[field])
    return {k: v[0] for k, v in data.items() if len(v) == 1 and v[0] in ('a', 'i')}


def run(root):
    manual = labels(root, 'codamd.csv', 'handv')
    auto = labels(root, 'codasp.csv', 'autovbycoda')
    rows, flow, available = [], Counter(), Counter()
    for tag, calls, starts, marks, x in by_date(root):
        for i, code, times, why, exact in calls:
            flow['wearer'] += 1
            if why:
                flow[why] += 1
                continue
            s, b, c = times[:3]
            z = int(any(s < u <= c for u in starts))
            ok = code in manual and code in auto
            available[z, ok] += 1
            if not ok:
                flow['labels'] += 1
                continue
            k = int(s*10)
            prior = x[k-10:k]
            if k < 10 or len(prior) != 10 or not np.isfinite(prior).all():
                flow['sensor'] += 1
                continue
            features = [b-s, c-b, sum(s-5 <= u < s for u in starts),
                        sum(s-5 <= r[2][0] < s for r in calls), *prior.mean(0)]
            y = int(manual[code] != auto[code])
            near = any(abs(m-u) <= D('.01') for m in marks for u in times[:3])
            early = int(any(s-2 < u <= c-2 for u in starts))
            rows.append(dict(tag=tag, id=str(i), s=s, x=features, y=y, z=z,
                             early=early, near=near, exact=exact, n=len(times)))
    print('flow', dict(flow), 'label availability', dict(available))
    print('mismatch', Counter((r['z'], r['y']) for r in rows))
    fit(rows, 'main', 2, 3215)
    fit([dict(r, z=r['early']) for r in rows], 'early', 2)
    fit([r for r in rows if not r['near']], 'no-close', 2)
    lengths = sorted(set(r['n'] for r in rows))
    fit([dict(r, x=r['x']+[int(r['n'] == n) for n in lengths]) for r in rows], 'length', 2)
    fit([r for r in rows if r['exact']], 'S01', 2)
    fit(thin(rows), 'thin', 2)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
