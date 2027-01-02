"""Frozen view-history replay. Arguments: PREFIX MOTION FIT INPUT OUTPUT."""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np

PIN = 'c5bcfaf19f61565d0631d828a32e3fcd2b8c5bc67432e82b9becc6e392116035'
VIEWS = ('BB', 'AB', 'BA', 'AA')


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected version of {path.name}')
    return runpy.run_path(str(path))


def panels(prefix, parent, root):
    # Adapt prefix-veto panels to recover both timing clocks.
    ctx = parent['ctx']
    calls = ctx['markers'](root)
    depths = {tag: ctx['sensors'](root, tag) for tag in calls}

    def links(xs, ys, offset, limit):
        return prefix['prefix'](xs, ys, offset, limit, ctx['same'], ctx['tick'],
                                lambda *args: None)

    def recover(clock):
        with patch.dict(parent['q'], links=links), redirect_stdout(StringIO()) as log:
            rows = parent['cohort'](calls, depths, 'prefix', clock=clock)
        cases = [r for r in map(json.loads, log.getvalue().splitlines()) if r['kind'] == 'case']
        if len(rows) != 70 or list(rows) != [r['key'] for r in cases]:
            raise ValueError('Unexpected prefix cases')
        return parent['inputs'](rows), [(r['key'], r['reference_key'], r['t'], r['s'],
                                         r['windows'], r['a_windows']) for r in cases]

    b, base = recover('B')
    a, other = recover('A')
    if base != other:
        raise ValueError('Case, reference or pressure window mismatch')
    return {'B': b, 'A': a}


def timing(x, y):
    current, previous = x[9:11]
    bc = y[16]
    return current - (0.5 ** (bc[:, None] / 5)) * previous


def effects(bb, ab, ba, aa):
    return dict(gaps=(abs(ab-bb) + abs(aa-ba))/2,
                history=(abs(ba-bb) + abs(aa-ab))/2,
                interaction=abs(aa-ab-ba+bb))


def batch(parent, motion, views, number, table):
    b = views['B']
    dates, target = b[1], b[8]
    baseline = np.tile(parent['mae'](b[6], target), (1, 100))
    predictions, metrics, supported = {}, {}, {}
    for name in VIEWS:
        x, y = (views[c] for c in name)
        design = timing(x, y)
        if x is y:
            np.testing.assert_allclose(design, x[2], atol=1e-14, rtol=0)
        data = (*b[:2], design, *b[3:])
        forecasts, unsupported = motion['forecast'](parent, data, number, {})
        predictions[name] = forecasts['authentic']
        supported[name] = ~unsupported
        metrics[name] = baseline - parent['mae'](predictions[name], target)
    metrics.update(effects(*(predictions[k] for k in VIEWS)))
    means = {k: parent['balanced'](v, dates) for k, v in metrics.items()}
    if not all(np.isfinite(v).all() for v in means.values()):
        raise ValueError('Nonfinite score')
    joint = np.logical_and.reduce(list(supported.values()))
    with table.open(newline='') as stream:
        records = list(csv.DictReader(stream))
    if len(records) != 2000:
        raise ValueError('Incomplete parent batch')
    np.testing.assert_allclose(means['BB'], [float(r['expanded']) for r in records],
                               atol=motion['EPS'], rtol=0, equal_nan=False)
    rows = []
    for i, record in enumerate(records):
        gid = (number-1)*2000+i+1
        if int(record['global_id']) != gid or record['support'] != str(supported['BB'][i]):
            raise ValueError(gid)
        rows.append(dict(global_id=gid, **{k: float(v[i]) for k, v in means.items()},
                         support=bool(joint[i])))
        if gid == 2729:
            print(rows[-1])
            # Post-score stress test. Keep all fits and omit one score at a time.
            reversals = []
            for drop in range(len(dates)):
                keep = np.arange(len(dates)) != drop
                g, h = (parent['balanced'](metrics[k][keep, i], dates[keep])
                        for k in ('gaps', 'history'))
                if h <= g + motion['EPS']:
                    reversals.append((drop, float(g), float(h)))
            print('Post hoc exceptions (zero-based case, gaps, history)', reversals)
            for day, ix in parent['groups'](dates).items():
                print(day, len(ix), {k: float(v[ix, i].mean()) for k, v in metrics.items()})
            print('Prediction held:', bool(joint[i] and means['history'][i] >
                                           means['gaps'][i] + motion['EPS']))
    return rows


def main(prefix_path, code, fit, root, out):
    prefix = pinned(prefix_path, PIN)
    motion = pinned(code, prefix['PIN'])
    parent = motion['load'](fit)
    views = panels(prefix, parent, root)
    out.mkdir(exist_ok=True)
    total = 0
    for n in range(1, 11):
        table = prefix_path.parent/'results'/f'batch-{n:02d}.csv'
        rows = batch(parent, motion, views, n, table)
        motion['write'](out/table.name, rows)
        total += sum(r['support'] for r in rows)
    print('Joint support', total, 'of 20000')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
