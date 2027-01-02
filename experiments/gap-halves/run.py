"""Separate within-pair order and half exchange on frozen net-rise forecasts."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.dont_write_bytecode = True
REV = '511860d9c900850880a555f32340e995489dd444de6448f7e621ecd4a37c2953'
EPS = 1e-10
PERMS = {'badc': [1, 0, 3, 2], 'cdab': [2, 3, 0, 1], 'dcba': [3, 2, 1, 0]}


def permute(current, indices, features):
    # Only log total depends on scale. Recompute even the variation terms.
    ratios = np.exp(np.cumsum(current[:, 1:4], axis=1))
    gaps = np.column_stack((np.ones(len(current)), ratios))
    gaps /= gaps.sum(axis=1, keepdims=True)
    result = np.array([features(row) for row in gaps[:, indices]])
    result[:, 0] = current[:, 0]
    return result


def check_permutations(features):
    for a, b, c, d in [(1, 2, 3, 5), (.12, .08, .31, .17), (2, 1, 1, 2)]:
        current = np.array([features((a, b, c, d))])
        for name, gaps in [('badc', (b, a, d, c)), ('cdab', (c, d, a, b)),
                           ('dcba', (d, c, b, a))]:
            np.testing.assert_allclose(permute(current, PERMS[name], features)[0],
                                       features(gaps), atol=EPS, rtol=0)


def add_variants(data, variants, features, rev):
    history = data[10] * np.array([.5**(float(b)/5) for b in data[16]])[:, None]
    for key in rev['CALLS']:
        current = data[9] if key == 'authentic' else variants[key] + history
        for name, indices in PERMS.items():
            transformed = permute(current, indices, features)
            if name == 'dcba':
                np.testing.assert_allclose(transformed, rev['reverse'](current),
                                           atol=EPS, rtol=0)
            variants[name + '_' + key] = transformed - history


def effects(abcd, badc, cdab, dcba):
    # Each path lists the order contribution first, regardless of traversal.
    first = (badc - abcd, dcba - badc)
    second = (dcba - cdab, cdab - abcd)
    average = tuple((x + y) / 2 for x, y in zip(first, second))
    return average, first, second


def verify(records, ids, support, order, pair):
    if len(records) != len(ids):
        raise ValueError('Unexpected reversal batch length')
    for row, gid, ok in zip(records, ids, support):
        if int(row['global_id']) != gid or row['support'] != str(ok):
            raise ValueError(f'Reversal ID or support mismatch at {gid}')
    for i, prefix in enumerate(('', 'omit_')):
        leads = [float(r[prefix+'actual']) - float(r[prefix+'borrowed']) for r in records]
        np.testing.assert_allclose((order[i]+pair[i]).ravel(), leads, atol=EPS,
                                   rtol=0, equal_nan=False, err_msg=prefix+'lead')


def report(row, paths, days, index):
    print(row, 'metres')
    for day, a, b in zip(days, paths[0][0][2], paths[0][1][2]):
        print(day, 'order', a.flat[index], 'pair', b.flat[index])
    ranks = []
    for label, (order, pair) in zip(('average', 'order first', 'pair first'), paths):
        drops = []
        for key, values in [('order', order), ('pair', pair)]:
            full, omit = (float(v.flat[index]) for v in values[:2])
            drops.append(full-omit)
            print(label, key, 'full', full, 'omitted', omit, 'drop', full-omit)
        diff = drops[1]-drops[0]
        ranks.append(int(diff > EPS) - int(diff < -EPS))
    print('passes', row['support'] and ranks[0] == 1, 'path dependent', ranks[1] != ranks[2])


def main(rev, rise, order, cue, motion, fit, root, out):
    if sha256(rev.read_bytes()).hexdigest() != REV:
        raise ValueError('Unexpected reversal script')
    api = runpy.run_path(str(rev))
    net = api['load'](rise, api['RISE'])
    source = api['load'](order, net['ORDER'])
    donor, parent, data, variants, _, _ = source['prepare'](cue, motion, fit, root)
    check_permutations(parent['features'])
    add_variants(data, variants, parent['features'], api)
    groups = parent['groups'](data[1])
    print('Cases', {d: len(g) for d, g in groups.items()})
    truth = net['targets'](data[8])[1]
    offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
    out.mkdir(parents=True, exist_ok=True)
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        losses = []
        for prefix in ('', 'badc_', 'cdab_', 'dcba_'):
            actual, near, far = [abs(net['targets'](pred[prefix+k])[1]-truth)
                                 for k in api['CALLS']]
            losses.append(actual - (near+far)/2)
        paths = [tuple(net['summarize'](v, groups) for v in path)
                 for path in effects(*losses)]
        a, b = paths[0]
        ids = 2000*(n-1) + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        verify(source['read'](rev.parent/'results'/name), ids, support, a, b)
        rows = []
        for i, gid in enumerate(ids):
            row = dict(global_id=int(gid), order=float(a[0].flat[i]), pair=float(b[0].flat[i]),
                       omit_order=float(a[1].flat[i]), omit_pair=float(b[1].flat[i]),
                       support=bool(support[i]))
            rows.append(row)
            if gid == net['PRIMARY']:
                report(row, paths, net['DAYS'], i)
        donor['write'](out/name, rows)
    print('Verified both reversal leads and support for 5000 components')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('rev', 'rise', 'order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
