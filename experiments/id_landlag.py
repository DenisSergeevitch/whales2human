"""Audit the next 30 seconds with the original 384 minus 705 delay."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import runpy
import sys
import numpy as np


def train(h, device, file, start, groups, k):
    times, unit = h['early'](device, file, start+30)
    axes = np.stack([g for g, _ in groups])
    d = np.linalg.norm(unit[:, None, :] - axes, axis=2)
    order = np.argsort(d, axis=1)
    keep = (order[:, 0] == k) & (d[:, k] <= 2*np.sin(np.deg2rad(1.5)))
    if len(axes) > 1:
        deg = np.degrees(2*np.arcsin(np.clip(np.sort(d)[:, :2]/2, 0, 1)))
        keep &= np.diff(deg, axis=1).ravel() > 1e-10
    q = times[keep]
    return q[np.r_[True, np.diff(q) > 120000]] if len(q) else q


def persists(x, y, lag):
    i = j = hits = 0
    while i < len(x) and j < len(y):
        residual = x[i] - y[j] - lag
        if abs(residual) <= 15000:
            hits += 1
            i += 1
            j += 1
        elif residual < 0:
            i += 1
        else:
            j += 1
    return hits >= 6


here = Path(__file__).parent
h = runpy.run_path(str(here / 'id_bandnull_approach.py'))
rows = json.loads((Path(sys.argv[1])/'roster.json').read_text())
windows = {(a,b,t): (x,y) for t,a,x,b,y in h['windows']()}
counts = defaultdict(Counter)
seen = set()
for row in sorted(rows, key=lambda r: (r['t'], r['i'])):
    a, b, i, j = (row[k] for k in ('a', 'b', 'i', 'j'))
    if len(row['ys']) < 2 or (a,b) in seen:
        continue
    seen.add((a,b))
    c = counts[row['day']]
    c['all'] += 1
    u, v = windows[a,b,row['t']]
    A, B = h['A'], h['B']
    left = h['groups'](*h['early'](A, a, u))
    right = h['groups'](*h['early'](B, b, v))
    _, lag = h['link'](left[i][1], right[j][1])
    x = train(h, A, a, u, left, i)
    y = train(h, B, b, v, right, j)
    if min(len(x), len(y)) < 6:
        continue
    c['supported'] += 1
    search = h['link'](x, y) is not None
    fixed = persists(x, y, lag)
    delta = x[:, None] - y
    assert fixed == (np.count_nonzero(np.abs(delta - lag) <= 15000) >= 6)
    c['new_search'] += int(search)
    c['both'] += int(fixed and search)
    if fixed and not search:
        # Distinct arrivals on each side are >120 ms apart, so counts
        # in a 30 ms bin are already one-to-one.
        d = np.sort(delta[np.abs(delta) < 2_000_000])
        if len(d):
            counts_at_lag = np.searchsorted(d, d+30000) - np.arange(len(d))
            best = d[np.argmax(counts_at_lag)]
            other = counts_at_lag[np.abs(d-best) > 100000].max(initial=0)
            c['fixed_only_ambiguous'] += int(6 <= counts_at_lag.max() < 2*other)
    for shift, label in [(0,'original'), (10,'plus10'), (-10,'minus10')]:
        z = np.sort((y + shift*1_000_000) % 30_000_000)
        c[label] += int(persists(x, z, lag))

with (here/'id-landlag.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    fields = 'all supported new_search original plus10 minus10 both fixed_only_ambiguous'.split()
    out.writerow(['day', *fields])
    for day, c in [*counts.items(), ('all', sum(counts.values(), Counter()))]:
        out.writerow([day, *(c[k] for k in fields)])
