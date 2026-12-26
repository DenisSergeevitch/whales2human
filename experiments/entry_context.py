"""Compare first and continuing marks in S01. Times in milliseconds."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
from statistics import mean
from typing import NamedTuple


class Case(NamedTuple):
    line: int
    start: F
    role: int
    other: int
    gap: F
    offset: F
    change: F

    def interior(self):
        return 5 < self.offset < self.gap - 5


def screen(rows):
    stream = sorted((t, role, index) for _, role, times in rows
                    for index, t in enumerate(times))
    counts = Counter()
    pools = defaultdict(list)
    for line, role, times in rows:
        if len(times) < 2:
            counts['short'] += 1
            continue
        start, end = times[:2]
        inside = [(t, w, i) for t, w, i in stream
                  if w != role and start < t < end]
        kind = ('empty' if not inside else 'multiple' if len(inside) > 1
                else 'ongoing' if inside[0][2] else 'entry')
        counts[kind] += 1
        if len(times) < 3:
            counts[kind + '_missing'] += 1
        elif len(inside) == 1:
            t, w, _ = inside[0]
            gap = end - start
            pools[kind].append(Case(line, start, role, w, gap, t-start,
                                    times[2] - end - gap))
    print(len(rows), len(stream), dict(counts))
    return pools['entry'], pools['ongoing']


def match(entries, controls, mode):
    edges = []
    for a in entries:
        for b in controls:
            if a.role != b.role or 10*abs(a.gap-b.gap) > a.gap:
                continue
            if mode != 'broad' and abs(a.offset/a.gap - b.offset/b.gap) > F(1, 5):
                continue
            if mode == 'strict' and not (
                    a.other == b.other and a.interior() and b.interior()):
                continue
            edges.append((abs(a.start-b.start), a, b))
    used = set()
    for distance, a, b in sorted(edges):  # unique line numbers break ties
        if used.isdisjoint((a.line, b.line)):
            used.update((a.line, b.line))
            yield a, b


def fmt(x):
    return f'{float(x):.6f}'


def report(groups):
    dates = {}
    pooled = []
    print('date n wins ties absolute(entry ongoing difference) signed(entry ongoing)')
    for rec, pairs in groups.items():
        if not pairs:
            print(rec, 0)
            continue
        x, y = zip(*((a.change, b.change) for a, b in pairs))
        diffs = [abs(i)-abs(j) for i, j in zip(x, y)]
        pooled.extend(diffs)
        dates[rec] = mean(diffs)
        print(rec, len(pairs), sum(d > 0 for d in diffs), diffs.count(0),
              *map(fmt, (mean(map(abs, x)), mean(map(abs, y)),
                         dates[rec], mean(x), mean(y))))
    if pooled:
        print('total', len(pooled), 'equal', fmt(mean(dates.values())),
              'pooled', fmt(mean(pooled)))
    if len(dates) > 1:
        for omit in dates:
            print('omit', omit, fmt(mean(v for k, v in dates.items() if k != omit)))


source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'):
    raise ValueError('Expected S01 dialogue CSV at 7228c8e')
days = '106a 114b 119a 061b 078a 085a 090a'.split()
views = defaultdict(list)
with source.open(newline='') as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if row['REC'][2:6] in days:
            keys = ['TsTo'] + [f'ICI{i}' for i in range(1, int(row['nClicks']))]
            values = [F(Decimal(row[k]))*1000 for k in keys]
            role = int(row['Whale'])
            assert role > 0 and all(v > 0 for v in values[1:])
            views[row['REC']].append((line, role, list(accumulate(values))))
assert sorted({r[2:6] for r in views}) == sorted(days)
pools = {}
for rec, rows in sorted(views.items()):
    print('screen', rec, end=' ')
    pools[rec] = screen(rows)
for mode in ('phase', 'broad', 'strict'):
    groups = defaultdict(list)
    for rec, cases in pools.items():
        pairs = list(match(*cases, mode))
        groups[rec[2:6]].extend(pairs)
        for a, b in pairs:
            print('pair', mode, rec, a.line, b.line, fmt(a.change), fmt(b.change),
                  fmt(abs(a.change)-abs(b.change)), fmt(abs(a.start-b.start)))
    print(mode)
    report(groups)
