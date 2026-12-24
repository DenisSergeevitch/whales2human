"""Recompute all scores and audit model variants from exported held-out predictions."""
from pathlib import Path
import csv
from collections import defaultdict
from statistics import mean
import sys
here = Path(sys.argv[1])


def read(n):
    with (here / (n + '.csv')).open() as f:
        return list(csv.DictReader(f))
rows = read('predictions')
groups = defaultdict(list)
for r in rows:
    groups[r['panel'], r['split'], r['tag']].append(r)
daily = read('daily')
keys='rhythm rhythm_now context now minus60 plus60 both_lags lags_now time time_now motion motion_now'.split()
for r in daily:
    g = groups[r['panel'], r['split'], r['tag']]
    assert len(set((q['code'] for q in g))) == len(g) == int(r['n'])
    for k in keys:
        assert abs(float(r[k]) - mean(((float(q[k]) - int(q['y'])) ** 2 for q in g))) < 1e-12
    if r['panel'].endswith('_history'):
        other = groups[r['panel'].split('_')[0], r['split'], r['tag']]
        assert [(q['code'], q['block']) for q in other] == [(q['code'], q['block']) for q in g]
for r in read('summary'):
    g = [s for s in daily if (s['split'], s['panel']) == (r['split'], r['panel'])]
    for k in keys:
        assert abs(mean((float(s[k]) for s in g)) - float(r[k])) < 1e-12
print('Verified all daily Brier scores and equal-date means', len(daily), len(rows))
for panel in ('manual', 'manual_history', 'auto', 'auto_history'):
    g = [s for s in daily if s['split'] == 'within' and s['panel'] == panel and (s['available'] == s['n'])]
    print(panel, 'fully scored tags', len(g), sum((int(r['n']) for r in g)))
    print({k: round(mean((float(r[k]) for r in g)), 7) for k in keys + ['gain']})
