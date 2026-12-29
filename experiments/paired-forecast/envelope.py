"""Post-result bound for all common multipliers of the conditional odds ratio."""
import os
from pathlib import Path
import sys

for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import forecast
from joint import cells, fit_fold


def collect(args):
    plan, _ = forecast.prepare(args.source, args.directory, args.tools, args.labels, args.all_files)
    sample = forecast.build(plan)[0][0]
    x = np.array([v.features for v in sample])
    y = np.array([v.category for v in sample])
    m = np.array([v.moved for v in sample])
    day = np.array([v.day for v in sample])
    c = x[:, 0].astype(bool)
    x = np.column_stack((x, c[:, None]*x[:, [2, 7, -2]]))
    theta = np.empty((len(x), 3))
    for k in np.unique(day):
        test = day == k
        pr, base = fit_fold(x, y, m, c, ~test)
        theta[test, :2] = pr[test, 2:]
        theta[test, 2] = base
    flags = (c, np.array([v.stale for v in sample]), np.array([v.lead for v in sample]))
    idx = 2*y + 1 - m.astype(int)
    return theta, idx, day, flags


def explore(theta, idx, day, flag, label):
    groups, counts = np.unique(day, return_counts=True)
    take = flag & (idx < 4)
    p, q, k = theta[take].T
    index = np.arange(len(p)), idx[take]
    diag = np.isin(idx[take], (0, 3))
    w = np.array([(day[take] == g) / n for g, n in zip(groups, counts)])
    base = cells(p, q, k)
    logs = np.log(base[index])
    gradient = (np.where(diag, 1., -1.) / base[index]) / (1/base).sum(1)
    print(label, 'non-E marks', len(p), 'derivative at zero', f'{(w @ gradient).mean():+.9f}')
    step = .005
    grid = np.arange(-1600, 1601) * step
    ys = []
    for u in grid:
        z = np.log(cells(p, q, k*np.exp(u))[index])-logs
        ys.append(w @ z)
    scores = np.array(ys)
    # Upper bounds for unbounded tails: use the favourable limit per cell.
    low, high = np.maximum(0., p+q-1), np.minimum(p,q)

    def limit(x):
        return np.stack((x, p-x, q-x, (1-p)-q+x), axis=1)[index]

    left = np.where(diag, cells(p,q,k*np.exp(grid[0]))[index], limit(low))
    right = np.where(diag, limit(high), cells(p,q,k*np.exp(grid[-1]))[index])
    tails = np.array([w @ (np.log(z)-logs) for z in [left,right]])
    weight = w.sum(1)

    def bound(keep, verbose):
        vals = scores[:, keep].mean(1)
        ends = tails[:, keep].mean(1)
        error = weight[keep].mean()*step**2/4
        if verbose:
            print('  tails', *[f'{z:+.8f}' for z in ends], 'interpolation error', f'{error:.9f}')
            for h in (grid <= 0, grid >= 0):
                j = np.argmax(vals[h])
                lo = vals[h][j]
                print('  grid factor', f'{np.exp(grid[h][j]):.5f}',
                      'gain', f'{lo:+.9f}', 'upper', f'{max(lo+error, ends[int(h[-1])]):+.9f}')
        return vals.max(), max(vals.max()+error, ends.max())

    bound(np.ones(len(groups), dtype=bool), True)
    if label == 'primary':
        for i in range(len(groups)):
            lo, hi = bound(np.arange(len(groups)) != i, False)
            print('  omit', i+1, f'{lo:+.9f}', f'{hi:+.9f}')


def main(args):
    theta, idx, day, flags = collect(args)
    for flag, label in zip(flags, ('primary', 'stale', 'lead')):
        explore(theta, idx, day, flag, label)


if __name__ == '__main__':
    main(forecast.parse())
