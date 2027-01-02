"""Chronological prediction on reused, retrospectively eligible coda rows."""
from collections import Counter, defaultdict
import csv
import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import statistics as st
import sys

import numpy as np

DIGESTS = {
    'EC1': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'gulf': 'd2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d',
    'pacific': 'f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944',
    'pairs': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
}


def read(path, kind):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != DIGESTS[kind]:
        raise ValueError(f'Unexpected version for {kind}')
    return csv.DictReader(raw.decode('utf-8-sig').splitlines())


def ns(value):
    scaled = Decimal(value or '0')*10**9
    assert scaled == int(scaled)
    return int(scaled)


def roster(kind, path):
    omitted, records = Counter(), []
    dates = {}

    def root(d):
        while dates.setdefault(d, d) != d:
            d = dates[d]
        return d

    if kind == 'EC1':
        second = {int(r['click_twice'] or max(int(r['line']), int(r['other_line'])))
                  for r in read('tools/coda-pairs.csv', 'pairs') if r['table']=='DominicaCodas'}
    for line, r in enumerate(read(path, kind), 2):
        if kind == 'EC1':
            if r['Clan'] != kind:
                omitted['clan'] += 1
                continue
            if line in second:
                omitted['second view'] += 1
                continue
            if r['codaNUM2018'] in ('5734', '6574', '6754'):
                omitted['schema'] += 1
                continue
            d = datetime.datetime.strptime(r['Date'].replace('/', '-'), '%d-%m-%Y')
            day = fileday = d.strftime('%Y%m%d')
            if not ('2005' <= day[:4] <= '2012' or '2014' <= day[:4] <= '2016'):
                omitted['period'] += 1
                continue
        else:
            fileday = r['recording'][:8]
            day = r['utc'][:10].replace('-', '') or fileday
            if r['recorder']=='dep04_s9' and fileday >= '20200402':
                omitted['repeat'] += 1
                continue
            if r['grade'] != 'clear':
                omitted['grade'] += 1
                continue
        n = int(r['nClicks'])
        if not 5 <= n <= 10:
            omitted['length'] += 1
            continue
        g = [ns(r[f'ICI{i}']) for i in range(1, n)]
        if min(g) < 15000000:
            omitted['gap'] += 1
            continue
        a, b = root(day), root(fileday)
        dates[max(a, b)] = min(a, b)
        # Store twice the target in ns, allowing half-unit outcomes.
        records.append((day, line, n, g[0], g[1], g[2]+g[3]))
    blocks = defaultdict(list)
    for day, *entry in records:
        blocks[root(day)].append(entry)
    days = sorted(blocks)
    split = sum(d < '2013' for d in days) if kind=='EC1' else len(days)//2
    print(kind, 'omitted', dict(omitted), 'accepted', len(records))
    print('Dates sharing an earlier block', {d:root(d) for d in sorted(dates) if root(d)!=d})
    print('Training dates, calls', split, sum(len(blocks[d]) for d in days[:split]))
    print(' '.join(f'{d}:{len(blocks[d])}' for d in days[:split]))
    print('Test dates, calls', len(days)-split, sum(len(blocks[d]) for d in days[split:]))
    return [np.array(blocks[d]) for d in days[:split]], {d:np.array(blocks[d]) for d in days[split:]}


def exact(x, v):
    return max(Fraction(max(int(i), int(j)), min(int(i), int(j))) for i, j in zip(x, v))


def donors(training, target):
    """Minimax proportional gap distance. Verify rank choices with fractions."""
    choices = []
    for j, pool in enumerate(training):
        low, high = np.minimum(pool, target), np.maximum(pool, target)
        ratios = (high/low).max(axis=1)
        z = ratios.argmin()
        if (ratios == ratios[z]).sum() > 1:
            z = min(np.flatnonzero(ratios == ratios[z]), key=lambda k: exact(pool[k], target))
        choices.append((exact(pool[z], target), j, int(z)))
    return sorted(choices)[:5]


