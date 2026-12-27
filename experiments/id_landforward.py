"""Chronological transfer check on separate instrument frames."""
from collections import Counter
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).parent
beam = runpy.run_path(str(here / 'id_landbeam.py'))
root = Path(sys.argv[1])
raw = (root / 'roster.json').read_bytes()
assert beam['check_roster'](raw) == beam['DIGEST']
early = json.loads(raw)
late = json.loads((root / 'turn.json').read_bytes())
assert min(r['day'] for r in late) >= '2019-11-05'
pair, fit, nearest = (beam[k] for k in ('pair', 'fit', 'nearest'))
dist = sorted(r['backup_deg'] for r in beam['score'](early))
assert len(dist) == 102
limit = max(x for x in dist if x < dist[10])
print('Early angular limit', limit)
tests = {}
for r in sorted(late, key=lambda x: (x['t'], x['i'])):
    if len(r['ys']) >= 2:
        tests.setdefault(pair(r), r)


def count(rotation, queries):
    out = Counter()
    for r in queries:
        out['queries'] += 1
        if rotation is None:
            out['held'] += 1
            continue
        x = rotation @ beam['unit'](r['x'])
        y = beam['unit'](r['ys'])
        angles = np.degrees(np.arccos(np.clip(y @ x, -1, 1)))
        k, d, _ = nearest(angles)
        winner, residual, _ = nearest(np.delete(angles, r['j']))
        if k is None or d > limit:
            out['held'] += 1
        else:
            out['correct' if k == r['j'] else 'wrong'] += 1
        if winner is not None and residual <= limit:
            out['substitute'] += 1
    return out


columns = 'queries correct wrong held substitute'.split()
totals = {}
with (here / 'id-landforward.csv').open('w', newline='') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['date', 'fit', 'training_links', 'angle_from_early_deg', *columns])
    for day in sorted({r['day'] for r in tests.values()}):
        queries = [r for r in tests.values() if r['day'] == day]
        excluded = {a for r in late if r['day'] == day for a in pair(r)}
        prior = [r for r in late if r['day'] < day and excluded.isdisjoint(pair(r))]
        assert all(excluded.isdisjoint(pair(r)) for r in early)
        fixed = fit(early)
        refit = fit(prior)
        change = '' if refit is None else round(float(np.degrees(np.arccos(
            np.clip((np.trace(fixed.T @ refit)-1)/2, -1, 1)))), 4)
        for label, model, size in [('fixed', fixed, len(early)), ('forward', refit, len(prior))]:
            c = count(model, queries)
            writer.writerow([day, label, size, change if label == 'forward' else '', *(c[k] for k in columns)])
            totals.setdefault(('all', label), Counter()).update(c)
            if refit is not None:
                totals.setdefault(('supported', label), Counter()).update(c)
    for (period, label), c in totals.items():
        writer.writerow([period, label, '', '', *(c[k] for k in columns)])
