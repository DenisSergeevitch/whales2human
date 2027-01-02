"""Exchange delays between competing early links on the same recordings."""
from bisect import bisect_left
import csv
from collections import defaultdict
from itertools import permutations
import json
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).parent
h = runpy.run_path(str(here / 'id_bandnull_approach.py'))
assign = runpy.run_path(str(here / 'id_landholdtime.py'))['assign']
rows = json.loads((Path(sys.argv[1]) / 'fork.json').read_text())
early = json.loads((Path(sys.argv[1]) / 'roster.json').read_text())
def key(r):
    return r['a'], r['b']


# Post-result provenance check against the separate 102-query analysis.
unique = {}
for r in sorted(early, key=lambda x: (x['t'], x['i'])):
    if len(r['ys']) >= 2:
        unique.setdefault(key(r), r)
pairs = [(unique[key(r)], r) for r in rows if key(r) in unique]
print('Overlapping recording pairs, same minutes, same A queries:',
      len(pairs), sum(u['t'] == r['t'] for u,r in pairs),
      sum((u['t'],u['i']) == (r['t'],r['i']) for u,r in pairs))
windows = {(a,b,t): (x,y) for t,a,x,b,y in h['windows']()}
tables = {key: defaultdict(list) for key in ('all','supported','disjoint')}
seen = set()
for r in rows:
    a,b,t = r['a'],r['b'],r['t']
    assert (a,b) not in seen
    seen.add((a,b))
    times = []
    for device, file, start in zip((h['A'],h['B']), (a,b), windows[a,b,t]):
        groups = h['groups'](*h['early'](device, file, start))
        axes = np.stack([g for g,_ in groups])
        times.append(assign(*h['early'](device, file, start+30), axes))
    x = times[0][r['i']]
    ys = times[1]
    obs = defaultdict(list)
    for u,v in permutations(r['alts'], 2):
        y = ys[u['j']]
        assert len(x) == u['na'] and len(y) == u['nb']
        # The 120 ms thinning makes hits within a 30 ms band unique.
        assert (np.diff(x) > 120000).all() and (np.diff(y) > 120000).all()
        def count(lag):
            hits = 0
            for stamp in x:
                k = bisect_left(y, stamp-lag-15000)
                if k < len(y) and y[k] <= stamp-lag+15000:
                    hits += 1
            return hits
        own, swapped = count(u['lag']), count(v['lag'])
        assert own == u['hits']
        outcome = int(own >= 6)*2 + int(swapped >= 6)
        obs['all'].append(outcome)
        if min(len(x), len(y), len(ys[v['j']])) >= 6:
            obs['supported'].append(outcome)
            if abs(u['lag']-v['lag']) > 30000:
                obs['disjoint'].append(outcome)
    for key, outcomes in obs.items():
        tables[key][r['day']].append(np.bincount(outcomes, minlength=4))

with (here/'id-landexchange.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow('panel date days queries ordered neither swapped_only own_only both own_rate swapped_rate difference'.split())
    for key, days in tables.items():
        daily = {d: np.mean([q/q.sum() for q in queries], axis=0) for d,queries in days.items()}
        def summarize(label, keep):
            queries = [q for d in keep for q in days[d]]
            if not queries:
                return
            raw = np.sum(queries, axis=0)
            _, swap, own, both = np.mean([daily[d] for d in keep], axis=0)
            out.writerow([key,label,len(keep),len(queries),sum(raw),*raw,
                          *[f'{x:.6f}' for x in (own+both,swap+both,own-swap)]])
        summarize('all', sorted(days))
        for d in sorted(days):
            summarize(d, [d])
            summarize('omit-'+d, sorted(set(days)-{d}))
