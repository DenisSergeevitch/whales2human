"""Score individual upward steps on the frozen net-rise paths."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.dont_write_bytecode = True
RISE = 'd0192095aa293cad668ec92bfc789392ada8cf7c93c9498dc38e3b4c13f942db'
EPS = 1e-10
KEYS = ('motion', 'borrowed', 'omit_motion', 'omit_borrowed')


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected script {path.name}')
    return runpy.run_path(str(path))


def steps(up, paths):
    signed = paths.reshape(len(paths), -1, 4, 5)[:, :, 3]
    increments = np.diff(up, axis=-1, prepend=0.)
    check = np.maximum(-np.diff(signed, axis=-1, prepend=0.), 0.)
    np.testing.assert_allclose(increments, check, atol=EPS, rtol=0, equal_nan=False)
    return increments


def scores(rise, groups, paths):
    motion, borrowed = rise['contrasts'](*paths)
    full, omitted, daily = rise['summarize'](np.stack((motion, borrowed), axis=-1), groups)
    return np.concatenate((full, omitted), axis=-1), daily


def verify(records, ids, support, endpoint, local):
    if len(records) != 500:
        raise ValueError('Expected 500 parent rows')
    for row, gid, ok in zip(records, ids, support):
        if int(row['global_id']) != gid or row['support'] != str(ok):
            raise ValueError(f'Parent ID or support mismatch at {gid}')
    expected = [[float(row[k]) for k in KEYS] for row in records]
    np.testing.assert_allclose(endpoint.reshape(500, 4), expected,
                               atol=EPS, rtol=0, equal_nan=False)
    np.testing.assert_allclose(local[:, 0], endpoint[:, 0],
                               atol=EPS, rtol=0, equal_nan=False)


def primary(values, support):
    gains = values[:4].mean(axis=0)
    return gains, bool(support[:4].all() and (gains > EPS).all())


def report(days, values, daily, support, endpoint):
    print('Model 137 gains (m)', *KEYS)
    print('Parent 2729', *endpoint[3])
    for second, row in enumerate(values, 1):
        print('Step', second, *row, 'support', support[second-1])
    for day, row in zip(days, daily):
        print(day, 'motion borrowed', *row[:4].mean(axis=0))
    gains, passed = primary(values, support)
    print('Mean steps 1–4', *gains, 'passes', passed)


def main(rise, order, cue, motion, fit, root, out):
    api = load(rise, RISE)
    source = load(order, api['ORDER'])
    donor, parent, data, variants, _, _ = source['prepare'](cue, motion, fit, root)
    groups = parent['groups'](data[1])
    print('Cases', {day: len(groups[day]) for day in api['DAYS']})
    out.mkdir(parents=True, exist_ok=True)
    offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        paths = [data[8], data[6], pred['authentic'], pred['near'], pred['far']]
        targets = [api['targets'](path) for path in paths]
        endpoint, _ = scores(api, groups, [net for up, net in targets])
        local, daily = scores(api, groups, [steps(up, path)
                                           for (up, _), path in zip(targets, paths)])
        ids = (n-1)*2000 + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        records = source['read'](rise.parent / 'results' / name)
        verify(records, ids, support, endpoint, local)
        if api['PRIMARY'] in ids:
            model = np.flatnonzero(ids == api['PRIMARY'])[0] // 5
            report(api['DAYS'], local[model], daily[:, model],
                   support.reshape(100, 5)[model], endpoint[model])
        rows = [dict(global_id=int(gid), **dict(zip(KEYS, row.tolist())), support=bool(ok))
                for gid, row, ok in zip(ids, local.reshape(500, 4), support)]
        donor['write'](out / name, rows)
    print('Verified four parent gains and support for 5000 IDs and 1000 first steps')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('rise', 'order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
