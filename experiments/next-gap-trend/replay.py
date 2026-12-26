"""Rebuild the primary T-3397 comparison from public daily sums."""
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np


def replay():
    groups = defaultdict(lambda: defaultdict(Counter))
    with Path(__file__).with_name('dates.csv').open() as f:
        for row in csv.DictReader(f):
            recorder = row.pop('recorder')
            week = date.fromisoformat(row.pop('date')).isocalendar()[:2]
            day = Counter({k: int(v) for k, v in row.items()})
            excluded = sum(day[k] for k in ('clipped', 'irregular', 'nontrend', 'edge'))
            assert day['files'] == 8 and day['quartets'] == excluded + day['cases']
            if day['cases']:
                groups[recorder][week].update(day)
    for recorder, weeks in groups.items():
        ordered = [weeks[k] for k in sorted(weeks)]
        gains = [(w['last'] - w['trend'])/w['cases'] for w in ordered]
        draws = np.random.default_rng(370).choice(gains, size=(10000, len(gains)))
        low, high = np.quantile(draws.mean(axis=1), [.025, .975])
        total = sum(w['cases'] for w in ordered)
        print(f'{recorder}  {total} forecasts in {len(weeks)} weeks  '
              f'gain {np.mean(gains):+.3f} ms  95% [{low:+.3f}, {high:+.3f}]')


if __name__ == '__main__':
    replay()
