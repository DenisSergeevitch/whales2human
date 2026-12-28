"""Audit 705 edges on later marks. Use the same frozen directions and lag."""
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).parent
root = Path(sys.argv[1])
m = runpy.run_path(str(here/'id_bandnull_approach.py'))
assign = runpy.run_path(str(here/'id_landholdtime.py'))['assign']
beam = runpy.run_path(str(here/'id_landbeam.py'))
raw = (root/'roster.json').read_bytes()
assert beam['check_roster'](raw) == beam['DIGEST']
tests = beam['score'](json.loads(raw))
screen = json.loads((root/'screen.json').read_text())
offsets = {(a,b,t):y for t,a,_,b,y in m['windows']()}


def key(r):
    return r['a'], r['b'], r['t'], r['i']


edges = {key(r): r['edges'] for r in screen}
assert len(edges) == len(screen) == len(tests) == 102
counts = defaultdict(Counter)
for q in tests:
    c = counts[q['day']]
    pairs = edges[key(q)]
    upper = {b for a,b in pairs}
    c['queries'] += 1
    c['target_upper'] += int(q['j'] in upper)
    c['uniform_upper'] += len(upper) / q['n']
    if not pairs:
        continue
    c['with_edge'] += 1
    start = offsets[q['a'],q['b'],q['t']]
    B = m['B']
    groups = m['groups'](*m['early'](B, q['b'], start))
    assert len(groups) == q['n']
    axes = np.stack([g for g,_ in groups])
    late = assign(*m['early'](B, q['b'], start+30), axes)
    flags = set()
    for lo, hi in pairs:
        c['edges'] += 1
        _, lag = m['link'](groups[lo][1], groups[hi][1])
        assert lag < 0
        x, y = late[lo], late[hi]
        if min(len(x), len(y)) < 6:
            continue
        flags.add('supported')
        c['supported'] += 1
        for label, sec in [('pass',0),('plus',10),('minus',-10)]:
            z = np.sort((y + sec*1_000_000) % 30_000_000)
            ok = np.abs(x[:,None]-z-lag) <= 15000
            # Reuse of endpoints is forbidden, even across a wrap.
            i,j = np.nonzero(ok)
            if np.any(np.diff(i)<=0) or np.any(np.diff(j)<=0):
                raise ValueError('Non-unique shifted match')
            if len(i) >= 6:
                flags.add(label)
                c[label] += 1
    for label in flags:
        c['any_'+label] += 1

cols = ('queries with_edge edges supported pass plus minus any_supported '
        'any_pass any_plus any_minus target_upper uniform_upper').split()
with (here/'id-landpersist.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['day',*cols])
    for day, c in [('all',sum(counts.values(),Counter())), *sorted(counts.items())]:
        out.writerow([day, *(round(c[k],6) for k in cols)])
