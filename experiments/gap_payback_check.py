"""Reconstruct intervals in 100 ns ticks and compare every primary and tight pair."""
import csv
import hashlib
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')


def ticks(value):
    t = Decimal(value) * 10**7
    assert t == int(t)
    return int(t)


# Rebuild foreign marks by scanning outwards from every sound into B windows.
views = defaultdict(list)
with source.open(newline='') as f:
    for i, row in enumerate(csv.reader(f), 1):
        if i > 1 and row[0][2:6] in {'061b','078a','085a','090a','106a','114b','119a'}:
            views[row[0]].append((i, row[-2], ticks(row[-1]),
                                  list(map(ticks, row[3:2+int(row[1])]))))


def errors(g):
    x, y, z = g[:3]
    end = x+y+z
    return abs(end-max(3*x, x+y)), abs(end-(2*x+y)), abs(end-(x+2*y))


expected = {}
for mode in ('main', 'tight', 'both'):
    by_day = defaultdict(list)
    delays = [[], []]
    for rec, rows in views.items():
        gaps = {i: g for i, _, _, g in rows}
        windows = [(i, w, t, t+g[0]) for i, w, t, g in rows if len(g) >= 3]
        hits = defaultdict(list)
        for _, speaker, t, g in rows:
            for j, step in enumerate([0]+g):
                t += step
                for i, w, left, right in windows:
                    if w != speaker and left < t < right:
                        hits[i].append((j, min(t-left, right-t)))
        edges = []
        for i, w, t, _ in windows:
            if len(hits[i]) != 1 or hits[i][0][0] != 0:
                continue
            x, y = gaps[i][:2]
            for k, role, u, _ in windows:
                a, b = gaps[k][:2]
                if role != w or hits[k] or not 9*x <= 10*a <= 11*x:
                    continue
                if mode != 'main' and (abs(y-b) > 100000 or hits[i][0][1] <= 50000):
                    continue
                if mode == 'both' and (y <= x or b <= a):
                    continue
                edges.append((abs(u-t), i, k))
        while edges:
            _, i, k = min(edges)
            edges = [e for e in edges if e[1] != i and e[2] != k]
            values = errors(gaps[i]) + errors(gaps[k])
            p, q, _, r, s, _ = values
            diff = q-p-s+r
            by_day[rec[2:6]].append(diff)
            if mode != 'both':
                expected[mode, rec[2:6], i, k] = values + (q-p, s-r, diff)
            for side, line in enumerate((i, k)):
                a, b, c = gaps[line][:3]
                if b > a:
                    delays[side].append((errors(gaps[line])[0] < abs(c-a), 3*a-2*b < c < a))
    print(mode, sum(map(len, by_day.values())), len(by_day),
          round(mean(mean(v) for v in by_day.values())/10000, 6))
    if mode == 'main':
        for side in delays:
            print('delayed, wins, closer', len(side), *map(sum, zip(*side)))

script = Path(__file__).with_name('gap_payback.py')
output = subprocess.check_output([sys.executable, '-I', str(script), str(source)], text=True)
for row in output.splitlines():
    if row.startswith('pair '):
        _, mode, day, i, k, *values = row.split()
        assert expected.pop((mode, day, int(i), int(k))) == tuple(
            Decimal(v)*10000 for v in values)
assert not expected
print('All primary and tight row pairs and errors agree')
