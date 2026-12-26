"""Brute-force synthetic and independent integer checks on the measured frontier."""
import csv
from pathlib import Path
import random
import runpy

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

here = Path(__file__).resolve().parent
solve = runpy.run_path(str(here/'id_frontier.py'))['solve']


def brute(rows,strict):
    def quality(m):
        h = sum(r['winner']==r['label'] for r in m)
        f = sum(r['status']!='known' for r in m)
        w = len(m)-h-f
        if strict and (f or w):
            return (-1,0,0)
        if f*10>sum(r['status']!='known' for r in rows) or 10*w>h+w:
            return (-1,0,0)
        return (h,-w-f,-f)
    best = (0,0,0)
    for mask in range(1<<len(rows)):
        selected = [r for i,r in enumerate(rows) if mask>>i&1]
        if all(mask>>j&1 for r in selected for j,s in enumerate(rows)
               if s['top']>=r['top'] and s['gap']>=r['gap']):
            best = max(best,quality(selected))
    result = solve(rows,strict)['monotone']
    assert best==quality([r for i,r in enumerate(rows) if result>>i&1])


def integer(rows,strict):
    top,gap = (np.array([float(r[k]) for r in rows]) for k in ('top','gap'))
    hits = np.array([r['winner']==r['label'] for r in rows],int)
    absent = np.array([r['status']!='known' for r in rows],int)
    wrong = 1-hits-absent
    n = len(rows)
    i,j = np.where((top[:,None]<=top)&(gap[:,None]<=gap)&~np.eye(n,dtype=bool))
    k = np.arange(len(i))
    rel = coo_matrix((np.r_[np.ones(len(i)),-np.ones(len(i))],(np.r_[k,k],np.r_[i,j])),
                     shape=(len(i),n))
    constraints = [LinearConstraint(rel,ub=0),
                   LinearConstraint(absent,ub=0 if strict else absent.sum()//10),
                   LinearConstraint(wrong if strict else 9*wrong-hits,ub=0)]
    # Exact priority by hits, then total errors, then missing issues.
    c = -(n+1)**2*hits + (n+1)*(absent+wrong) + absent
    result = milp(c,integrality=1,bounds=Bounds(0,1),constraints=constraints,
                  options={'mip_rel_gap':0})
    assert result.success
    chosen = np.rint(result.x).astype(int)
    return hits@chosen,wrong@chosen,absent@chosen


rng = random.Random(2215)
for size in range(1,13):
    for classes in ['hhhaf','hhhhhhhhhhhf','aaaaaaaaaaah']:
        labels = (rng.sample(classes,size) if size<=len(classes)
                  else rng.choices(classes,k=size))
        panel = [dict(top=rng.randrange(5),gap=rng.randrange(5),winner=k,label='h',
                      status='hidden' if k=='a' else 'known') for k in labels]
        for strict in (True,False):
            brute(panel,strict)
print('72 exhaustive synthetic comparisons passed')
with (here/'id-frontier-witnesses.csv').open() as f:
    data = list(csv.DictReader(f))
with (here/'id-frontier-bounds.csv').open() as f:
    summary = list(csv.DictReader(f))
count = 0
for r in summary:
    if r['method']!='monotone':
        continue
    panel = [a for a in data if a['schedule']==r['schedule'] and a['date']!=r['drop']]
    assert all(a['winner'] for a in panel)
    actual = integer(panel,r['zero']=='1')
    expected = int(r['hits']),int(r['wrong']),int(r['issued_hidden'])+int(r['issued_natural'])
    assert actual==expected,(r,actual)
    count += 1
print(count,'integer programs matched hits, wrong and absent issues')
