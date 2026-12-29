"""History transfer replay. COMMON VIEW PREFIX MOTION FIT PAIRS INPUT OUTPUT."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

COMMON = '8946c79092914e4d620727cc85bc7c484274743937948f8371aa7922c8030281'
DATES = ('078', '090', '091')
EPS = 1e-10


def predict(view, motion, parent, data, number, expected):
    b = data['B']
    forecasts = []
    support = np.ones(2000, dtype=bool)
    for name in view['VIEWS']:
        design = view['timing'](*(data[c] for c in name))
        fits, unsupported = motion['forecast'](
            parent, (*b[:2], design, *b[3:]), number, {})
        forecasts.append(fits['authentic'])
        support &= ~unsupported
    history = view['effects'](*forecasts)['history']
    np.testing.assert_allclose(parent['balanced'](history, b[1]), expected,
                               atol=EPS, rtol=0, equal_nan=False)
    return np.stack(forecasts), support


def contributions(dates, target, mae, common, restored):
    dates = np.asarray(dates)
    if set(dates) != set(DATES) or dates[1] != '078':
        raise ValueError('Unexpected recording dates')
    unchanged = dates == '078'
    unchanged[1] = False
    np.testing.assert_array_equal(common[:, unchanged], restored[:, unchanged])
    delta = np.stack([mae(r, target) - mae(c, target)
                      for c, r in zip(common, restored)])
    if not np.isfinite(delta).all():
        raise ValueError('Nonfinite error difference')
    return {label + day: values.mean(axis=0)[dates == day].mean(axis=0) / 3
            for label, values in [('abs', abs(delta)), ('signed', delta)]
            for day in DATES}


def held(row):
    return row['support'] and row['abs090'] + row['abs091'] - row['abs078'] > EPS


def main(script, view_path, prefix_path, code, fit, pairs, root, out):
    sys.dont_write_bytecode = True
    if sha256(script.read_bytes()).hexdigest() != COMMON:
        raise ValueError('Unexpected common-history version')
    common = runpy.run_path(str(script))
    if sha256(pairs.read_bytes()).hexdigest() != common['PAIRS']:
        raise ValueError('Unexpected pairs version')
    if sha256(view_path.read_bytes()).hexdigest() != common['VIEW']:
        raise ValueError('Unexpected view version')
    view = runpy.run_path(str(view_path))
    prefix = view['pinned'](prefix_path, view['PIN'])
    motion = view['pinned'](code, prefix['PIN'])
    parent = motion['load'](fit)
    with pairs.open(newline='') as stream:
        links = common['edges'](csv.DictReader(stream))
    panels = common['panels'](view, prefix, parent, root, links)
    b = panels['common']['B']
    out.mkdir(exist_ok=True)
    total = 0
    for n in range(1, 11):
        name = f'batch-{n:02d}.csv'
        with (script.parent / 'results' / name).open(newline='') as stream:
            records = list(csv.DictReader(stream))
        ids = range(2000*(n-1)+1, 2000*n+1)
        if [int(r['global_id']) for r in records] != list(ids):
            raise ValueError(name)
        forecasts = []
        joint = np.ones(2000, dtype=bool)
        for label in ('common', 'restore1'):
            expected = [float(r[label + '_history']) for r in records]
            values, support = predict(view, motion, parent, panels[label], n, expected)
            forecasts.append(values)
            joint &= support
        columns = contributions(b[1], b[8], parent['mae'], *forecasts)
        rows = []
        for i, gid in enumerate(ids):
            row = dict(global_id=gid, **{k: float(v[i]) for k, v in columns.items()},
                       support=bool(joint[i]))
            rows.append(row)
            if gid == 2729:
                print(row, 'Prediction held', held(row), flush=True)
        motion['write'](out / name, rows)
        total += int(joint.sum())
    print('Joint support', total, 'of 20000')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
