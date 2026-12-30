"""Audit the fixed-delay constraint in w03-delay.md. Times in ms."""
import csv
import hashlib
import itertools
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return data.decode('utf-8-sig').splitlines()


cases = list(csv.DictReader(checked(ROOT / 'experiments/paired-starts.csv',
    '72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4')))
rows = list(csv.DictReader(checked(Path(sys.argv[1]),
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')))
page = checked(ROOT / 'theories/failed/may-deadline.md',
    '8f3c8c43e0c4fa672f9eeb92f779effe5d84e0d3e6abd55e12238f6735043284')


def marks(case):
    if case['earlier'] == 'A6':
        for label in ('Earlier', 'Later'):
            line, = [s for s in page if s.startswith('| ' + label + ' | 1,')]
            yield [int(t.replace(',', '')) / 60 for t in line.split('|')[2].split('·')]
    else:
        pair = [rows[int(case[k])-2] for k in ('earlier', 'later')]
        assert pair[0]['Whale'] != pair[1]['Whale']
        for row in pair:
            assert row['REC'] == case['recording']
            yield list(itertools.accumulate(
                [1000*float(row[f'ICI{i}']) for i in range(1, 5)],
                initial=1000*float(row['TsTo'])))


def fits(x, e):
    return (all(lo-e <= v-u <= hi+e for u, v, lo, hi in
                zip(x, x[1:], (200,200,100,100), (320,320,200,200)))
            and 5*(x[2]-x[0])-7*(x[4]-x[2]) >= -12*e)


for case in cases:
    if case['both_split'] != '1':
        continue
    a, b = marks(case)
    assert fits(a, 0) and fits(b, 0)
    if case['earlier'] != 'A6':
        assert abs(b[0]-a[0]-float(case['lag_ms'])) <= .001
    times = sorted(a+b)
    assert times[1]-times[0] > 4
    errors = []
    print(case['earlier'], 'A indices (0-based), copy, own, order')
    for extra in itertools.combinations(range(1, 10), 4):
        idx = (0,) + extra
        x = [times[i] for i in idx]
        y = [t for i, t in enumerate(times) if i not in idx]
        if fits(x, 4) and fits(y, 4):
            copy = y[4] - (x[4]+y[3]-x[3])
            own = y[4] - (2*y[3]-y[2])
            ordered = min(y[4]-max(x[4], y[3]), y[3]-x[3]) > 4
            errors.append(abs(copy))
            print('*' if x == a else ' ', idx, f'{copy:.3f} {own:.3f}', ordered)
    print(len(errors), 'of 126, minimum excess', round(max(0, min(errors)-8), 3))
