"""Attribute frozen net-rise errors to windows with and without other codas."""
import argparse
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

import numpy as np

RISE = 'd0192095aa293cad668ec92bfc789392ada8cf7c93c9498dc38e3b4c13f942db'
COLUMNS = ('clear_motion', 'clear_borrowed', 'marked_motion', 'marked_borrowed')


def marked(intervals, current, tick):
    t = Decimal(tick) / 10
    starts = [start for line, start, duration in intervals
              if line != current and start + duration > t]
    return [any(start < t + h for start in starts) for h in range(1, 6)]


def recover(parent, root, data):
    # Replay motion-donor's recover to keep the logged B row and origin.
    ctx = parent['ctx']
    calls = ctx['markers'](root)
    depths = {tag: ctx['sensors'](root, tag) for tag in calls}
    log = StringIO()
    with redirect_stdout(log):
        rows = parent['cohort'](calls, depths, 'main')
    cases = [r for r in map(json.loads, log.getvalue().splitlines()) if r['kind'] == 'case']
    if len(rows) != 68 or list(rows) != [r['key'] for r in cases]:
        raise ValueError('Unexpected case panel')
    for actual, expected in zip(parent['inputs'](rows), data):
        np.testing.assert_array_equal(actual, expected)

    swing = parent['q']['swing']
    table = swing['checked'](root, 'S14/' + swing['TABLE'])
    intervals = {tag: [] for tag in calls}
    with table.open(newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row['Tag'][2:]
            if tag in intervals:
                intervals[tag].append((line, Decimal(row['TsTo']), Decimal(row['Duration'])))
    masks = []
    for case, expected in zip(cases, data[0]):
        tag, line = case['key'].split('/')[1].split(':')
        if tag != expected or not any(m.line == int(line) and ctx['tick'](m) == case['t']
                                      for m in calls[tag]):
            raise ValueError(case['key'])
        masks.append(marked(intervals[tag], int(line), case['t']))
    return np.array(masks)


def summarize(scores, mask, groups):
    # scores: case, model, horizon, comparison. Split separately at each horizon.
    counts = []
    daily = []
    for idx in groups.values():
        membership = np.stack((~mask[idx], mask[idx]), axis=-1)
        count = membership.sum(axis=0)
        if (count == 0).any():
            raise ValueError('Missing date in subset')
        totals = np.einsum('imhc,ihs->mhsc', scores[idx], membership)
        counts.append(count)
        daily.append(totals / count[..., None])
    counts, daily = np.array(counts), np.array(daily)
    pooled = (daily * counts[:, None, :, :, None]).sum(axis=3)
    pooled /= counts.sum(axis=2)[:, None, :, None]
    return counts, daily, pooled.mean(axis=0)


def verify(records, ids, support, pooled, eps):
    if len(records) != len(ids):
        raise ValueError('Wrong parent batch size')
    for row, gid, ok in zip(records, ids, support):
        if int(row['global_id']) != gid or row['support'] != str(ok):
            raise ValueError(f'Parent ID or support mismatch at {gid}')
    expected = [[float(r[k]) for k in ('motion', 'borrowed')] for r in records]
    np.testing.assert_allclose(pooled.reshape(-1, 2), expected, atol=eps, rtol=0,
                               equal_nan=False)


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected script version for {path.parent.name}')
    return runpy.run_path(str(path))


def main(rise, order, cue, motion, fit, root, out):
    sys.dont_write_bytecode = True
    api = load(rise, RISE)
    order_api = load(order, api['ORDER'])
    donor, parent, data, variants, _, _ = order_api['prepare'](cue, motion, fit, root)
    groups = parent['groups'](data[1])
    mask = recover(parent, root, data)
    for day, idx in groups.items():
        print(day, 'clear h=1..5', (~mask[idx]).sum(0).tolist(), 'of', len(idx))
    np.testing.assert_array_equal([(~mask[i, 3]).sum() for i in groups.values()], [2, 8, 6])
    truth, persistence = (api['targets'](data[i])[1] for i in (8, 6))
    offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
    out.mkdir(parents=True, exist_ok=True)
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        paths = [api['targets'](pred[k])[1] for k in ('authentic', 'near', 'far')]
        scores = np.stack(api['contrasts'](truth, persistence, *paths), axis=-1)
        if not np.isfinite(scores).all():
            raise ValueError('Nonfinite contrast')
        counts, daily, pooled = summarize(scores, mask, groups)
        ids = 2000 * (n - 1) + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        verify(order_api['read'](rise.parent / 'results' / name), ids, support,
               pooled, api['EPS'])
        rows = []
        for i, values in enumerate(daily.mean(axis=0).reshape(-1, 4)):
            row = dict(global_id=int(ids[i]), **dict(zip(COLUMNS, values.tolist())),
                       support=bool(support[i]))
            rows.append(row)
            if ids[i] == api['PRIMARY']:
                model, h = divmod(i, 5)
                for j, day in enumerate(groups):
                    print(day, 'clear/marked', counts[j, h].tolist(),
                          dict(zip(COLUMNS, daily[j, model, h].ravel().tolist())))
                print(row, 'pooled motion/borrowed', pooled[model, h].tolist(),
                      'passes', row['support'] and bool((values[:2] > api['EPS']).all()))
        donor['write'](out / name, rows)
    print('Verified both pooled gains and support for all 5000 parent IDs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('rise', 'order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
