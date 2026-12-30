"""T-4666. Rebuild both T-3198 pace screens from the released click tables.
Run from the repository root. Inputs and the private cache stay outside it.
"""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
from pathlib import Path
import sys

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    'inputs.csv': '4734bbe58e9c49a4196a4fce2a91a63afe72a2c4c357770114ba7741fd8349dd',
    'rows.csv': '73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b',
    'scored/encounters.csv.gz': 'c27150c13db35ee8e17ea0756c1d3fc6e951b5781acfe2704a0e8caba6d2f863',
    'scored/score-listeners.csv': 'b890b90e45cf36e7bdf3ad743a3f09eba97e7eee18fea428c908198e4adcd54a',
}
HELD = '945ae98bf5473196c2e7701ad8860bdb595e0c23f73b66832f7a7c6133488c01'
INNER, OUTER = np.cos(np.deg2rad([3., 6.])) + 1e-9
SEPARATION = np.cos(np.deg2rad(15.)) + 1e-9
FIRST, MOVES = 20261226, 999


def verify(file, digest):
    with file.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError('Unexpected input ' + file.name)


def records(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def arrows(b, h):
    az, el = np.deg2rad(b), np.deg2rad(h)
    return np.stack([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)], axis=-1)


def read(tables, study):
    for file, digest in PINS.items():
        verify(study/file, digest)
    reserve = ROOT/'experiments/adeon-coupling-files.csv'
    verify(reserve, HELD)
    private = {Path(r['path']).name.split('.')[1] for r in records(reserve)
               if r['split'] == 'held' and r['site'] == 'BLE'}
    groups = defaultdict(list)
    for line, r in enumerate(records(study/'rows.csv'), 2):
        groups[r['recorder'], r['recording']].append((line, r))
    groups = {k: v for k, v in groups.items() if any(not r['out'] for _, r in v)}
    keys = sorted(groups, key=lambda k: k[1])
    if len(keys) != 129 or len({k[1] for k in keys}) != len(keys):
        raise ValueError('Check the recording list')
    # Preserve the ordering in the verified manifest. Read only T-3198 recordings.
    signals = {}
    with duckdb.connect(config={'threads': 1, 'memory_limit': '500MB'}) as db:
        for spec in records(study/'inputs.csv'):
            if not spec['file'].endswith('.parquet'):
                continue
            p = tables/spec['file']
            verify(p, spec['sha256'])
            extra = p.stem == 'blake-codas-clicks'
            for station in sorted({s for s, _ in keys}):
                want = [name for s, name in keys if s == station and (s, name) not in signals]
                if not want or not (extra or p.stem == station):
                    continue
                condition = 'recorder = ? and ' if extra else ''
                params = [str(p)] + ([station] if extra else []) + [want]
                data = db.execute('select recording, second::double, bearing::double, height::double '
                                  'from read_parquet(?) where ' + condition +
                                  'recording in (select unnest(?)) and not echo and khz < 4.6 '
                                  'order by recording, second', params).fetchall()
                streams = defaultdict(list)
                for rec, t, b, h in data:
                    streams[rec].append((t, b, h))
                for rec, stream in streams.items():
                    t, b, h = np.asarray(stream).T
                    if not np.isfinite([t, b, h]).all() or (np.diff(t) < 0).any():
                        raise ValueError((station, rec))
                    signals[station, rec] = (t.copy(), arrows(b, h))
    if set(signals) != set(keys):
        raise ValueError('Missing recordings')
    return groups, keys, signals, private


