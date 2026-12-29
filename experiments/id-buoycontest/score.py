"""Conditional compatibility of competing S09 delay vectors."""
from collections import defaultdict
import runpy

import numpy as np

parent = runpy.run_path('experiments/bearing-neighbors/check.py')


def key(r):
    return tuple(r[k] for k in ('wave', 'date', 'file', 'seg_start', 'ref'))


def panels():
    records = defaultdict(list)
    for r in parent['table']('s09-3of4-pace-clicks.tsv'):
        if r['is_3of4'] == '0' and all(r['tau_'+j+'_ms'] for j in 'ABCD'):
            records[key(r)].append(r)
    for row in parent['table']('s09-3of4-pace-buoys.tsv'):
        order, b, ms = parent['geometry'](row)
        chosen = {}
        for r in records[key(row)]:
            t = float(r['t_abs_s'])
            rank = abs(t-float(row['t0_abs'])), t
            d = np.array([float(r['tau_'+j+'_ms']) for j in order])
            if rank[0] <= 1 and np.isfinite(d).all():
                if r['tid'] not in chosen or rank < chosen[r['tid']][0]:
                    chosen[r['tid']] = rank, d-d[0]
        if len(chosen) >= 2:
            yield row['date'], b, ms, np.stack([d for _, d in chosen.values()])


def outcomes(mask, i):
    rivals = int(mask.sum())-int(mask[i])
    return np.array([1, mask[i] and not rivals, not mask[i] and rivals == 1,
                     mask.sum() != 1, rivals > 0, rivals == 1], dtype=int)


def main():
    stats = defaultdict(lambda: np.zeros((2, 6), int))
    snapshots = defaultdict(int)
    for day, b, ms, delays in panels():
        snapshots[day] += 1
        for i, d in enumerate(delays):
            for h in range(1, 4):
                _, pred = parent['surface'](b, d, h, ms, True)
                grid = np.any(abs(delays[:, h, None]-pred) <= 2.5, axis=1)
                bounds = np.ones(len(delays), bool)
                for j in range(4):
                    if j != h:
                        limit = ms*np.linalg.norm(b[j]-b[h])+2.5+0.5*(j != 0)
                        bounds &= abs(delays[:, h]-d[j]) <= limit
                stats[day] += np.stack([outcomes(m, i) for m in (grid, bounds)])
    print('date snapshots | grid then bounds: queries correct wrong abstain rival absent_unique')
    for day in sorted(stats):
        print(day, snapshots[day], *stats[day].ravel())
    print('pool', sum(snapshots.values()), *sum(stats.values()).ravel())
    counts = np.stack([stats[k] for k in sorted(stats)])
    rates = counts/counts[:, :, :1]
    macro = rates.mean(axis=0)
    print('equal dates', *(f'{x:.6f}' for x in macro.ravel()))
    gains = rates[:, 0, 1]-rates[:, 1, 1]
    omissions = (gains.sum()-gains)/(len(gains)-1)
    print('correct gains omitting each sorted date', *(f'{x:.6f}' for x in omissions))
    print('support correct absent gain', sum(counts[:, 0, 0] >= 30) >= 3,
          min(rates[:, 0, 1]) >= .5, max(rates[:, 0, 5]) <= .05, min(omissions) > 0)


if __name__ == '__main__':
    main()
