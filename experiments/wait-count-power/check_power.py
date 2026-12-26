"""T02 #1586. Rebuild #1327 events with the integer reader; check both grids."""
import csv
import runpy
import sys
from itertools import product
from pathlib import Path

import numpy as np

REPS = 400
GRID = tuple(product((4, 6, 8, 12, 16, 24), (3, 5, 10, 20)))


def inputs(s01, s19):
    reader = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'wait-count' / 'check.py'))
    rows = [r for r in reader['rebuild'](s01, s19) if r[0] == 'screen']
    # Match the order of the redraw pool: excerpt, start, source line.
    with s01.open(encoding='utf-8-sig', newline='') as f:
        order = {i: (r['REC'], reader['ticks'](r['TsTo']), i)
                 for i, r in enumerate(csv.DictReader(f), 2)}
    rows.sort(key=lambda r: order[r[2]])
    if (len(rows), len({r[1] for r in rows}), len({r[3] for r in rows})) != (110, 11, 98):
        raise ValueError('wrong screen pool')
    x = np.array([[1., *r[-1]] for r in rows])
    for col in x.T:
        col[np.isnan(col)] = np.median(col[np.isfinite(col)])
    y = np.array([r[5] for r in rows])
    z = np.array([r[4] for r in rows], float)
    q, _ = np.linalg.qr(x)
    pred = q @ (q.T @ y)
    sd = np.linalg.norm(y - pred) / np.sqrt(len(y) - x.shape[1])
    return x, z, pred, sd


def read_grid(path):
    rates = {}
    with path.open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            key = int(row['dates']), int(row['per_date']), float(row['beta'])
            rate = float(row['pass'])
            if key in rates or int(row['reps']) != REPS or not 0 <= rate <= 1:
                raise ValueError(f'invalid cell: {key}')
            rates[key] = rate
    if rates.keys() != {(*g, b) for g in GRID for b in (0, -.05, -.10, -.15)}:
        raise ValueError('incorrect or incomplete grid')
    return rates


def trial(x, z, y, d, n):
    # Direct least squares; each column is a response on the same features.
    design = np.column_stack((x, z))
    loss = np.zeros((2, y.shape[1]))
    negative = np.zeros(y.shape[1], dtype=int)
    deficient = False
    for fold in range(d):
        train = np.arange(d*n) // n != fold
        for j, matrix in enumerate((x, design)):
            coef, _, rank, _ = np.linalg.lstsq(matrix[train], y[train], rcond=1e-15)
            delta = matrix[~train] @ coef - y[~train]
            loss[j] += (delta**2).sum(axis=0)
            if j == 1:
                negative += coef[-1] < 0
                deficient |= rank < matrix.shape[1]
    # Every test fold has n rows, so pooled and date-equal ratios coincide.
    return (loss[1] <= .99*loss[0]) & (3*negative >= 2*d), deficient


def review_check(x, z, pred, sd, indices, errors, old_rate):
    """Recount the disputed 6 x 20 result without changing any decision."""
    def passes(ix, noise):
        y = pred[ix] - .10*(z[ix]-z.mean()) + sd*noise
        return int(trial(x[ix], z[ix], y[:, None], 6, 20)[0][0])

    count = sum(passes(ix, e) for ix, e in zip(indices, errors, strict=True))
    if count / REPS != old_rate:
        raise ValueError(f'6x20 replay mismatch: {count}')
    print(f'6x20 original fitted-SD draws: {count}/{REPS}')
    rng = np.random.default_rng(1586)
    total = 20_000
    k = sum(passes(rng.integers(len(z), size=120), rng.standard_normal(120))
            for _ in range(total))
    p = k / total
    se = np.sqrt(p*(1-p)/REPS)
    print(f'Review diagnostic only: {k}/{total} ({p:.2%}); '
          f'MCSE={100*np.sqrt(p*(1-p)/total):.2f} pp; SE for 400={100*se:.2f} pp')
    # The last two numerators are reported by the reviewer, not our draws.
    for observed in (count, 257, 255):
        print(f'{observed}/{REPS}: {(observed/REPS-p)/se:+.2f} SE from long run')


def main(s01, s19, planned, fitted):
    grids = [read_grid(p) for p in (planned, fitted)]
    x, z, pred, sd = inputs(s01, s19)
    rng = np.random.default_rng(1328)
    for d, n in GRID:
        indices = rng.integers(len(z), size=(REPS, d*n))
        errors = rng.standard_normal(indices.shape)
        if (d, n) == (6, 20):
            review_check(x, z, pred, sd, indices, errors, grids[1][d, n, -.10])
        hits, retained = np.zeros((2, 2), dtype=int)
        failures = 0
        for ix, noise in zip(indices, errors, strict=True):
            y = pred[ix, None] + noise[:, None] * np.array([1.4238, sd])
            passed, deficient = trial(x[ix], z[ix], y, d, n)
            hits += passed
            failures += int(deficient)
            if not deficient:
                retained += passed
        for j, grid in enumerate(grids):
            if grid[d, n, 0.] != hits[j] / REPS:
                raise ValueError(f'null mismatch: {(d, n, j)}, computed {hits[j]}')
        if max(hits) > REPS // 10:
            print(f'{d}x{n}: null={hits.tolist()} deficient={failures} retained={retained.tolist()}')
    print('All 24 null counts match at both noise scales.')
    # Previous independent-draw check, only for the original fitted SD.
    rng = np.random.default_rng(777)
    k = 0
    for _ in range(REPS):
        ix = rng.integers(len(z), size=12*20)
        y = pred[ix] - .10*(z[ix]-z.mean()) + sd*rng.standard_normal(len(ix))
        k += int(trial(x[ix], z[ix], y[:, None], 12, 20)[0][0])
    p, q = k/REPS, grids[1][12, 20, -.10]
    se = np.sqrt((p*(1-p) + q*(1-q)) / REPS)
    if abs(p-q) > 2*se:
        raise ValueError('seed-777 check outside two combined standard errors')
    print(f'Seed 777 arithmetic check: {k}/{REPS}, within two combined SE.')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
