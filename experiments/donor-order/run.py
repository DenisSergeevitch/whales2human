"""Compare three averaging orders with authentic history and fixed training."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import runpy

import numpy as np

SCRIPT = '84d535df171661d84b258c588b56c7a7eeb79229ff4aa76508b22aad5cb8aef5'
TABLES = '56472b92e61efcbe9a00b2811d0ae448830f20edaed70c834ce995d4555fd825'
EPS = 1e-10
DAYS = ('078', '090', '091')


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def rank(row):
    return float(row['near_distance_sq']), row['source_date']


def prepare(cue, motion, fit, root):
    if sha256(cue.read_bytes()).hexdigest() != SCRIPT:
        raise ValueError('Unexpected cue script')
    tables = [cue.parent/'results'/f'batch-{i:02}.csv' for i in range(1, 11)]
    omission = tables[0].with_name('omit-2729.csv')
    digest = sha256()
    for path in [*tables, omission]:
        digest.update(path.read_bytes())
    if digest.hexdigest() != TABLES:
        raise ValueError('Unexpected cue tables')
    donor, parent, data, masks, sources = runpy.run_path(str(cue))['prepare'](
        motion, fit, root)
    # Post-score diagnostic from @abarsegov's review of #3733.
    magnitude, signs = data[3], data[4]
    speeds = magnitude[:, [0, 3]] * signs[[1, 0]].T
    changes = magnitude[:, [2, 5]] * signs[[3, 2]].T
    motion = np.column_stack([speeds, speeds-changes])
    outside = 0
    for i, day in enumerate(data[1]):
        a, b = [motion[data[1] == d] for d in DAYS if d != day]
        lo = (a.min(0)+b.min(0))/2
        hi = (a.max(0)+b.max(0))/2
        outside += int(((motion[i] < lo-EPS) | (motion[i] > hi+EPS)).any())
    print('Outside paired speed ranges', outside)
    records = read(sources[0].with_name('donors.csv'))
    pairs = [sorted(records[i:i+2], key=rank) for i in range(0, 136, 2)]
    indices = np.array([[int(r['near_index']) for r in pair] for pair in pairs])
    history = data[10] * np.array([.5**(float(b)/5) for b in data[16]])[:, None]
    near, far = (data[9][idx] - history for idx in indices.T)
    np.testing.assert_allclose((near+far)/2, masks[6], atol=EPS, rtol=0)
    return donor, parent, data, dict(F=masks[6], near=near, far=far), tables, read(omission)


def contrasts(pred, loss):
    base = loss(pred['authentic'])
    near, far = pred['near'], pred['far']
    a, b = loss(near), loss(far)
    p, l = loss((near+far)/2), (a+b)/2
    if np.any(l < p-EPS):
        raise ValueError('Convexity violation')
    return dict(F=loss(pred['F'])-base, P=p-base, L=l-base, near=a-base, far=b-base)


def summarize(scores, groups):
    daily = {k: np.stack([v[groups[d]].mean(axis=0) for d in DAYS])
             for k, v in scores.items()}
    columns = {k: v.mean(axis=0) for k, v in daily.items()}
    columns.update(zip(('L_'+d for d in DAYS), daily['L']))
    columns['worst_two'] = np.sort(daily['L'], axis=0)[:2].mean(axis=0)
    keep = np.delete(groups['078'], 2)
    for k in ('L', 'F', 'P'):
        columns['omit_'+k] = (scores[k][keep].mean(axis=0)+daily[k][1:].sum(axis=0))/3
    if not np.isfinite(list(columns.values())).all():
        raise ValueError('Nonfinite score')
    return columns


def check_labels(donor, parent, data, variants, number, pred):
    for test in parent['groups'](data[1]).values():
        changed = list(data)
        changed[8] = data[8].copy()
        changed[8][test] += 100
        other, _ = donor['forecast'](parent, changed, number, variants)
        for key in pred:
            np.testing.assert_array_equal(pred[key][test], other[key][test])


def verify(values, rows):
    expected = [float(r['g7'])-float(r['g6']) for r in rows]
    np.testing.assert_allclose(values, expected, atol=EPS, rtol=0, equal_nan=False)


def main(cue, motion, fit, root, out):
    donor, parent, data, variants, tables, omission = prepare(cue, motion, fit, root)
    out.mkdir(parents=True, exist_ok=True)
    totals = {}
    for n, table in enumerate(tables, 1):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        check_labels(donor, parent, data, variants, n, pred)
        scores = contrasts(pred, lambda p: parent['mae'](p, data[8]))
        cols = summarize(scores, parent['groups'](data[1]))
        if n == 2:
            # Report the planned contrasts at case level for the focal forecast.
            groups = parent['groups'](data[1])
            for key, values in scores.items():
                daily = [values[groups[d], 728] for d in DAYS]
                omitted = np.mean([daily[0][:2].mean(), daily[1].mean(), daily[2].mean()])
                print(key, 'March 19', daily[0].tolist(), 'date means',
                      [float(t.mean()) for t in daily], 'after omission', omitted)
        records = read(table)
        if len(records) != 2000:
            raise ValueError(table.name)
        verify(cols['F'], records)
        omit_f, omit_p = cols.pop('omit_F'), cols.pop('omit_P')
        rows = []
        for i, record in enumerate(records):
            gid = (n-1)*2000+i+1
            if int(record['global_id']) != gid or record['support'] != str(not unsupported[i]):
                raise ValueError(gid)
            row = dict(global_id=gid, **{k: v[i] for k, v in cols.items()},
                       support=record['support'], parent_verdict=record['parent_verdict'])
            rows.append(row)
            if gid == 2729:
                verify([omit_f[i]], omission)
                endpoint = dict(row, omit_F=omit_f[i], omit_P=omit_p[i])
                donor['write'](out/'omit-2729.csv', [endpoint])
                print(endpoint)
        donor['write'](out/table.name, rows)
        for a, b in [('F', 'P'), ('P', 'L'), ('F', 'L'), ('L', 'omit_L')]:
            x, y = cols[a], cols[b]
            for label, mask in [('+-', (x > EPS) & (y < -EPS)),
                                ('-+', (x < -EPS) & (y > EPS)),
                                ('tie transition', (abs(x) <= EPS) != (abs(y) <= EPS))]:
                key = f'{a} to {b} {label}'
                totals[key] = totals.get(key, 0) + int(mask.sum())
        key = 'L greater than P'
        totals[key] = totals.get(key, 0) + int((cols['L']-cols['P'] > EPS).sum())
    print(totals)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(name, type=Path)
    main(**vars(parser.parse_args()))
