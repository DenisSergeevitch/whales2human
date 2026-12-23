"""Predict next-minute vertical velocity variance on the pinned Azores table.

Run python3 -I experiments/azores_buzz_order.py FILE [--cases]. Requires NumPy.
"""
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import sys

import numpy as np

SHA = '48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54'
DEPTH = 'Dive depth [m]'
DV = 'Dive depth var [m]'
VV = 'Dive v vert var [m/s]'
BUZZ = 'Dive no buzzes [#]'


def windows(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Expected PANGAEA.964726 UTF-8 text export')
    records = defaultdict(dict)
    ids, dates = defaultdict(set), defaultdict(set)
    for line, r in enumerate(csv.DictReader(raw.decode().split('*/\n')[1].splitlines(),
                                            delimiter='\t'), 48):
        if int(r['DDU [s]']) != 60:
            continue
        unit = r['Event']
        t = datetime.fromisoformat(r['Date/Time'])
        if t in records[unit]:
            raise ValueError('Two observations in a minute')
        ids[unit].add(r['Spec ID'])
        dates[t.date()].add(unit)
        records[unit][t] = (line, r)
    if (any(len(group) != 1 for group in [*ids.values(), *dates.values()])
            or len(set.union(*ids.values())) != len(records)):
        raise ValueError('Check grouping before scoring')
    counts, samples = Counter(), []
    for unit, clock in sorted(records.items()):
        for t, (line, current) in sorted(clock.items()):
            counts['minutes'] += 1
            ts = [t + timedelta(minutes=j) for j in (-2, -1, 0, 1)]
            if any(k not in clock for k in ts):
                counts['gap or edge'] += 1
                continue
            rows = [clock[k][1] for k in ts]
            if any(r['Dive no'] != current['Dive no'] for r in rows):
                counts['cross dive'] += 1
                continue
            values = [[float(r[col] or 'nan') for col in (DEPTH, DV, VV)] for r in rows]
            pair = [float(r[BUZZ] or 'nan') for r in rows[1:3]]
            if (not all(math.isfinite(v) for x in values for v in x)
                    or min(v for x in values for v in x[1:]) < 0
                    or not all(v.is_integer() and v >= 0 for v in pair)):
                counts['missing'] += 1
                continue
            if (pair[0] > 0) == (pair[1] > 0):
                counts['both positive' if pair[0] else 'both zero'] += 1
                continue
            samples.append((unit, t.year, current['Dive no'], line, values, pair))
    print('dates', len(dates), 'records', len(ids), dict(counts), 'eligible', len(samples))
    return samples


def features(sample, reverse):
    _, _, _, _, values, pair = sample
    _, b, c, d = reversed(values) if reverse else values
    change = c[0] - b[0]
    cue = int(pair[0 if reverse else 1] > 0)
    return [c[0], change, abs(change), math.log1p(b[1]), math.log1p(b[2]),
            math.log1p(c[1]), math.log1p(c[2]), math.log1p(sum(pair)), cue,
            math.log1p(d[2])]


def evaluate(samples, reverse):
    matrix = np.array([features(r, reverse) for r in samples])
    x, y = matrix[:, :-1], matrix[:, -1]
    group = np.array([row[0] for row in samples])
    out = np.array([row[1] == 2019 for row in samples])
    training = Counter(group[~out])
    w = np.array([1 / len(training) / training[u] for u in group[~out]])
    mu = w @ x[~out]
    sd = np.sqrt(w @ (x[~out] - mu)**2)
    z = (x - mu) / np.where(sd > 0, sd, 1)
    intercept = w @ y[~out]

    def model(features):
        train = features[~out]
        gram = train.T @ (w[:, None] * train)
        slopes = np.linalg.solve(gram + .01 * np.eye(train.shape[1]),
                                 train.T @ (w * (y[~out] - intercept)))
        return intercept + features[out] @ slopes, slopes[-1]

    base, _ = model(z[:, :-1])
    full, beta = model(z)
    swapped = full + beta * (1 - 2 * x[out, -1]) / sd[-1]
    pred = np.maximum(np.column_stack([x[out, 6], base, full, swapped]), 0)
    losses = (pred - y[out, None])**2
    print('backward' if reverse else 'forward', 'standardized slope', beta)
    means, contribution = [], np.empty(sum(out))
    labels = group[out]
    print('event n late copy base full swap gain wins/ties/losses deletion')
    for unit in sorted(set(labels)):
        mask = labels == unit
        means.append(losses[mask].mean(axis=0))
        contribution[mask] = (losses[mask, 1] - losses[mask, 2]) / sum(mask) / len(set(labels))
    gain = np.subtract(*np.array(means).T[1:3])
    for u, name in enumerate(sorted(set(labels))):
        mask = labels == name
        savings = contribution[mask]
        print(name, sum(mask), int(sum(x[out, -1][mask])), *means[u], gain[u],
              sum(savings > 0), sum(savings == 0), sum(savings < 0),
              (gain.sum() - gain[u]) / (len(gain) - 1))
    avg = np.mean(means, axis=0)
    print('equal', *avg, 'gain', gain.mean(), 'relative', gain.mean() / avg[1])
    print('pooled', *losses.mean(axis=0))
    signs = list(itertools.product([-1, 1], repeat=len(gain)))
    print('sign tail', sum(np.mean(s * gain) >= gain.mean() - 1e-12 for s in signs), '/', len(signs))
    cases = [s for s, test in zip(samples, out) if test]
    for i in ([np.argmin(contribution), np.argmax(contribution)] if '--cases' not in sys.argv
              else range(len(cases))):
        print('case', cases[i][0], cases[i][3], int(x[out, -1][i]), y[out][i], *pred[i],
              contribution[i])
    return beta, avg, gain, gain.mean() / avg[1]


def main(path):
    samples = windows(path)
    sufficient = True
    for test in (False, True):
        rows = [r for r in samples if (r[1] == 2019) == test]
        counts = Counter((r[0], r[5][1] > 0) for r in rows)
        print('test' if test else 'train', len(rows), 'dives', len({(r[0], r[2]) for r in rows}),
              'events', len({r[0] for r in rows}), 'orders', dict(sorted(counts.items())))
        sufficient &= len(rows) >= 100 and (not test or len(counts) == 10)
    beta, avg, gain, relative = evaluate(samples, False)
    backward = evaluate(samples, True)[3]
    if not sufficient:
        print('inconclusive coverage')
    elif gain.mean() <= 0 or beta <= 0:
        print('retire')
    elif relative >= .01 and min(gain) > 0 and avg[2] < min(avg[0], avg[3]) and relative > backward:
        print('candidate')
    else:
        print('inconclusive')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
