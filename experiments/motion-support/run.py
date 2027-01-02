"""Partition donor-order L by joint support of four prior speeds."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True

import numpy as np
from scipy.optimize import linprog

ORDER = '7ec077bc05a4fbd96d4204c0a88e050f7887d44f9a473a4a6124ed5d2437585b'
TABLES = '882c85384092a3f6ed2bef568eb2ca57fa8f61fabe2962cfdcf497e912bf321f'
ZERO = 1e-8
EPS = 1e-10
PARTS = ('balanced', 'new', 'outside')


def slack(target, donors, dates, balanced):
    # Centering uses sum(w)=1. The last variable bounds every residual.
    delta = (donors - target).T
    n = len(donors)
    a = np.column_stack((np.vstack((delta, -delta)), -np.ones(8)))
    days = np.unique(dates)
    if len(days) != 2:
        raise ValueError('Expected two donor dates')
    eq = [np.r_[np.ones(n), 0]]
    rhs = [1.]
    if balanced:
        eq.append(np.r_[dates == days[0], 0])
        rhs.append(.5)
    result = linprog(np.r_[np.zeros(n), 1], a, np.zeros(8), eq, rhs,
                     bounds=(0, None), method='highs',
                     options=dict(primal_feasibility_tolerance=1e-10,
                                  dual_feasibility_tolerance=1e-10))
    if not result.success:
        raise ValueError(result.message)
    np.testing.assert_allclose(eq @ result.x, rhs, atol=1e-9, rtol=0)
    np.testing.assert_allclose(abs(delta @ result.x[:-1]).max(), result.fun,
                               atol=1e-9, rtol=0)
    return result.fun


def support(data):
    dates, mag, signs = data[1], data[3], data[4]
    recent = mag[:, [0, 3]] * signs[[1, 0]].T
    change = mag[:, [2, 5]] * signs[[3, 2]].T
    speeds = np.column_stack((recent, recent-change))
    rows = []
    for i, day in enumerate(dates):
        train = dates != day
        free, bal = [slack(speeds[i], speeds[train], dates[train], fixed)
                     for fixed in (False, True)]
        if free > bal + ZERO or bal <= ZERO < free:
            raise ValueError(f'Inconsistent support at index {i}')
        rows.append(dict(index=i, date=day, free_slack=free, balanced_slack=bal,
                         balanced=bal <= ZERO, new=bal > ZERO >= free,
                         outside=free > ZERO))
    return rows


def contributions(losses, masks, groups, omit):
    weights = np.zeros(len(losses))
    for day, idx in groups.items():
        if omit and day == '078':
            idx = np.delete(idx, 2)
        weights[idx] = 1 / (3 * len(idx))
    return (masks.T * weights) @ losses


def verdict(inside, outside, count):
    if not count:
        return 'no overlap'
    return 'reject' if inside > EPS or outside <= 0 else 'holds'


def diagnostics(pred, scores, rows, groups):
    zero = np.logical_and.reduce([pred[key][:, 728] == 0
                                  for key in ('authentic', 'near', 'far')])
    free = np.array([row['free_slack'] for row in rows])
    weights = np.zeros(len(rows))
    for day, idx in groups.items():
        weights[idx] = 1 / (3 * len(idx))
        inside = idx[free[idx] <= ZERO]
        outside = idx[free[idx] > ZERO]
        values = scores[outside]
        print(day, 'triple zeros inside/outside', zero[inside].sum(), zero[outside].sum(),
              'outside L +/-/0', (values > 0).sum(), (values < 0).sum(), (values == 0).sum(),
              'outside mm', 1000 * weights[outside] @ values)
    mm = 1000 * weights * scores
    print('third 078 mm', mm[groups['078'][2]])
    for tolerance in (ZERO, .0016, .0018, .002, .01, .02):
        keep = free <= tolerance
        print('free tolerance', tolerance, 'inside', keep.sum(),
              'inside/outside mm', mm[keep].sum(), mm[~keep].sum())


def main(order, cue, motion, fit, root, out):
    if sha256(order.read_bytes()).hexdigest() != ORDER:
        raise ValueError('Unexpected ORDER script')
    tables = [order.parent/'results'/f'batch-{i:02}.csv' for i in range(1, 11)]
    digest = sha256()
    for path in tables:
        digest.update(path.read_bytes())
    if digest.hexdigest() != TABLES:
        raise ValueError('Unexpected ORDER results')
    api = runpy.run_path(str(order))
    donor, parent, data, variants, _, _ = api['prepare'](cue, motion, fit, root)
    groups = parent['groups'](data[1])
    if len(data[1]) != 68 or set(groups) != set(api['DAYS']) or len(groups['078']) != 3:
        raise ValueError('Unexpected sample')
    rows = support(data)
    masks = np.array([[r[k] for k in PARTS] for r in rows])
    np.testing.assert_array_equal(masks.sum(axis=1), 1)
    out.mkdir(parents=True, exist_ok=True)
    donor['write'](out/'support.csv', rows)
    for day, idx in groups.items():
        print(day, 'free inside', sum(~masks[idx, 2]), '/', len(idx),
              PARTS, masks[idx].sum(axis=0))

    ascent = []
    for n, table in enumerate(tables, 1):
        records = api['read'](table)
        ids = np.arange(2000*(n-1)+1, 2000*n+1)
        np.testing.assert_array_equal([int(r['global_id']) for r in records], ids)
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        np.testing.assert_array_equal([r['support'] for r in records],
                                      [str(not x) for x in unsupported])
        if n == 2:
            # Post-score diagnostic only. Check ties before averaging errors.
            for key in ('authentic', 'near', 'far'):
                vals = pred[key].reshape(68, -1)[~masks[:, 2], 728]
                print(key, 'nonzero inside forecasts', np.count_nonzero(vals))
        losses = api['contrasts'](pred, lambda p: parent['mae'](p, data[8]))['L']
        columns = dict(global_id=ids)
        for prefix in ('', 'omit_'):
            parts = contributions(losses, masks, groups, bool(prefix))
            total = parts.sum(axis=0)
            expected = [float(r[prefix+'L']) for r in records]
            np.testing.assert_allclose(total, expected, atol=EPS, rtol=0, equal_nan=False)
            for key, values in zip(PARTS, parts):
                columns[prefix+key] = values
            if not prefix:
                full = total
                ascent.append(parts[:, 8::20])
                if n == 2:
                    diagnostics(pred, losses[:, 728], rows, groups)
            if n == 2:
                inside = parts[:2, 728].sum()
                outside = parts[2, 728]
                keep = ~masks[:, 2]
                if prefix:
                    keep[groups['078'][2]] = False
                print(2729, prefix or 'full', 'inside', inside, 'outside', outside,
                      'L', total[728], verdict(inside, outside, keep.sum()))
        columns['L'] = full
        donor['write'](out/table.name, [dict(zip(columns, row))
                                       for row in zip(*columns.values(), strict=True)])
    parts = np.hstack(ascent)
    inside = parts[:2].sum(axis=0)
    positive = parts.sum(axis=0) > 0
    holds = (inside <= EPS) & (parts[2] > 0)
    print('4 s ascent exact inside zeros', (inside == 0).sum(), '/', inside.size,
          'holds among positive', (holds & positive).sum(), '/', positive.sum())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
