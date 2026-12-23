"""T-782 independent Mediterranean check, with no S02 input or external helpers."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import floor
from pathlib import Path
import sys

import numpy as np

SHA = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'


def registration(n, hits):
    """Sequential draws without replacement, keeping exact rationals."""
    miss = Fraction(1)
    for index in range(20):
        if index >= n-hits:
            return Fraction(1)
        miss *= Fraction(n-hits-index, n-index)
    return 1-miss


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Expected OSF hvj6k')
    rows = []
    rejected = Counter()
    seen = set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            record = tuple(r.values())
            if record in seen:
                rejected['exact repeat (retained)'] += 1
            seen.add(record)
            if r['dialectname'] not in ('slow', 'fast'):
                rejected['no dialect'] += 1
                continue
            if int(r['nclicks']) < 3 or min(float(r['ICI1']), float(r['ICI2'])) <= 0:
                rejected['clicks'] += 1
                continue
            try:
                day = date(*(int(r[s]) for s in ('year', 'month', 'day')))
                lat, lon = (Fraction(r[s]) for s in ('lat', 'long'))
                if abs(lat) > 90 or abs(lon) > 180:
                    raise ValueError
            except ValueError:
                rejected['date or position'] += 1
                continue
            rows.append((r['dialectname'], day, r['loc'], lat, lon,
                         r['codatype'], r['codacontam'] == 'clean'))
    print('retained', len(rows), 'audit', dict(rejected))
    return rows


def select(rows, scale, shifted=False, clean=False):
    obs = defaultdict(lambda: defaultdict(list))
    for dialect, day, region, y, x, kind, ok in rows:
        if clean and not ok:
            continue
        delta = Fraction(1, 2) if shifted else 0
        cell = (floor(scale*y+delta), floor(scale*x+delta)) if scale else region
        obs[dialect][day.year].append((day, cell, kind))
    pairs = []
    gates = Counter()
    for dialect, samples in sorted(obs.items()):
        years = sorted(samples)
        for start, nxt in zip(years, years[1:]):
            n = Counter()
            cells = defaultdict(set)
            days = defaultdict(set)
            for day, cell, kind in samples[start]:
                if kind not in ('', 'NA'):
                    n[kind] += 1
                    cells[kind].add(cell)
                    days[kind].add(day)
            for a, b in combinations(sorted(n), 2):
                if len(cells[a]) < len(cells[b]):
                    a, b = b, a
                if len(cells[a]) < 2 or len(cells[b]) != 1:
                    continue
                lo, hi = sorted([n[a], n[b]])
                if lo < 3 or any(lo < split <= hi for split in (6, 11, 21)):
                    continue
                gates['band'] += 1
                if 2*hi > 3*lo:
                    continue
                gates['frequency'] += 1
                if abs(len(days[a])-len(days[b])) > 1:
                    continue
                gates['dates'] += 1
                pool = [k for _, cell, k in samples[nxt]
                        if cell not in cells[a] and cell not in cells[b]]
                if len(pool) < 20:
                    continue
                gates['pool'] += 1
                diff = registration(len(pool), pool.count(a))-registration(len(pool), pool.count(b))
                pairs.append((dialect, start, nxt, a, b, n[a], n[b], len(days[a]),
                              len(days[b]), len(pool), pool.count(a), pool.count(b), diff))
    print('gates', dict(gates))
    return pairs


def mean(seq):
    return sum(seq, Fraction(0))/len(seq)


def summary(pairs, label, extra=False):
    by = defaultdict(list)
    for row in pairs:
        by[row[:2]].append(row[-1])
    agg = {k: mean(v) for k, v in by.items()}
    print(label, 'pairs, groups, difference', len(pairs), len(by),
          round(float(mean(list(agg.values()))), 9) if by else 'NA')
    if not extra or not by:
        return
    for key in sorted(by):
        print('group', *key, len(by[key]), round(float(agg[key]), 9))
    for axis in (0, 1):
        for value in sorted({k[axis] for k in agg}):
            others = [v for k, v in agg.items() if k[axis] != value]
            print('omit', value, round(float(mean(others)), 9) if others else 'NA')
    years = sorted({y for _, y in agg})
    sums, sizes = [], []
    for y in years:
        values = [float(v) for (_, yr), v in agg.items() if yr == y]
        sums.append(sum(values))
        sizes.append(len(values))
    indices = np.random.default_rng(78235).integers(len(years), size=(10000, len(years)))
    sim = np.take(sums, indices).sum(axis=1)/np.take(sizes, indices).sum(axis=1)
    print('starting-year draws', np.quantile(sim, [.025, .975]))


def main(path):
    rows = read(path)
    for name, scale, shift, clean in [('region', 0, False, False), ('primary', 4, False, False),
                                     ('shift', 4, True, False), ('0.5', 2, False, False),
                                     ('0.125', 8, False, False), ('clean', 4, False, True)]:
        pairs = select(rows, scale, shift, clean)
        summary(pairs, name, name == 'primary')
        if name == 'primary':
            summary([r for r in pairs if r[5] == r[6]], 'exact count')
            summary([r for r in pairs if r[7] == r[8]], 'exact date count')
            print('pair fields: dialect year next wide local counts dates pool hits difference')
            for row in sorted(pairs):
                print('pair', *row[:-1], round(float(row[-1]), 12))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
