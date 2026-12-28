"""One-pass reciprocal selection under two-sided receiver dropout."""
from collections import defaultdict
import runpy

import numpy as np


def assign(matrix, i, reciprocal, missing=False, drop=None):
    rows = matrix.copy()
    if missing:
        rows[:, i] = False
    if drop is not None:
        rows[drop, :] = False
    hits = np.flatnonzero(rows[i])
    if len(hits) != 1:
        return None
    j = int(hits[0])
    if reciprocal and rows[:, j].sum() != 1:
        return None
    return j


def measure(matrix, i, reciprocal):
    full = assign(matrix, i, reciprocal)
    absent = assign(matrix, i, reciprocal, True) is not None
    both = [assign(matrix, i, reciprocal, True, j) is not None
            for j in range(len(matrix)) if i != j]
    return np.array([1, full == i, full is not None and full != i,
                     full is None, absent, sum(both)/len(both), any(both)])


def main():
    source = runpy.run_path('experiments/id-buoycontest/score.py')
    stats = defaultdict(lambda: np.zeros((2, 7)))
    for day, b, ms, delays in source['panels']():
        for h in range(1, 4):
            matrix = []
            for d in delays:
                _, pred = source['parent']['surface'](b, d, h, ms, True)
                matrix.append((abs(pred-delays[:, h, None]) <= 2.5).any(axis=1))
            matrix = np.stack(matrix)
            for i in range(len(matrix)):
                for r in (0, 1):
                    stats[day][r] += measure(matrix, i, r)
    counts = np.stack([stats[k] for k in sorted(stats)])
    rates = counts/counts[:, :, :1]
    print('date method n correct wrong abstain absent uniform worst')
    for day, panel in [*sorted(stats.items()), ('pooled', counts.sum(axis=0)),
                       ('macro_rates', rates.mean(axis=0))]:
        for label, row in zip(('row', 'mutual'), panel):
            print(day, label, *(f'{x:.6f}' for x in row))
    gain = rates[:, 0, 5]-rates[:, 1, 5]
    omit = (gain.sum()-gain)/(len(gain)-1)
    print('uniform reduction omitting sorted dates', *(f'{x:.6f}' for x in omit))
    print('correct absent uniform reduction', min(rates[:, 1, 1]) >= .5,
          max(rates[:, 1, 4]) <= .05, max(rates[:, 1, 5]) <= .05, min(omit) > 0)


if __name__ == '__main__':
    main()
