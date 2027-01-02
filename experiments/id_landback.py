"""Return bearing check. Do not select the reverse roster by timing."""
from collections import Counter
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).parent
root = Path(sys.argv[1])
beam = runpy.run_path(str(here/'id_landbeam.py'))
m = runpy.run_path(str(here/'id_bandnull_approach.py'))
pair, unit, fit, nearest = (beam[k] for k in ('pair','unit','fit','nearest'))
raw = (root/'roster.json').read_bytes()
assert beam['check_roster'](raw) == beam['DIGEST']
early = json.loads(raw)
late = json.loads((root/'turn.json').read_bytes())
windows = {(a,b,t): offset for t,a,offset,b,_ in m['windows']()}
dist = sorted(r['backup_deg'] for r in beam['score'](early))
limit = max(x for x in dist if x < dist[10])
with (here/'id-landcal.csv').open() as f:
    limits = {r['day']:float(r['cutoff_deg']) for r in csv.DictReader(f) if r['cutoff_deg']}


def calibration(day):
    if day not in limits:
        assert day >= '2019-11-05'
        return fit(early), limit
    a, b = ({r[k] for r in early if r['day'] == day} for k in ('a','b'))
    return fit([r for r in early if r['day'] != day and r['a'] not in a and r['b'] not in b]), limits[day]


def trial(r, rot, cutoff):
    key = (*pair(r), r['t'])
    groups = m['groups'](*m['early'](m['A'],r['a'],windows[key]))
    xs = unit([v for v, _ in groups])
    assert np.allclose(xs[r['i']],unit(r['x']),atol=1e-10,rtol=0)
    y = unit(r['ys'])
    distances = np.degrees(np.arccos(np.clip(y @ (rot @ unit(r['x'])), -1, 1)))
    counts = Counter(queries=1, multi=int(len(xs)>1))
    for hidden in [False, True]:
        available = [j for j in range(len(y)) if not hidden or j != r['j']]
        k, d, _ = nearest(distances[available])
        if k is None or d > cutoff:
            continue
        j = available[k]
        outcome = 'substitute' if hidden else ('correct' if j == r['j'] else 'wrong')
        counts[outcome] += 1
        back = np.degrees(np.arccos(np.clip((xs @ rot.T) @ y[j], -1, 1)))
        if nearest(back)[0] == r['i']:
            counts['kept_'+outcome] += 1
    return counts


columns = 'queries multi correct wrong substitute kept_correct kept_wrong kept_substitute'.split()
rows = []
for period, roster, expected in [('early',early,[102,60,8,9]), ('late',late,[30,12,3,3])]:
    tests = {}
    for r in sorted(roster,key=lambda r:(r['t'],r['i'])):
        if len(r['ys']) >= 2:
            tests.setdefault(pair(r),r)
    total = Counter()
    for day in sorted({r['day'] for r in tests.values()}):
        rot, cutoff = calibration(day)
        counts = sum((trial(r,rot,cutoff) for r in tests.values() if r['day']==day), Counter())
        rows.append([period,day,*(counts[k] for k in columns)])
        total += counts
    print(period, total)
    assert [total[k] for k in ('queries','correct','wrong','substitute')] == expected
with (here/'id-landback.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['period','day',*columns])
    writer.writerows(rows)