def audit(training, target):
    # Second search in exact integer arithmetic, independent enumeration.
    best = []
    for j, values in enumerate(training):
        p, q = 0, 0
        for i, row in enumerate(values.tolist()):
            a, b = max(row[0], target[0]), min(row[0], target[0])
            if len(row) > 1:
                c, d = max(row[1], target[1]), min(row[1], target[1])
                if c*b > a*d:
                    a, b = c, d
            if i == 0 or a*q < b*p:
                p, q, pos = a, b, i
        best.append((Fraction(p, q), j, pos))
    return sorted(best)[:5]


def fmt(values):
    return ' '.join(f'{x:.5f}' for x in values)


def evaluate(train, test):
    if min(len(train), len(test)) < 5:
        print('Insufficient blocks')
        return
    constant = st.median([int(x) for a in train for x in a[:, 4]])
    pair = [a[:, 2:4] for a in train]
    pace = [x.sum(axis=1, keepdims=True) for x in pair]
    print('Block, n, MAE ms: pair, span, constant, second, extrapolated, same-length random')
    rows, misses = [], []
    for day, data in test.items():
        errors = []
        for line, n, x, y, truth in data:
            predicted = []
            for features, target in [(pair, [int(x), int(y)]), (pace, [int(x+y)])]:
                near = donors(features, target)
                assert near == audit(features, target)
                values = [int(train[j][i, 4]) for _, j, i in near]
                pred = st.median(values)
                assert pred == sorted(values)[2]
                predicted.append(pred)
            forecasts = predicted + [constant, 2*y, max(0, 4*y-2*x)]
            losses = [abs(float(v)-truth) for v in forecasts]
            assert losses[0] == abs(int(truth)-int(predicted[0]))
            random_error = np.abs(data[data[:, 1] == n, 4]-predicted[0]).mean()
            errors.append(losses + [random_error])
            misses.append((losses[0]-min(losses[2:4]), day, line))
        e = np.mean(errors, axis=0)/2e6
        assert all(abs(st.fmean(v)/2e6-k)<1e-9 for v, k in zip(zip(*errors), e))
        rows.append(e)
        print(day, len(data), fmt(e))
    print('Largest excess losses over better baseline: ms, block, CSV line')
    for loss, day, line in sorted(misses, reverse=True)[:3]:
        print(f'{loss/2e6:.5f}', day, line)
    x = np.array(rows)

    def gains(a):
        return 1-a[..., 0:1]/a[..., 2:4]

    print('Overall', fmt(x.mean(axis=0)))
    g = gains(x.mean(axis=0))
    print('Relative gain vs constant, second', fmt(g))
    rng = np.random.default_rng(44)
    b = x[rng.integers(len(x), size=(5000, len(x)))].mean(axis=1)
    if np.any(b[:, 2:4] == 0):
        raise ValueError('Undefined bootstrap denominator')
    for q, label in ((.025, 'lower'), (.975, 'upper')):
        print('Bootstrap', label, fmt(np.quantile(gains(b), q, axis=0)))
    leave = gains(np.array([np.delete(x, i, axis=0).mean(axis=0) for i in range(len(x))]))
    biggest = max(test, key=lambda d:len(test[d]))
    print('Omit', biggest, fmt(leave[list(test).index(biggest)]))
    print('Omission min/max', fmt(leave.min(axis=0)), fmt(leave.max(axis=0)))
    print('Pass', bool(min(g.min(), leave.min()) >= .05))


if __name__ == '__main__':
    tie = [np.array([[40, 80], [160, 20]]) for i in range(6)]
    assert donors(tie, [80, 40]) == [(2, j, 0) for j in range(5)]
    shape = [np.array([[40, 60], [75, 25]]) for i in range(5)]
    assert donors(shape, [75, 25])[0][2] == 1
    assert donors([a.sum(axis=1, keepdims=True) for a in shape], [100])[0][2] == 0
    for kind in ('EC1', 'gulf', 'pacific'):
        path = sys.argv[1] if kind == 'EC1' else f'experiments/coda-catalogue/codas-{kind}.csv'
        evaluate(*roster(kind, path))
