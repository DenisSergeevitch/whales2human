"""Fixed-fit attribution audit of @loglapa's motion-donor #3733."""
import argparse
import csv
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import runpy

import numpy as np

SCRIPT = '4c8f5f4cd627ff572aefdc978c6567bb0d24403637b1f4493e17d0033f5c4fb7'
TABLES = '426b86e6394d522ebdaa032d7552ddbc85e34fc8905a6d573d0bf3ac50637fc2'
DAYS = ('078', '090', '091')
FACTORS = ('current', 'reference', 'weight')
EPS = 1e-10


def check(a, b):
    np.testing.assert_allclose(a, b, atol=EPS, rtol=0, equal_nan=False)


def hybrids(current, reference, weight, indices):
    def choose(values, authentic):
        return values[:, None, :] if authentic else values[indices]

    result = {}
    for mask in range(8):
        c = choose(current, mask & 1)
        r = choose(reference, mask & 2)
        w = choose(weight, mask & 4)
        result[mask] = (c - w*r).mean(axis=1)
    return result


def prepare(script, code, root):
    if sha256(script.read_bytes()).hexdigest() != SCRIPT:
        raise ValueError('Unexpected motion-donor script')
    donor = runpy.run_path(str(script))
    tables = [script.parent/'results'/f'batch-{n:02}.csv' for n in range(1, 11)]
    manifest = sha256()
    for path in [*tables, tables[0].with_name('donors.csv')]:
        manifest.update(path.read_bytes())
    if manifest.hexdigest() != TABLES:
        raise ValueError('Unexpected motion-donor tables')
    parent = donor['load'](code)
    motion, data = donor['recover'](parent, root)
    dates, x = data[1:3]
    if tuple(parent['groups'](dates)) != DAYS:
        raise ValueError('Unexpected dates')
    variants, records = donor['donors'](dates, motion, x)
    with tables[0].with_name('donors.csv').open() as stream:
        if list(csv.DictReader(stream)) != [
                {k: str(v) for k, v in row.items()} for row in records]:
            raise ValueError('Donor mismatch')
    indices = np.array([row['near_index'] for row in records]).reshape(68, 2)
    weight = np.array([.5**(float(bc)/5) for bc in data[16]])[:, None]
    masks = hybrids(data[9], data[10], weight, indices)
    check(masks[0], variants['near'])
    check(masks[7], x)
    return donor, parent, data, masks, tables


def shapley(gains):
    """Mask axis first, arbitrary trailing dimensions."""
    values = np.zeros((3, *gains.shape[1:]))
    for order in permutations(range(3)):
        mask = 0
        for factor in order:
            after = mask | (1 << factor)
            values[factor] += gains[after] - gains[mask]
            mask = after
    return values / 6


def summarize(scores, groups):
    # scores indexed by mask, case, component
    daily = np.stack([scores[:, groups[d]].mean(axis=1) for d in DAYS], axis=1)
    parts = shapley(daily)
    check(parts.sum(axis=0), daily[7]-daily[0])
    gains = daily.mean(axis=1)
    columns = dict(zip((f'g{i}' for i in range(8)), gains))
    columns.update(zip(FACTORS, parts.mean(axis=1)))
    for name, values in zip(FACTORS, parts):
        columns.update(zip((f'{name}_{day}' for day in DAYS), values))
    for i in range(0, 8, 2):
        columns[f'c_{i}_{i+1}'] = gains[i+1]-gains[i]
    columns['worst_two'] = np.sort(parts[0], axis=0)[:2].mean(axis=0)
    def dominates(c, r, w):
        return (c > EPS) & (c-r-w > EPS)

    columns['dominates'] = dominates(*parts.mean(axis=1))
    columns['dominates_without_078'] = dominates(*parts[:, 1:].mean(axis=1))
    columns['all_c_positive'] = ((gains[1::2]-gains[::2]) > EPS).all(axis=0)
    return columns


def batch(donor, parent, data, masks, table, number, out):
    groups = parent['groups'](data[1])
    pred, unsupported = donor['forecast'](parent, data, number, masks)
    check(pred[7], pred['authentic'])
    mae = parent['mae']
    base = np.tile(mae(data[6], data[8]), (1, 100))
    scores = np.stack([base-mae(pred[i], data[8]) for i in range(8)])
    if not np.isfinite(scores).all():
        raise ValueError('Nonfinite score')
    columns = summarize(scores, groups)
    with table.open() as stream:
        records = list(csv.DictReader(stream))
    expected = dict(authentic_gain=columns['g7'], near_gain=columns['g0'],
                    advantage=sum(columns[k] for k in FACTORS))
    for day in DAYS:
        expected['advantage_'+day] = sum(columns[k+'_'+day] for k in FACTORS)
    for key, values in expected.items():
        check(values, [float(r[key]) for r in records])
    rows = []
    for i, record in enumerate(records):
        gid = (number-1)*2000+i+1
        if int(record['global_id']) != gid or record['support'] != str(not unsupported[i]):
            raise ValueError(gid)
        rows.append(dict(global_id=gid, **{k: v[i] for k, v in columns.items()},
                         support=record['support'], parent_verdict=record['parent_verdict']))
    donor['write'](out/table.name, rows)
    if number == 2:
        reduced = {**groups, '078': np.delete(groups['078'], 2)}
        omitted = summarize(scores[:, :, 728:729], reduced)
        row = dict(rows[728], **{k: v[0] for k, v in omitted.items()})
        donor['write'](out/'omit-2729.csv', [row])
        print('Full', rows[728], 'Omitting third March 19 case', row)
    print(table.name, len(rows), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('script', 'code', 'root', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    donor, parent, data, masks, tables = prepare(args.script, args.code, args.root)
    args.out.mkdir(exist_ok=True)
    for number, table in enumerate(tables, 1):
        batch(donor, parent, data, masks, table, number, args.out)
