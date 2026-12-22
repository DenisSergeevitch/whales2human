"""Independent event joins on integer ticks and direct QR fits for #1327."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from math import log, nan
from pathlib import Path
from statistics import median

import numpy as np

SECOND = 10**9
PRIMARY = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a'.split()


def ticks(text):
    value = Fraction(text) * SECOND
    if value.denominator != 1:
        raise ValueError('sub-nanosecond precision')
    return int(value)


def csv_rows(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('unexpected source version')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


MODES = ('clean', 'fixed', 'lock', 'screen', 'screen_lock')


def cross_credits(data, date):
    # Compare raw gap columns directly, not the reconstructed click times.
    candidates = defaultdict(list)
    for i, row in enumerate(data, 2):
        n, tag = int(row['nClicks']), row['REC'][:6]
        if int(row['Whale']) == 1 and n >= 3:
            gaps = [ticks(row[f'ICI{k}']) for k in range(1, n)]
            candidates[date[tag], n].append((i, tag, gaps))
    rejected = set()
    for rows in candidates.values():
        ids, tags, gaps = map(np.asarray, zip(*rows))
        for i, tag, x in rows:
            if np.any((tags != tag) & (np.abs(gaps-x).max(axis=1) <= 2_000_000)):
                rejected.add(i)
    return rejected


def rebuild(s01, s19):
    date = {}
    for r in csv_rows(s19, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        d, m, y = r['Date'].split('-')
        m = {'מרץ': '03', 'מאי': '05'}.get(m, m)
        day = '-'.join([y, m, d])
        if date.setdefault(r['Tag'], day) != day:
            raise ValueError('ambiguous date')
    sections, role, marks = defaultdict(list), {}, {}
    data = csv_rows(s01, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    for i, r in enumerate(data, 2):
        sections[r['REC']].append(i)
        role[i] = int(r['Whale'])
        marks[i] = [ticks(r['TsTo'])]
        for k in range(1, int(r['nClicks'])):
            gap = ticks(r[f'ICI{k}'])
            if gap <= 0:
                raise ValueError('bad interval')
            marks[i].append(marks[i][-1] + gap)
    rejected = cross_credits(data, date)
    issued = defaultdict(int)
    print('independent disputed lines', len(rejected))
    t = {i: p[0] for i, p in marks.items()}
    for rec, ids in sections.items():
        day = date[rec[:6]]
        ordered = sorted(ids, key=lambda i: (t[i], i))
        times = [t[i] for i in ordered]
        # Clean starts: the next strictly later onset must already be past A's end.
        turns = []
        for i in ordered:
            k = bisect_right(times, t[i])
            if len(marks[i]) >= 3 and k < len(times):
                j = ordered[k]
                w = t[j] - marks[i][-1]
                if role[i] != role[j] and SECOND // 20 <= w <= 10 * SECOND:
                    turns.append((i, j, w / SECOND))
        for i, j, wait in turns:
            h = sorted((t[b], a, w) for a, b, w in turns if role[b] == role[j] and t[b] < t[i])
            v = [w for _, _, w in h[-3:]]
            prev = [k for k in ordered if role[k] == role[j] and marks[k][-1] < t[i]]
            x = [log((marks[i][-1]-t[i])/SECOND), log(v[-1]) if v else nan,
                 log(sum(v)/len(v)) if v else nan, log(len(marks[prev[-1]])) if prev else nan]
            yield 'clean', day, i, j, len(marks[i]), log(wait), x
        if rec[2:6] not in PRIMARY:
            continue
        for mode, locked, skip in [('fixed', 'lock', set()), ('screen', 'screen_lock', rejected)]:
            use = [i for i in ordered if i not in skip]
            times = [t[i] for i in use]
            bs = [i for i in use if role[i] == 1]
            bt = [t[i] for i in bs]
            bc = sorted(p for i in bs for p in marks[i])
            next_free = None
            for i in use:
                now = t[i] + 600_000_000
                n = bisect_right(marks[i], now)
                if role[i] == 1 or n < 3 or sum(t[i] <= s <= now for s in times) != 1:
                    continue
                k = bisect_right(bt, now)
                if not k or not 1_500_000_000 <= t[i] - bt[k-1] <= 10 * SECOND:
                    continue
                if any(t[i] - 500_000_000 <= s <= now for s in bc):
                    continue
                issued[mode] += 1
                keep = next_free is None or t[i] >= next_free
                if keep:
                    issued[locked] += 1
                    next_free = t[i] + 10 * SECOND
                if k == len(bs) or bt[k] - now > 10 * SECOND:
                    continue
                dt = bt[k-1] - bt[k-2] if k >= 2 else 0
                x = [log((marks[i][n-1]-t[i])/SECOND), log((now-bt[k-1])/SECOND),
                     log(dt/SECOND) if dt else nan, log(bisect_right(marks[bs[k-1]], now)),
                     sum(t[i]-10*SECOND <= s < t[i] for s in times)]
                values = day, i, bs[k], n, log((bt[k]-now)/SECOND), x
                yield (mode, *values)
                if keep:
                    yield (locked, *values)
    print('independent issues', dict(issued))


def verify(source, path):
    expected = {}
    with path.open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if row['mode'] not in MODES:
                continue
            key = row['mode'], row['date'], int(row['a']), int(row['b'])
            if key in expected:
                raise ValueError(f'duplicate: {key}')
            expected[key] = [float(row[k]) for k in ('count', 'y', 'm0', 'm1')]
    for mode in MODES:
        rows = [r for r in source if r[0] == mode]
        days = np.array([r[1] for r in rows])
        X = np.array([[1., *r[-1], r[4]] for r in rows])
        y = np.array([r[5] for r in rows])
        errors, misses, maxdiff = [], 0, 0.
        for day in sorted(set(days)):
            test = days == day
            M = X.copy()
            for col in M.T:
                if np.isnan(col).any():
                    col[np.isnan(col)] = median(col[~test & np.isfinite(col)])
            predictions = []
            for matrix in (M[:, :-1], M):
                q, r = np.linalg.qr(matrix[~test], mode='reduced')
                predictions.append(matrix[test] @ np.linalg.solve(r, q.T @ y[~test]))
            err = (predictions - y[test][None, :]) ** 2
            errors.append(err.mean(axis=1))
            misses += int(np.sum(err[1] > err[0]))
            for i, b, c in zip(np.flatnonzero(test), *predictions, strict=True):
                key = rows[i][:4]
                values = np.array([rows[i][4], y[i], b, c])
                other = expected.pop(key)
                if not np.allclose(values, other, atol=1e-8, rtol=0):
                    raise ValueError(f'mismatch: {key}')
                maxdiff = max(maxdiff, max(abs(values - other)))
        print(mode, len(rows), 'rows;', len(errors), 'dates;', misses, 'misses; MSE',
              *(f'{x:.9f}' for x in np.mean(errors, axis=0)), 'max difference', maxdiff)
    if expected:
        raise ValueError(f'unmatched output: {len(expected)}')


if __name__ == '__main__':
    s01, s19, output = map(Path, sys.argv[1:])
    verify(list(rebuild(s01, s19)), output)
