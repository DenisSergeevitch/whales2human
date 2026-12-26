"""Recompute date-weighted contrasts and intervals from the small public table."""
import csv
from pathlib import Path

import numpy as np


def replay(rows):
    values = []
    totals = np.zeros(2, dtype=int)
    for row in rows:
        counts = [int(row[key]) for key in ('double', 'ordinary')]
        if min(counts) == 0:
            continue
        totals += counts
        scores = []
        for group in ('double', 'ordinary'):
            left, mid, right = [float(row[group + '_' + k]) for k in ('left', 'middle', 'right')]
            scores.append(mid - (left + right) / 2)
        values.append(scores[0] - scores[1])
    n = len(values)
    print(n, 'paired dates, double and ordinary counts', *totals)
    if n < 2:
        return
    rng = np.random.default_rng(672)
    indices = rng.integers(n, size=(10000, n))
    estimates = np.mean(np.asarray(values)[indices], axis=1)
    low, high = np.percentile(estimates, [2.5, 97.5])
    print(f'excess {np.mean(values):.5f} CI {low:.5f} {high:.5f}')


if __name__ == '__main__':
    with Path(__file__).with_name('dates.csv').open() as stream:
        table = list(csv.DictReader(stream))
    for sensor in ('RH402', 'RH408'):
        for view in ('all', 'guard'):
            print(sensor, view, end=' ')
            replay(r for r in table if r['sensor'] == sensor and r['view'] == view)