def pace(times):
    """Return the median regular gap. At most eleven gaps set each local scale."""
    x = np.diff(times)
    if len(x) < 8:
        return None
    # Sort the local windows, ignoring the padded high values in the rank.
    blocks = np.lib.stride_tricks.sliding_window_view(np.pad(x, 5, constant_values=np.inf), 11)
    i = np.arange(len(x))
    width = np.minimum(i + 6, len(x)) - np.maximum(i - 5, 0)
    ordered = np.sort(blocks, axis=1)
    m = (ordered[i, width//2] + ordered[i, (width-1)//2]) * .5
    keep = (m > .3) & (m < 2.) & (np.abs(x/m-1.) < .25)
    return np.median(x[keep]) if keep.sum() >= 8 else None


def in_cone(t, v, axis):
    selected = t[v @ axis > INNER]
    return selected[np.diff(selected, prepend=-10.) > .12]


def directions(t, v, a, b, h):
    """Only B determines the accepted directions, at both actual and moved times."""
    if len(t) < 9:
        return
    near = v @ v.T > INNER
    counts = near.sum(axis=1)
    bearing = [b]
    caller = arrows(b, h)
    while counts.max() >= 9:
        j = counts.argmax()
        g = np.median(v[near[j]], axis=0)
        g = g/np.linalg.norm(g)
        counts[v @ g > OUTER] = 0
        counts[j] = 0
        q = in_cone(t, v, g)
        m = pace(q)
        if m is None or a - q[-1] > 2*m:
            continue
        if max(q[0] - a + 15, np.diff(q).max()) >= max(4., 3*m):
            continue
        az = np.rad2deg(np.arctan2(g[1], g[0]))
        el = np.rad2deg(np.arcsin(g[2]))
        if (abs(el) >= 70 or g @ caller > SEPARATION
                or any(abs((az - other + 180) % 360 - 180) < 15 - 1e-6 for other in bearing)):
            continue
        bearing.append(az)
        yield g, m, az, el


def change(t, v, axis, start, middle, sign):
    if start < 0:
        return 'edge', None
    i, j = t.searchsorted([start, start + 15])
    m = pace(in_cone(t[i:j], v[i:j], axis))
    if m is None:
        return 'sparse', None
    x = sign * (np.log(middle) - np.log(m))
    return ('ok' if abs(x) <= .3 else 'jump'), x


def count(groups, keys, signals, held):
    """axes of cells: recording, placement, column, (sum, bouts)."""
    cells = np.zeros((len(keys), MOVES+1, 4, 2))
    meta, actual, starts_table = [], [], []
    rng = np.random.default_rng(FIRST)
    previous = None
    for index, (station, name) in enumerate(keys):
        date = datetime.strptime(name[:8], '%Y%m%d').toordinal()
        if previous is None or date - previous > 2:
            encounter = name[:8]
        previous = date
        meta.append([encounter, station, name, int(name in held)])
        rows = groups[station, name]
        length = float(rows[0][1]['seconds'])
        firsts = [float(r['first']) for _, r in rows]
        offsets = np.r_[0., rng.uniform(0, length, MOVES)]
        t, v = signals[station, name]
        for line, row in rows:
            if row['out'] or abs(float(row['height'])) >= 70:
                continue
            b, h = float(row['bearing']), float(row['height'])
            first = float(row['first'])
            duration = float(row['last']) - first
            bout = not any(first-30 <= other < first for other in firsts)
            starts = (first + offsets) % length
            by_start = np.zeros((2, 3))  # actual / moved, paired sums X, Y and count
            if not bout:
                starts = starts[:1]  # verify the full released coda listing only at time zero
            for k in np.flatnonzero((starts >= 15) & (starts + duration + 16 <= length)):
                a = starts[k]
                i, j = t.searchsorted([a-15, a])
                values = [[], [], [], []]  # earlier X, later Y, X paired, Y paired
                for slot, (axis, m, az, el) in enumerate(directions(t[i:j], v[i:j], a, b, h), 1):
                    old, x = change(t, v, axis, a-31, m, 1) if bout else ('inside', None)
                    new, y = change(t, v, axis, a+duration+1, m, -1) if bout else ('inside', None)
                    if k == 0:
                        actual.append((index, line, slot, old, new, x, y, row['first'], az, el, m))
                    if old == 'ok':
                        values[0].append(x)
                    if new == 'ok':
                        values[1].append(y)
                    if old == new == 'ok':
                        values[2].append(x)
                        values[3].append(y)
                for col, group in enumerate(values):
                    if group:
                        cells[index, k, col] += (sum(group)/len(group), 1)
                if values[2]:
                    by_start[int(k>0)] += (np.mean(values[2]), np.mean(values[3]), 1)
            if bout:
                starts_table.append((index, line, *by_start.ravel()))
        if (index+1) % 15 == 0:
            print(index+1, 'recordings processed', file=sys.stderr, flush=True)
    return cells, meta, actual, starts_table


def check(study, cells, meta, actual):
    """Fail on any disagreement before interpreting a paired score."""
    y = defaultdict(lambda: np.zeros((MOVES+1, 2)))
    for i, (label, *_) in enumerate(meta):
        y[label] += cells[i, :, 1]
    if len(y) != 27:
        raise ValueError('Check encounter split')
    seen = set()
    for row in records(study/'scored/encounters.csv.gz'):
        if row['outcome'] != 'pace':
            continue
        e, k = row['encounter'], int(row['shift'])
        if (e, k) in seen or e not in y or not 0 <= k <= MOVES:
            raise ValueError((e, k))
        seen.add((e, k))
        y[e][k] -= (float(row['sum']), int(row['cases']))
    worst = np.max(np.abs(list(y.values())), axis=(0, 1))
    if worst[0] > 1e-9 or worst[1] or not np.isfinite(worst).all():
        raise ValueError(('shift validation', worst))
    print('Post-call sums and counts match 27 x 1000 cells, max sum error < 1e-9')
    saved = [r for r in records(study/'scored/score-listeners.csv') if r['window'] == 'coda']
    fmt = lambda x: '' if x is None else f'{x:.4f}'
    for a, r in zip(actual, saved, strict=True):
        i, line, slot, _, _, x, z, first, az, el, m = a
        ours = [*meta[i][1:3], first, f'{az:.1f}', f'{el:.1f}', f'{m:.3f}', fmt(x), fmt(z)]
        cols = 'recorder recording first bearing height pace pace_change_before pace_change'.split()
        if ours != [r[col] for col in cols]:
            raise ValueError(('listener mismatch', line, slot, ours, [r[col] for col in cols]))
    print('Actual listener rows verified', len(saved))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tables', type=Path)
    p.add_argument('study', type=Path)
    p.add_argument('work', type=Path)
    a = p.parse_args()
    if a.work.resolve().is_relative_to(ROOT):
        p.error('Keep private intermediates outside the repository')
    cells, meta, actual, by_start = count(*read(a.tables, a.study))
    check(a.study, cells, meta, actual)
    a.work.mkdir(parents=True, exist_ok=True)
    np.save(a.work/'cells.npy', cells, allow_pickle=False)
    for name, rows in [('recordings', meta), ('listeners', [r[:7] for r in actual]),
                       ('starts', by_start)]:
        with (a.work/(name+'.csv')).open('w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    main()
