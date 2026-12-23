"""Click-four forecast in the S01 development views. Times in ms."""
from __future__ import annotations
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from statistics import mean
from typing import NamedTuple

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'):
    raise ValueError('Expected pinned S01 dialogue CSV')
days = '106a 114b 119a 061b 078a 085a 090a'.split()
views = defaultdict(list)
with source.open(newline='') as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if row['REC'][2:6] in days:
            gaps = [D(row[f'ICI{i}'])*1000 for i in range(1, int(row['nClicks']))]
            role = int(row['Whale'])
            assert role > 0 and all(t > 0 for t in gaps)
            marks = list(accumulate(gaps, initial=D(row['TsTo'])*1000))
            views[row['REC']].append((line, role, marks))


class Call(NamedTuple):
    line: int
    role: int
    start: D
    margin: D | None
    x: D
    y: D
    z: D

    def errors(self):
        return tuple(abs(self.z - p) for p in forecasts(self.x, self.y))


def forecasts(x, y):
    return max(D(0), 2*x-y), x, y


def classify(role, start, second, stream):
    inside = [(t, i) for t, w, i in stream if w != role and start < t < second]
    if not inside:
        return 'control', None
    if len(inside) > 1:
        return 'multiple', None
    (t, i), = inside
    if i:
        return 'ongoing', None
    return 'entry', min(t-start, second-t)


def eligible(rows):
    stream = [(t, w, i) for _, w, ts in rows for i, t in enumerate(ts)]
    counts = Counter()
    pools = defaultdict(list)
    for line, role, ts in rows:
        if len(ts) < 2:
            counts['no second'] += 1
            continue
        kind, margin = classify(role, *ts[:2], stream)
        if len(ts) >= 3:
            prefix = [mark for mark in stream if mark[0] <= ts[2]]
            assert classify(role, *ts[:2], prefix) == (kind, margin)
        counts[kind] += 1
        if len(ts) < 4:
            counts[kind + (' no third' if len(ts) == 2 else ' no fourth')] += 1
        elif kind in ('entry', 'control'):
            gaps = [b-a for a, b in zip(ts, ts[1:4])]
            pools[kind].append(Call(line, role, ts[0], margin, *gaps))
    print('screen', dict(counts))
    return pools['entry'], pools['control']


def match(entries, controls, strict):
    edges = []
    for a in entries:
        for b in controls:
            if a.role != b.role or 10*abs(b.x-a.x) > a.x:
                continue
            if strict and (a.margin <= 5 or abs(a.y-b.y) > 10):
                continue
            edges.append((abs(a.start-b.start), a, b))
    used = set()
    for _, a, b in sorted(edges):  # line is first in each tuple
        if a.line not in used and b.line not in used:
            used.update((a.line, b.line))
            yield a, b


def scores(pair):
    p, x, y = pair[0].errors()
    q, u, v = pair[1].errors()
    return p, x, y, q, u, v, x-p, u-q, (x-p)-(u-q)


def report(label, groups):
    print(label, 'n wins(entry/control/contrast) late infeasible(entry/control)',
          'MAE(entry return/resume/continue, control same) gains(entry/control/difference)')
    results = {}
    for day in days:
        pairs = groups[day]
        if not pairs:
            print(day, 0)
            continue
        cols = list(zip(*(scores(pair) for pair in pairs)))
        results[day] = list(map(mean, cols))
        print(day, len(pairs), *(sum(v > 0 for v in col) for col in cols[-3:]),
              sum(a.y > a.x for a, b in pairs),
              *(sum(r.y >= 2*r.x for r in side) for side in zip(*pairs)),
              *(f'{v:.4f}' for v in results[day]))
    print('equal dates', *(f'{mean(col):.6f}' for col in zip(*results.values())))
    for omit in [[d] for d in results] + [['078a', '085a']]:
        kept = [v[-1] for d, v in results.items() if d not in omit]
        if kept:
            print('omit', *omit, f'{mean(kept):.6f}')


main, tight, late, both = (defaultdict(list) for _ in range(4))
for rec, rows in sorted(views.items()):
    day = rec[2:6]
    starts = [ts[0] for _, _, ts in rows]
    print('view', rec, len(rows), min(starts), max(starts), sum(len(r[2]) for r in rows))
    entries, controls = eligible(rows)
    print('available', len(entries), len(controls))
    delayed = [[r for r in pool if r.y > r.x] for pool in (entries, controls)]
    both[day].extend(match(*delayed, strict=True))
    for label, groups in [('main', main), ('tight', tight)]:
        for a, b in match(entries, controls, label == 'tight'):
            groups[day].append((a, b))
            if label == 'main' and a.y > a.x:
                late[day].append((a, b))
            print('pair', label, day, a.line, b.line, *scores((a, b)))
for label, groups in [('main', main), ('tight', tight), ('late entry-series y', late)]:
    report(label, groups)

report('post hoc both late and tight', both)
for label, side in zip(('entry', 'control'), zip(*(pair for d in days for pair in main[d]))):
    delayed = [r for r in side if r.y > r.x]
    print(label, 'delayed, wins, closer to grid', len(delayed),
          sum(r.errors()[0] < r.errors()[1] for r in delayed),
          sum(abs(r.y+r.z-2*r.x) < r.y-r.x for r in delayed))
