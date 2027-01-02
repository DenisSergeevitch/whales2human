"""Recompute time links with the original groups and disrupted clocks."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import csv
import runpy
import numpy as np


def train(y, mode):
    if mode == 'reversed':
        return 29_999_999 - y[::-1]
    return np.sort((y + mode * 1_000_000) % 30_000_000)


def supported(left, right, mode):
    edges = [(i, j) for j, (_, y) in enumerate(right)
             for z in [train(y, mode)] for i, (_, x) in enumerate(left)
             if m['link'](x, z) is not None]
    a = Counter(i for i, _ in edges)
    b = Counter(j for _, j in edges)
    return any(a[i] == b[j] == 1 for i, j in edges)


m = runpy.run_path(str(Path(__file__).with_name('id_bandnull_approach.py')))
counts = defaultdict(lambda: defaultdict(set))
modes = [0, 10, -10, 'reversed']
for t, a, ax, b, by in m['windows']():
    day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
    if day >= '2019-11-05':
        continue
    cell = counts[day]
    left = m['groups'](*m['early'](m['A'], a, ax))
    if not left:
        continue
    right = m['groups'](*m['early'](m['B'], b, by))
    if len(right) < 2:
        continue
    cell['eligible'].add((a, b))
    for mode in modes:
        if supported(left, right, mode):
            cell[mode].add((a, b))

with Path(__file__).with_name('id-landclock.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['day', 'eligible', 'original', 'plus10', 'minus10', 'reversed'])
    for d in sorted(counts):
        out.writerow([d, *(len(counts[d][k]) for k in ['eligible', *modes])])
    totals = [sum(len(cell[k]) for cell in counts.values()) for k in ['eligible', *modes]]
    out.writerow(['all', *totals])
