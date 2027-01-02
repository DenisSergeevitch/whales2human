"""Rescore frozen donor-order paths for net rise."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.dont_write_bytecode = True
ORDER = '7ec077bc05a4fbd96d4204c0a88e050f7887d44f9a473a4a6124ed5d2437585b'
DAYS = ('078', '090', '091')
EPS = 1e-10
PRIMARY = 2729


def targets(paths):
    down, up, _, signed = paths.reshape(len(paths), -1, 4, 5).transpose(2, 0, 1, 3)
    rise = np.maximum(up - down, 0)
    np.testing.assert_allclose(rise, np.maximum(-signed, 0), atol=EPS, rtol=0,
                               equal_nan=False)
    return up, rise


def contrasts(truth, persistence, actual, near, far):
    loss = abs(actual - truth)
    borrowed = (abs(near - truth) + abs(far - truth)) / 2
    return abs(persistence - truth) - loss, borrowed - loss


def summarize(values, groups):
    daily = np.stack([values[groups[d]].mean(axis=0) for d in DAYS])
    omitted = daily.copy()
    omitted[0] = values[np.delete(groups['078'], 2)].mean(axis=0)
    if not (np.isfinite(daily).all() and np.isfinite(omitted).all()):
        raise ValueError('Nonfinite score')
    return daily.mean(axis=0), omitted.mean(axis=0), daily


def verify(records, ids, support, gross):
    if len(records) != 2000:
        raise ValueError('Unexpected parent batch size')
    ascent = [records[i % 2000] for i in ids - 1]
    for row, gid, ok in zip(ascent, ids, support):
        if int(row['global_id']) != gid or row['support'] != str(ok):
            raise ValueError(f'Parent ID or support mismatch at {gid}')
    for key, values in zip(('L', 'omit_L'), gross[:2]):
        np.testing.assert_allclose(values.ravel(), [float(r[key]) for r in ascent],
                                   atol=EPS, rtol=0, equal_nan=False, err_msg=key)


def main(order, cue, motion, fit, root, out):
    if sha256(order.read_bytes()).hexdigest() != ORDER:
        raise ValueError('Unexpected donor-order script')
    api = runpy.run_path(str(order))
    donor, parent, data, variants, _, _ = api['prepare'](cue, motion, fit, root)
    groups = parent['groups'](data[1])
    truth, persistence = targets(data[8]), targets(data[6])
    undone = (truth[0][:, 0] > 0) & (truth[1][:, 0] == 0)
    print('Positive ascent with zero rise, seconds 1–5', undone.sum(axis=0).tolist())
    for day in DAYS:
        print(day, 'cases', len(groups[day]), 'undone', undone[groups[day]].sum(0).tolist())

    out.mkdir(parents=True, exist_ok=True)
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        paths = [truth, persistence, *(targets(pred[k]) for k in ('authentic', 'near', 'far'))]
        (_, gross_values), (movement, borrowed) = [contrasts(*args) for args in zip(*paths)]
        gross = summarize(gross_values, groups)
        motion_gain = summarize(movement, groups)
        timing_gain = summarize(borrowed, groups)
        # Parent blocks contain descent, ascent, total and signed depth, five each.
        offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
        ids = 2000 * (n - 1) + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        verify(api['read'](order.parent / 'results' / name), ids, support, gross)
        columns = dict(motion=motion_gain[0], borrowed=timing_gain[0],
                       omit_motion=motion_gain[1], omit_borrowed=timing_gain[1])
        rows = []
        for i, gid in enumerate(ids):
            row = dict(global_id=int(gid), **{k: float(v.flat[i]) for k, v in columns.items()},
                       support=bool(support[i]))
            rows.append(row)
            if gid == PRIMARY:
                for label, result in [('gross L', gross), ('motion', motion_gain),
                                      ('borrowed', timing_gain)]:
                    print(label, 'full', result[0].flat[i], 'omitted', result[1].flat[i],
                          'daily', dict(zip(DAYS, result[2].reshape(3, -1)[:, i].tolist())))
                print(row, 'passes', row['support'] and all(row[k] > EPS for k in columns))
        donor['write'](out / name, rows)
    print('Verified parent L, omit_L and support for 5000 ascent components')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
