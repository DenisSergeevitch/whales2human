"""Post-score only. Summarize leverage without changing any forecast."""
import csv
import runpy
import sys
from collections import defaultdict
from decimal import Decimal as D
from math import exp
from pathlib import Path

import numpy as np


def audit(mode, rows):
    day = np.array([r['date'] for r in rows])
    days, n = np.unique(day, return_counts=True)
    observed = np.array([float(r['y']) for r in rows])
    pred = np.array([[float(r[k]) for k in ('m0', 'm1')] for r in rows])
    errors = (pred - observed[:, None]) ** 2
    daily = np.array([errors[day == d].mean(axis=0) for d in days])
    delta = daily[:, 0] - daily[:, 1]
    counts = defaultdict(set)
    for r in rows:
        counts[r['date']].add(int(r['count']))
    print(mode, 'dates with multiple counts', sum(len(s) > 1 for s in counts.values()))
    for name, loss in [('date', daily), ('row', errors), ('date with n>2', daily[n > 2])]:
        x, y = loss.mean(axis=0)
        print(name, len(loss), f'{x:.9f} {y:.9f} saving {1-y/x:+.6%}')
    print('sparse dates, rows, fraction of net saving', int(sum(n <= 2)),
          n[n <= 2].sum(), f'{delta[n <= 2].sum()/delta.sum():.5%}')
    change = errors[:, 0] - errors[:, 1]
    for i in [change.argmin(), change.argmax()]:
        r = rows[i]
        print('lines', r['a'], r['b'], 'count', r['count'], 'seconds: actual, base, cue',
              *(f'{exp(v):.6f}' for v in [observed[i], *pred[i]]), 'saving', round(change[i], 6))


def flags(grouped, rows):
    calls = {c.line: c for group in grouped.values() for c in group}
    between = inside = close = 0
    for r in rows:
        a, b = calls[int(r['a'])], calls[int(r['b'])]
        group = grouped[a.rec]
        issue = a.start + D('.6')
        between += any(issue < c.start < b.start for c in group)
        inside += b.start < a.end
        close += any(abs(p-q) <= D('.002') for p in a.clicks if p <= issue
                     for c in group if c.line != a.line for q in c.clicks)
    print('intervening start, B before final click, close mark', between, inside, close)


if __name__ == '__main__':
    load = runpy.run_path(str(Path(__file__).with_name('score.py')))['load']
    sections, _ = load(Path(sys.argv[1]), Path(sys.argv[2]))
    with open(sys.argv[3], newline='', encoding='utf-8') as f:
        decisions = list(csv.DictReader(f))
    for kind in ('clean', 'fixed', 'lock', 'screen', 'screen_lock'):
        sample = [r for r in decisions if r['mode'] == kind]
        audit(kind, sample)
        if kind == 'fixed':
            flags(sections, sample)
