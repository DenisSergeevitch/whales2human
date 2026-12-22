import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import rdata

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
SHA = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'


def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    data = rdata.read_rda(path)
    table = data['mtab']
    table['use'] = data['fitBool_baseline']
    tags = {}
    for pair in PAIRS:
        for name in pair:
            g = table[table.ind == 'sw19_' + name]
            fields = ['datetime', 'depth_first', 'fluken', 'BUZZ_pres', 'use']
            t, z, s, b, mask = g[fields].to_numpy(float, na_value=np.nan).T
            assert len(t) and np.all(np.diff(t) == 60)
            tags[name] = (t, z, s, b, mask == 1, g.index)
    return tags


def order(s, d):
    strokes = np.flatnonzero(s == max(s))
    changes = np.flatnonzero(abs(d) == max(abs(d)))
    return (int(strokes[-1] < changes[0]), int(strokes[0] < changes[0]),
            int(len(strokes) > 1 or len(changes) > 1))


def history(tag, i):
    t, z, s, b, use, rows = tag
    window = slice(i-5, i)
    if i < 5 or not use[i-5:i+1].all() or not np.isin(b[window], [0, 1]).all():
        return None
    d = np.diff(z[i-5:i+1])
    if not np.isfinite([d, s[window]]).all():
        return None
    prior = order(s[i-3:i], d[-3:])[0]
    return [z[i], *d, *abs(d), *s[window], *b[i-5:i-1], prior]


def collect(tags):
    features, cases = [], []
    for pair in PAIRS:
        for a, b in (pair, pair[::-1]):
            at, _, _, marks, _, ar = tags[a]
            bt, z, s, own, use, br = tags[b]
            counts = Counter()
            for j, t in enumerate(bt):
                i = at.searchsorted(t, side='right') - 1
                if i < 0 or t - at[i] >= 60:
                    counts['unaligned'] += 1
                    continue
                x, y = history(tags[a], i), history(tags[b], j)
                if x is None or y is None:
                    counts['history'] += 1
                    continue
                if (j+3 >= len(bt) or not use[j:j+4].all()
                        or not np.isfinite(z[j:j+4]).all()
                        or not np.isfinite(s[j:j+3]).all()):
                    counts['missing'] += 1
                    continue
                counts['scored'] += 1
                features.append(x + y + [own[j-1], x[0]-y[0], t-at[i]])
                outcome = order(s[j:j+3], np.diff(z[j:j+4]))
                cases.append((pair[0], a, ar[i-1], br[j], int(marks[i-1]),
                              int(own[j-1]), y[-1], *outcome))
            print(a, b, len(bt), counts, file=sys.stderr)
    return np.array(features), cases


def predict(x, y, test):
    train = x[~test]
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(x)), (x-train.mean(axis=0))/scale))
    m = design[~test]
    coef = np.zeros(m.shape[1])
    penalty = np.diag([0] + [10] * x.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-m @ coef))
        gradient = m.T @ (p-y[~test]) + penalty @ coef
        if max(abs(gradient)) < 1e-7:
            return 1 / (1 + np.exp(-design[test] @ coef))
        coef -= np.linalg.solve((m.T * (p*(1-p))) @ m + penalty, gradient)
    raise ArithmeticError('Fit did not converge')


def score(x, cases):
    pair, donor, _, _, cue, own, prior, strict, early, ties = map(np.array, zip(*cases))
    quiet = (own == 0) & (prior == 0)
    shifts = []
    for offset in (10, 30, 60):
        shifted = cue.copy()
        for a in np.unique(donor):
            shifted[donor == a] = np.roll(cue[donor == a], offset)
        shifts.append(shifted)
    predictions = np.empty(len(pair))
    scores = []
    for key in np.unique(pair):
        test = pair == key
        predictions[test] = predict(x, strict, test)
        p = predictions[test]
        y = strict[test]
        base = (p-y)**2
        gains = [base - (np.minimum(1, p+.05*c[test])-y)**2 for c in [cue, *shifts]]
        q = predict(x, early, test)
        alt = (q-early[test])**2 - (np.minimum(1, q+.05*cue[test])-early[test])**2
        scores.append([base.mean(), *(g.mean() for g in gains), alt.mean(),
                       gains[0][quiet[test]].mean()])
        groups = [test & (cue == k) for k in (0, 1)]
        print(key, [(int(strict[g].sum()), int(g.sum())) for g in groups],
              ties[test].sum(), early[test].sum(), quiet[test].sum(), file=sys.stderr)
    print(np.round(np.vstack([scores, np.mean(scores, axis=0)]), 7), file=sys.stderr)
    writer = csv.writer(sys.stdout)
    writer.writerow('pair donor cue_row start_row cue own prior strict early tied base adjusted miss'.split())
    for row, p in zip(cases, predictions):
        q = min(1, p+.05*row[4])
        writer.writerow([*row, p, q, int((q >= .5) != row[7])])


if __name__ == '__main__':
    score(*collect(load(Path(sys.argv[1]))))
