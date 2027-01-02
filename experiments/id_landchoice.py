"""What timing evidence exists for the selected substitute?"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import runpy
import sys

import numpy as np
from scipy.spatial.transform import Rotation

here = Path(__file__).parent
rows = json.loads((Path(sys.argv[1]) / 'roster.json').read_text())
m = runpy.run_path(str(here / 'id_bandnull_approach.py'))
offsets = {(a, b, t): y for t, a, _, b, y in m['windows']()}
pair = lambda r: (r['a'], r['b'])
test = {}
for r in sorted(rows, key=lambda x: (x['t'], x['i'])):
    if len(r['ys']) > 1:
        test.setdefault(pair(r), r)

counts = defaultdict(Counter)
for day in sorted({r['day'] for r in rows}):
    c = counts[day]
    omit = {file for r in rows if r['day'] == day for file in pair(r)}
    train = [r for r in rows if omit.isdisjoint(pair(r))]
    freq = Counter(map(pair, train))
    rot, _ = Rotation.align_vectors([r['ys'][r['j']] for r in train],
                                    [r['x'] for r in train],
                                    weights=[1/freq[pair(r)] for r in train])
    for r in test.values():
        if r['day'] != day:
            continue
        c['queries'] += 1
        x = rot.apply(r['x'])
        y = np.array(r['ys'])
        err = np.degrees(np.arctan2(np.linalg.norm(np.cross(y, x), axis=1), y @ x))
        j = r['j']
        assert np.diff(np.sort(err)).min() > 1e-10
        c['correct'] += int(err.argmin() == j and err[j] <= 15)
        c['first'] += int(j == 0)
        donors = [q['x'] for q in test.values() if q['day'] == day and pair(q) != pair(r)]
        assert donors
        hits = 0
        for direction in rot.apply(donors):
            angles = np.degrees(np.arccos(np.clip(y @ direction, -1, 1)))
            gap = np.partition(angles, 1)[1] - angles.min()
            hits += int(gap > 1e-10 and angles.argmin() == j and angles[j] <= 15)
        c['donor_expected'] += hits / len(donors)
        err[j] = np.inf
        k = err.argmin()
        if err[k] > 15:
            c['held'] += 1
            continue
        c['issued'] += 1
        t = r['t']
        ix = (*pair(r), t)
        right = m['groups'](*m['early'](m['B'], r['b'], offsets[ix]))
        np.testing.assert_allclose([v for v, _ in right], y)
        same = m['link'](right[j][1], right[k][1]) is not None
        other = any((*pair(q), q['t']) == ix and q['j'] == k and q['i'] != r['i']
                    for q in rows)
        c['same'] += int(same)
        c['other'] += int(other)
        c['both'] += int(same and other)
        c['neither'] += int(not (same or other))

fields = 'queries correct held issued same other both neither first donor_expected'.split()
with (here/'id-landchoice.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['day', *fields])
    for d, c in [*counts.items(), ('all', sum(counts.values(), Counter()))]:
        out.writerow([d, *(c[k] for k in fields)])
