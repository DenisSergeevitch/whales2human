"""Diagnostic reciprocal check restricted to catalogue-linked groups."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
turn = runpy.run_path(str(HERE/'id_landturnfit.py'))
beam = turn['beam']
pair, fit, unit, nearest = (beam[k] for k in ('pair','fit','unit','nearest'))


def angles(cos):
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def trial(r, pool, rotation, cutoff, hide):
    keep = [j for j in range(len(r['ys'])) if not hide or j != r['j']]
    y = unit(r['ys'])[keep]
    a = [s for s in pool if s['i'] == r['i'] or s['j'] in keep]
    assert len({s['j'] for s in pool}) == len(pool)
    assert all(s['ys'] == r['ys'] for s in a)
    k, distance, _ = nearest(angles(y @ (rotation @ unit(r['x']))))
    if k is None or distance > cutoff:
        return len(a), 'held', 'held'
    outcome = 'substitute' if hide else ('correct' if keep[k] == r['j'] else 'wrong')
    x = np.stack([rotation @ unit(s['x']) for s in a])
    back, _, _ = nearest(angles(x @ y[k]))
    return len(a), outcome, outcome if back is not None and a[back]['i'] == r['i'] else 'held'


def counts(period, scope, rows):
    out = dict(period=period, scope=scope, queries=len(rows))
    for i, prefix in enumerate(('full','hidden')):
        data = [v[i] for v in rows]
        out[prefix+'_multiple'] = sum(n > 1 for n, _, _ in data)
        out[prefix+'_contested_issues'] = sum(n > 1 and x != 'held' for n, x, _ in data)
        for label in (('substitute',) if i else ('correct','wrong','held')):
            out[label] = sum(x == label for _, x, _ in data)
            out['return_'+label] = sum(y == label for _, _, y in data)
    return out


def evaluate(period, rows, early, limit):
    later = period == 'late'
    name = 'id-landforward.csv' if later else 'id-landcal.csv'
    with (HERE/name).open() as f:
        baseline = {r.get('date', r.get('day')): r for r in csv.DictReader(f)
                    if r.get('fit','fixed') == 'fixed'}
    tests = {}
    for r in sorted(rows, key=lambda x: (x['t'], x['i'])):
        if len(r['ys']) >= 2:
            tests.setdefault(pair(r), r)
    days = {}
    for day in sorted({s['day'] for s in tests.values()}):
        excluded = turn['files']([s for s in rows if s['day'] == day])
        train = [s for s in early if s['day'] != day and turn['files']([s]).isdisjoint(excluded)]
        assert not later or len(train) == len(early)
        rot = fit(train)
        cut = limit if later else float(baseline[day]['cutoff_deg'])
        days[day] = []
        for r in tests.values():
            if r['day'] != day:
                continue
            pool = [s for s in rows if pair(s) == pair(r) and s['t'] == r['t']]
            days[day].append([trial(r, pool, rot, cut, hide) for hide in (False, True)])
        row = counts(period, day, days[day])
        for k in ('queries','correct','wrong','held','substitute'):
            assert row[k] == int(baseline[day][k])
        yield row
    for drop in [None, *days]:
        yield counts(period, 'omit-'+drop if drop else 'all',
                     [v for d, group in days.items() if d != drop for v in group])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    early = turn['read'](root/'roster.json', beam['DIGEST'])
    late = turn['read'](root/'turn.json', turn['TURN'])
    limit = turn['cutoff'](early)
    rows = list(evaluate('early', early, early, limit)) + list(evaluate('late', late, early, limit))
    with (HERE/'id-landbackpool.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
