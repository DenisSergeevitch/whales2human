"""Score current-gap reversal on frozen net-rise forecasts."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.dont_write_bytecode = True
RISE = 'd0192095aa293cad668ec92bfc789392ada8cf7c93c9498dc38e3b4c13f942db'
EPS = 1e-10
CALLS = ('authentic', 'near', 'far')


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected script in {path.parent.name}')
    return runpy.run_path(str(path))


def reverse(current):
    # Adjacent ratios reverse and invert. Half and parity ratios invert.
    result = current.copy()
    result[..., 1:4] = -current[..., 3:0:-1]
    result[..., 5:7] *= -1
    return result


def check_reversal(features):
    for gaps in [(1, 2, 3, 5), (.12, .08, .31, .17), (2, 1, 1, 2)]:
        np.testing.assert_allclose(reverse(np.asarray(features(gaps))),
                                   features(gaps[::-1]), atol=EPS, rtol=0)


def add_reversals(data, variants):
    history = data[10] * np.array([.5**(float(b)/5) for b in data[16]])[:, None]
    for key in CALLS:
        current = data[9] if key == 'authentic' else variants[key] + history
        variants['rev_' + key] = reverse(current) - history


def gains(paths, truth):
    def gain(key):
        return abs(paths['rev_' + key] - truth) - abs(paths[key] - truth)
    return gain('authentic'), (gain('near') + gain('far')) / 2


def verify(records, ids, support, motion, borrowed):
    if len(records) != 500:
        raise ValueError('Unexpected net-rise batch size')
    for row, gid, ok in zip(records, ids, support):
        if int(row['global_id']) != gid or row['support'] != str(ok):
            raise ValueError(f'Parent ID or support mismatch at {gid}')
    for label, scores in [('motion', motion), ('borrowed', borrowed)]:
        for prefix, values in zip(('', 'omit_'), scores):
            key = prefix + label
            np.testing.assert_allclose(values.ravel(), [float(r[key]) for r in records],
                                       atol=EPS, rtol=0, equal_nan=False, err_msg=key)


def passes(row):
    return row['support'] and all(
        row[p+'actual'] > EPS and row[p+'actual'] - row[p+'borrowed'] > EPS
        for p in ('', 'omit_'))


def main(rise, order, cue, motion, fit, root, out):
    api = load(rise, RISE)
    order_api = load(order, api['ORDER'])
    donor, parent, data, variants, _, _ = order_api['prepare'](cue, motion, fit, root)
    check_reversal(parent['features'])
    add_reversals(data, variants)
    groups = parent['groups'](data[1])
    print('Cases', {d: len(g) for d, g in groups.items()})
    truth = api['targets'](data[8])[1]
    persistence = api['targets'](data[6])[1]
    offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
    out.mkdir(parents=True, exist_ok=True)
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        paths = {k: api['targets'](v)[1] for k, v in pred.items()}
        original = api['contrasts'](truth, persistence, *(paths[k] for k in CALLS))
        ids = 2000*(n-1) + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        records = order_api['read'](rise.parent / 'results' / name)
        verify(records, ids, support, *(api['summarize'](v, groups) for v in original))
        actual, borrowed = [api['summarize'](v, groups) for v in gains(paths, truth)]
        rows = []
        for i, gid in enumerate(ids):
            row = dict(global_id=int(gid), actual=float(actual[0].flat[i]),
                       borrowed=float(borrowed[0].flat[i]), omit_actual=float(actual[1].flat[i]),
                       omit_borrowed=float(borrowed[1].flat[i]), support=bool(support[i]))
            rows.append(row)
            if gid == api['PRIMARY']:
                print(row, 'passes', passes(row))
                print('actual minus borrowed', row['actual']-row['borrowed'],
                      'omitted', row['omit_actual']-row['omit_borrowed'])
                for j, day in enumerate(api['DAYS']):
                    a, b = actual[2][j].flat[i], borrowed[2][j].flat[i]
                    print(day, 'actual', a, 'borrowed', b, 'difference', a-b)
        donor['write'](out / name, rows)
    print('Verified full and omitted motion and borrowed gains and support for 5000 components')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('rise', 'order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
