"""Post-review denominators, including intersections on the fitted 248 clock."""
import csv
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

folder = Path(__file__).parent
coverage = runpy.run_path(str(folder / "coverage.py"))
with (folder / "pairs.csv").open() as f:
    rows = list(csv.DictReader(f))

for a, b in [('248a', '248b'), ('241a', '243a'), ('241a', '241b')]:
    for q, t in [(a, b), (b, a)]:
        pair = sorted((r for r in rows if r['query'] == q and r['target'] == t),
                      key=lambda r: int(r['half']))
        assert len(pair) == 2
        print(q, t, *(f"{100*int(r['hits'])/int(r['eligible']):.2f}%" for r in pair))

# Apply a floor only to the original winners. Never promote a runner-up.
for omit in ('', '243a'):
    winners = []
    for r in rows:
        a, b, half = r['query'], r['target'], r['half']
        if omit in (a, b):
            continue
        others = [int(s['hits']) for s in rows if s['query'] == a and
                  s['target'] not in (b, omit) and s['half'] == half]
        hits = int(r['hits'])
        if hits > max(others) and hits >= 10 * max(1, int(r['reverse'])):
            winners.append((' '.join(sorted((a, b))), hits, int(r['eligible'])))
    for floor in (0, 2, 5):
        passed = [name for name, h, n in winners if 100*h >= floor*n]
        print('omit', omit or '-', 'floor', floor,
              sorted(name for name in set(passed) if passed.count(name) == 4))

def overlap(query, target):
    tag, x, _, offset = query
    _, y, minute, _ = target
    starts, q = coverage['blocks'](x, 13)
    _, t = coverage['blocks'](y, 1)
    scale = coverage['S']
    match = cKDTree(t).query(q, p=np.inf)[0] <= scale//200
    when = starts/scale + offset
    inside = (minute[0] <= when) & (when <= minute[-1])
    early = starts-x[0] < x[-1]-starts
    for half, mask in enumerate([early, ~early], 1):
        n = (mask & inside).sum()
        h = (mask & inside & match).sum()
        print(tag, half, h, n, f"{100*h/n:.2f}%" if n else 'undefined')

a, b = coverage['inputs'](*sys.argv[1:])
print('248 query half hits_inside inside rate')
overlap(a, b)
overlap(b, a)
