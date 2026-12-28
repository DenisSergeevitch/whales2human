"""Frozen prefix-veto replay. Arguments: MOTION FIT INPUT OUTPUT."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np

PIN = '4c8f5f4cd627ff572aefdc978c6567bb0d24403637b1f4493e17d0033f5c4fb7'


def prefix(xs, ys, offset, limit, same, tick, report):
    """Adapt paired_quiet.links. Store each competing mark in its own clock."""
    if not all(any(m.role == 'A' for m in stream) for stream in (xs, ys)):
        return []
    blockers = defaultdict(list)
    candidates = []
    for x in xs:
        if len(x.gaps) != 4:
            continue
        for y in ys:
            if not same(x, y) or min(x.gaps + y.gaps) <= 0:
                continue
            close = max(abs(y.start-x.start-offset), abs(y.end-x.end-offset)) <= limit
            # Opposite wearers dispute credit even outside the clock gate.
            if x.role == y.role == 'A' or close:
                blockers[x].append(y)
                blockers[y].append(x)
            if close and {x.role, y.role} == {'A', 'B'}:
                candidates.append((x, y))

    accepted = []
    for x, y in candidates:
        issue = Decimal(tick(y if y.role == 'B' else x)) / 10
        first = issue-offset if y.role == 'B' else issue
        second = first+offset
        rivals = [(m, m.end-second) for m in blockers[x] if m != y]
        rivals += [(m, m.end-first) for m in blockers[y] if m != x]
        if any(lag <= 0 for _, lag in rivals):
            continue
        accepted.append((x, y))
        for mark, lag in rivals:
            report(x, y, mark, lag)
    return accepted


def panels(parent, root):
    ctx, q = parent['ctx'], parent['q']
    calls = ctx['markers'](root)
    depths = {tag: ctx['sensors'](root, tag) for tag in calls}
    diagnostics = []

    def links(xs, ys, offset, limit):
        def report(x, y, mark, lag):
            a, b = (x, y) if x.role == 'A' else (y, x)
            diagnostics.append(dict(caller_line=a.line, recipient_line=b.line,
                                    rival_line=mark.line, lag_s=lag))
        return prefix(xs, ys, offset, limit, ctx['same'], ctx['tick'], report)

    def recover(name):
        with redirect_stdout(StringIO()) as log:
            rows = parent['cohort'](calls, depths, name)
        refs = {r['key']: r['reference_key'] for r in map(json.loads, log.getvalue().splitlines())
                if r['kind'] == 'case'}
        if list(rows) != list(refs):
            raise ValueError('Inconsistent case log')
        return rows, refs

    old, refs = recover('original')
    with patch.dict(q, links=links):
        new, updated = recover('prefix')
    if len(old) != 68 or not refs.items() <= updated.items():
        raise ValueError('Missing original case or changed reference')
    indices = {key: i for i, key in enumerate(new)}
    print('Added', sorted(new.keys()-old.keys()), 'later rivals', diagnostics)
    return parent['inputs'](old), parent['inputs'](new), [indices[k] for k in old], diagnostics


def score(parent, motion, old, new, idx, n, table):
    def predict(data):
        forecasts, unsupported = motion['forecast'](parent, data, n, {})
        pred = forecasts['authentic']
        error = parent['mae']
        gain = np.tile(error(data[6], data[8]), (1, 100)) - error(pred, data[8])
        if not np.isfinite(gain).all():
            raise ValueError('Nonfinite errors')
        return pred, gain, ~unsupported

    before, gain, supported = predict(old)
    after, refit, support = predict(new)
    mean = parent['balanced']
    original = mean(gain, old[1])
    common = mean(refit[idx], old[1])
    expanded = mean(refit, new[1])
    shift = abs(after[idx]-before).max(axis=0)
    with table.open(newline='') as stream:
        records = list(csv.DictReader(stream))
    np.testing.assert_allclose(original, [float(r['authentic_gain']) for r in records],
                               atol=motion['EPS'], rtol=0, equal_nan=False)
    rows = []
    for i, record in enumerate(records):
        gid = (n-1)*2000+i+1
        if int(record['global_id']) != gid or record['support'] != str(supported[i]):
            raise ValueError(gid)
        rows.append(dict(global_id=gid, original=original[i], common=common[i],
                         expanded=expanded[i], max_shift=shift[i], support=bool(support[i])))
    if n == 2:
        print(rows[728])
        for data, values in ((old, gain), (old, refit[idx]), (new, refit)):
            print({day: float(values[ix, 728].mean())
                   for day, ix in parent['groups'](data[1]).items()})
    return rows


def main(code, fit, root, out):
    if sha256(code.read_bytes()).hexdigest() != PIN:
        raise ValueError('Unexpected motion version')
    motion = runpy.run_path(str(code))
    parent = motion['load'](fit)
    old, new, idx, diagnostics = panels(parent, root)
    print(Counter(old[1]), Counter(new[1]))
    out.mkdir(exist_ok=True)
    motion['write'](out/'lags.csv', diagnostics)
    for n in range(1, 11):
        table = code.parent/'results'/f'batch-{n:02d}.csv'
        rows = score(parent, motion, old, new, idx, n, table)
        motion['write'](out/table.name, rows)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
