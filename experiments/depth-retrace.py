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
    days = defaultdict(list)
    for i, r in enumerate(rows, 1):
        t = r['Tag'][2:]
        if t in TAGS and r['Focal'] in ('0.0', '1.0') and (r['Focal'] == '1.0') == (int(r['Whale']) == 1):
            times = clicks(r)
            days[t].append((times[0], i, r['Focal'] == '1.0', times, exact[key(r)] == 1))
    for tag in TAGS:
        yield tag, sorted(days[tag]), history(root, tag)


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
        p, q = np.clip(pred[test], 0, .5), np.clip(augmented, 0, .5)
        base.append(np.mean(abs(y[test]-p)**power))
        add.append(np.mean(abs(y[test, None]-q)**power, axis=0))
        coeff.append(effect[0])
        if seed is not None:
            print('date', t, test.sum(), round(z[test].mean(),6), round(y[test].sum(), 6),
                  *[round(v, 8) for v in (base[-1], add[-1][0], coeff[-1])])
            for i, u, v in zip(np.flatnonzero(test), p, q[:, 0]):
                print('case', t, rows[i]['id'], z[i], y[i], u, v, *x[i])
    delta = base - np.array(add)[:, 0]
    print(name, len(rows), len(dates), round(z.mean(),6), 'base added gain coefficient',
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
        if r['s']-previous.get(r['tag'], -100) >= 15 and used.isdisjoint(ids):
            previous[r['tag']] = r['s']
            used.update(ids)
            result.append(r)
    return result

def movement(segment):
    depths = np.median(segment[:, 0].reshape(10, 5), axis=1)
    steps = np.diff(depths)
    up, down = np.maximum(-steps, 0).sum(), np.maximum(steps, 0).sum()
    return min(up, down)/(up+down+.1), up+down, down-up


def sample(k, a, b, x, length):
    if k < 100 or k+50 > len(x) or not np.isfinite(x[k-100:k+50]).all():
        return
    past = x[k-50:k]
    cutoff = D(k-1)/10
    features = [movement(x[k-100:k-50])[0], *movement(past), *past.mean(0),
                sum(cutoff-10 < u <= cutoff for u in a),
                sum(cutoff-10 < u <= cutoff for u in b), length]
    return features, movement(x[k:k+50])[0]


def run(root):
    rows, early, flow = [], [], Counter()
    for tag, calls, x in by_date(root):
        a = [s for s, _, wearer, _, _ in calls if not wearer]
        b = [s for s, _, wearer, _, _ in calls if wearer]
        for s, i, wearer, times, exact in calls:
            if wearer:
                continue
            flow['nonwearer'] += 1
            if len(times) < 3:
                flow['short'] += 1
                continue
            third = times[2]
            if any(s-1 <= u <= third for u in b):
                flow['wearer start'] += 1
                continue
            k = int(10*third)+1
            pair = sample(k, a, b, x, third-s)
            if not pair:
                flow['history/followup'] += 1
                continue
            cue = np.log(float((times[1]-s)/(third-times[1])))
            r = dict(tag=tag, id=str(i), z=cue, s=third, exact=exact,
                     x=pair[0], y=pair[1], tiny=min(times[1]-s, third-times[1]) < D('.010'),
                     deep=x[int(10*s), 0] > 5)
            rows.append(r)
            old = sample(int(10*s)-50, a, b, x, third-s)
            if old:
                early.append(dict(r, x=old[0], y=old[1]))
    rows.sort(key=lambda r: (r['tag'], r['s']))
    print('flow', dict(flow))
    fit(rows, 'main', 1, 3231)
    for which in ['repeat', 'zero']:
        errors = defaultdict(list)
        for r in rows:
            pred = r['x'][1] if which == 'repeat' else 0
            errors[r['tag']].append(abs(r['y']-pred))
        print(which, np.mean([np.mean(v) for v in errors.values()]))
    fit(early, 'negative-time', 1)
    fit([r for r in rows if r['deep']], 'deep', 1)
    fit([r for r in rows if r['exact']], 'S01', 1)
    fit(thin(rows), 'thin', 1)
    print('post hoc tiny gaps', [r['id'] for r in rows if r['tiny']])
    fit([r for r in rows if not r['tiny']], 'post hoc >=10ms', 1)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
