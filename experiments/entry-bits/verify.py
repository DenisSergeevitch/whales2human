"""Independent replay of entry-bits from the S19A table."""
import csv
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
import hashlib
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

SECOND = 1_000_000
TAGS = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()
FOLD = {'091a': '090a', '100b': '097a', '134a': '133a'}
Query = namedtuple('Query', 'tag rec line issue click y edge x')


def us(s):
    return round(Decimal(s) * SECOND)


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Unexpected S19A digest')
    with (Path(__file__).resolve().parents[1] / 'behaviour-labels/deployments.csv').open() as f:
        bounds = {r['tag'][-4:]: (us(r['on_whale_s']), us(r['off_whale_s']))
                  for r in csv.DictReader(f)}
    bounds['091a'] = bounds['091a'][0], us('6431')
    data = defaultdict(list)
    with path.open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag'].removeprefix('sw')
            if tag not in TAGS:
                continue
            t = us(r['TsTo'])
            if bounds[tag][0] <= t <= bounds[tag][1]:
                role = Decimal(r['Focal'])
                if role not in (0, 1):
                    raise ValueError('Nonbinary role')
                data[tag].append((t, i, int(role), r))
    for tag in TAGS:
        start, end = bounds[tag]
        rows = sorted(data[tag])
        last = {r['REC']: t for t, _, _, r in rows}
        for j, (t, line, role, r) in enumerate(rows):
            if role != 1 or t < start + 10 * SECOND or (j and t - rows[j-1][0] <= 2000):
                continue
            prev = [[], []]
            for k in range(j-1, -1, -1):
                if rows[k][0] < t - 10 * SECOND:
                    break
                prev[rows[k][2]].append(rows[k][0])
            if j+1 < len(rows):
                nxt, _, label, _ = rows[j+1]
            else:
                nxt, label = end+1, 2
            issue, z = t, []
            for click in range(2, 7):
                raw = r[f'ICI{click-1}'].strip()
                if not raw or raw.lower() == 'nan':
                    break
                gap = us(raw)
                issue += gap
                horizon = issue + 2 * SECOND
                if not 15000 <= gap <= 600000 or horizon > end or nxt <= issue:
                    break
                z.append(log(gap / SECOND))
                if click == 2:
                    continue
                if not r['REC'].strip():
                    raise ValueError('Missing REC')
                x = [click == 5, click == 6, log((issue-t)/SECOND), *sorted(z)]
                x.extend([0] * (5-len(z)))
                for history in prev:
                    latest = history[0] if history else t - 10 * SECOND
                    x.extend([len(history), log((issue-latest)/SECOND)])
                delta = abs(z[-1] - sum(z[:-1]) / (click-2))
                if click == 3 and delta != x[4]-x[3]:
                    raise ArithmeticError('Third click mismatch')
                yield Query(tag, r['REC'], line, issue, click, label if nxt <= horizon else 2,
                            last[r['REC']] >= horizon, x + [delta])


def weights(qs):
    sizes = Counter(q.line for q in qs)
    rows = defaultdict(set)
    for q in qs:
        rows[q.tag].add(q.line)
    return np.array([1 / (len(rows)*len(rows[q.tag])*sizes[q.line]) for q in qs])


def fit(x, y, w):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1

    def design(a):
        return np.column_stack((np.ones(len(a)), (a-center)/scale))

    a = design(x)
    truth = np.eye(3)[y]

    def objective(flat):
        b = flat.reshape(-1, 3)
        lp = log_softmax(a @ b, axis=1)
        loss = .005 * np.sum(b[1:]**2) - w @ (lp*truth).sum(axis=1)
        grad = a.T @ ((np.exp(lp)-truth)*w[:, None])
        grad[1:] += .01*b[1:]
        return loss, grad.ravel()

    opt = minimize(objective, np.zeros(a.shape[1]*3), method='L-BFGS-B', jac=True,
                   options=dict(ftol=1e-13, gtol=1e-9, maxiter=1000))
    if not opt.success:
        raise RuntimeError(opt.message)

    def evaluate(test, labels):
        lp = log_softmax(design(test) @ opt.x.reshape(-1, 3), axis=1)
        binary = np.where(labels == 0, lp[:, 0], np.logaddexp(lp[:, 1], lp[:, 2]))
        return -np.column_stack((lp[np.arange(len(test)), labels], binary))/log(2)

    return evaluate


def main(path):
    issued = list(extract(path))
    qs = [q for q in issued if q.click >= 4]
    both = sum({0, 1} <= {q.y for q in qs if q.tag == tag} for tag in TAGS)
    n = len({q.line for q in qs})
    print('click3 identities', len(issued)-len(qs), 'primary rows', n, 'dates both', both)
    print('tag rows queries other own none')
    for tag in TAGS:
        group = [q for q in qs if q.tag == tag]
        counts = Counter(q.y for q in group)
        print(tag, len({q.line for q in group}), len(group), counts[0], counts[1], counts[2])
    if both < 5 or n < 100:
        print('Coverage failed. No fitting or shifts.')
        return
    x = np.array([q.x for q in qs])
    y = np.array([q.y for q in qs])
    folds = np.array([FOLD.get(q.tag, q.tag) for q in qs])
    buckets = defaultdict(list)
    for i, q in enumerate(qs):
        buckets[q.tag, q.rec, q.click].append(i)
    shifted = np.empty((5, len(qs)))
    for ids in buckets.values():
        ids.sort(key=lambda i: (qs[i].issue, qs[i].line))
        for step in range(5):
            shifted[step, ids] = np.roll(x[ids, -1], step+1)
    print('movable fraction', sum(len(g) for g in buckets.values() if len(g)>1)/len(qs))
    out = np.empty((len(qs), 7, 2))
    for fold in np.unique(folds):
        test = folds == fold
        w = weights([q for i, q in enumerate(qs) if not test[i]])
        for slot, length in enumerate((12, 13)):
            predict = fit(x[~test, :length], y[~test], w)
            out[test, slot] = predict(x[test, :length], y[test])
        for step in range(5):
            changed = x[test].copy()
            changed[:, -1] = shifted[step, test]
            out[test, step+2] = predict(changed, y[test])

    def report(name, ids):
        subset = [qs[i] for i in ids]
        if not subset:
            print(name, 'empty')
            return
        score = np.average(out[ids], weights=weights(subset), axis=0)
        gains = score[0]-score[1:]
        print(name, len({q.line for q in subset}), len(ids), *np.bincount(y[ids], minlength=3),
              *('%.9f' % v for v in [*score[0], *score[1], *gains[0]]))
        return gains

    print('subset rows queries other own none base3 base2 added3 added2 gain3 gain2')
    gains = report('all', list(range(len(qs))))
    for tag in TAGS:
        report(tag, [i for i, q in enumerate(qs) if q.tag == tag])
    for click in (4, 5, 6):
        report(click, [i for i, q in enumerate(qs) if q.click == click])
    report('edge-kept', [i for i, q in enumerate(qs) if q.edge])
    report('edge-removed', [i for i, q in enumerate(qs) if not q.edge])
    omitted = np.array([report('omit-'+f, np.flatnonzero(folds != f))[0] for f in np.unique(folds)])
    print('omission min/max', omitted.min(0), omitted.max(0))
    for k, pair in enumerate(gains[1:], 1):
        print('shift', k, *pair)
    shifted_mean = gains[1:].mean(0)
    print('shift mean', shifted_mean, 'real minus mean', gains[0]-shifted_mean)
    print('pass', bool((gains[0] >= .01).all() and (omitted > 0).all() and (gains[0] > shifted_mean).all()))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
