"""Frozen common-history audit. VIEW PREFIX MOTION FIT PAIRS INPUT OUTPUT."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np

VIEW = '4e892c2a16da27691d0a448dad04c666c1daff46f0ad142e729a4499c8e74bd2'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
METRICS = ('gaps', 'history', 'interaction')


def edges(records):
    # S19A line numbers are unique across tags (one table, header line 1).
    links = set()
    for r in records:
        if r['table'] == 'S19A':
            a, b = int(r['line']), int(r['other_line'])
            links.update(((a, b), (b, a)))
    return links


def match(pair, ref, streams, links):
    a, b = windows = [[m for m in stream if prior.end <= m.start < now.start]
                      for now, prior, stream in zip(pair, ref, streams)]
    pairs = [(x.line, y.line) for x in a for y in b if (x.line, y.line) in links]
    degree = Counter(i for edge in pairs for i in edge)
    keep = {i for x, y in pairs if degree[x] == degree[y] == 1 for i in (x, y)}
    return windows, [[m for m in side if m.line in keep] for side in windows]


def panels(view, prefix, parent, root, links):
    original = view['panels'](prefix, parent, root)
    timing = parent['timing']
    census = {'A': [], 'B': []}

    def filtered(pair, ref, streams, clock, retention):
        windows, kept = match(pair, ref, streams, links)
        census[clock].append((len(windows[0]), len(windows[1]), len(kept[0])))
        return timing(pair, ref, kept, clock, retention)

    with patch.dict(timing.__globals__, timing=filtered):
        common = view['panels'](prefix, parent, root)
    counts = census['A']
    missing = {i: row for i, row in enumerate(counts) if len(set(row)) > 1}
    if (counts != census['B'] or len(counts) != 70 or set(missing) != {0, 1}
            or missing[1] != (12, 1, 1) or list(original['B'][1][:2]) != ['078']*2):
        raise ValueError(missing)
    print('Incomplete cases (A, B, paired)', missing)
    result = dict(original=original, common=common, restore0={}, restore1={})
    for side, data in common.items():
        full = original[side]
        for k in (0, 1, *range(3, 12)):
            np.testing.assert_array_equal(data[k], full[k])
        np.testing.assert_array_equal(data[16][2:], full[16][2:])
        for i in missing:
            restored = list(data)
            # Only bc and its derived timing matrix enter the forecast from history.
            for k in (2, 16):
                restored[k] = data[k].copy()
                restored[k][i] = full[k][i]
            result[f'restore{i}'][side] = restored
    return result


def score(view, motion, parent, data, number):
    b = data['B']
    predictions = []
    support = np.ones(2000, dtype=bool)
    for name in view['VIEWS']:
        x, y = (data[c] for c in name)
        design = view['timing'](x, y)
        if x is y:
            np.testing.assert_allclose(design, x[2], atol=1e-14, rtol=0)
        forecasts, unsupported = motion['forecast'](
            parent, (*b[:2], design, *b[3:]), number, {})
        predictions.append(forecasts['authentic'])
        support &= ~unsupported
    effects = view['effects'](*predictions)
    means = {k: parent['balanced'](effects[k], b[1]) for k in METRICS}
    if not all(np.isfinite(v).all() for v in means.values()):
        raise ValueError('Nonfinite switch magnitude')
    return means, support


def main(script, prefix_path, code, fit, pairs, root, out):
    for path, digest in ((script, VIEW), (pairs, PAIRS)):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path.name)
    view = runpy.run_path(str(script))
    prefix = view['pinned'](prefix_path, view['PIN'])
    motion = view['pinned'](code, prefix['PIN'])
    parent = motion['load'](fit)
    with pairs.open(newline='') as stream:
        links = edges(csv.DictReader(stream))
    conditions = panels(view, prefix, parent, root, links)
    out.mkdir(exist_ok=True)
    total = 0
    for n in range(1, 11):
        name = f'batch-{n:02d}.csv'
        with (script.parent/'results'/name).open(newline='') as stream:
            records = list(csv.DictReader(stream))
        ids = range(2000*(n-1)+1, 2000*n+1)
        if [int(r['global_id']) for r in records] != list(ids):
            raise ValueError(name)
        rows = [dict(global_id=i) for i in ids]
        joint = np.ones(2000, dtype=bool)
        for label, data in conditions.items():
            means, support = score(view, motion, parent, data, n)
            if label == 'original':
                if [r['support'] for r in records] != list(map(str, support)):
                    raise ValueError('Parent support mismatch')
                for k in METRICS:
                    np.testing.assert_allclose(means[k], [float(r[k]) for r in records],
                                               atol=1e-10, rtol=0, equal_nan=False)
            joint &= support
            for i, row in enumerate(rows):
                row.update({f'{label}_{k}': float(means[k][i]) for k in METRICS})
        for row, ok in zip(rows, joint):
            row['support'] = bool(ok)
            if row['global_id'] == 2729:
                print(row)
                print('Prediction held', bool(ok and row['common_gaps'] -
                                              row['common_history'] > 1e-10))
        motion['write'](out/name, rows)
        total += int(joint.sum())
    print('Joint support', total, 'of 20000')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
