"""Recompute stereo sensitivity on the reciprocal annotation intersection."""
import csv
import runpy
import sys
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from math import prod
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def checked(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-bandstereo-portable-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


# Isolate the original solver's output files and validate its complete baseline.
program = 'id_bandstereo_bounds.py'
assert sha256((here/program).read_bytes()).hexdigest()=='4ff543453ec2d481a25e48f53072856445054d9905fd2a5e152bb86d3b69f60b'
with TemporaryDirectory() as temp:
    tmp = Path(temp)
    for f in [program,'id-audiopauses-members.csv','id-bandstereo-pairs.csv']:
        (tmp/f).write_bytes((here/f).read_bytes())
    original = runpy.run_path(str(tmp/program))
    for f in ['id-bandstereo-bounds.csv','id-bandstereo-witnesses.csv']:
        assert (tmp/f).read_bytes()==(here/f).read_bytes()

old = checked(here/'id-bandstereo-summary.csv','44844e32d0c02c493e23c7fe1f60135179e05190b63d92b8bea7c41cb011e492')
rows = original['rows']
metrics = original['metrics']


def averages(sample):
    episodes = {r['episode'] for r in sample}
    vals = dict(groups=len(episodes),pairs=len(sample),directions=sum(int(r['n']) for r in sample))
    for k in metrics[:4]+['early_level','early_profile']:
        vals[k] = mean(mean(float(r[k]) for r in sample if r['episode']==e) for e in episodes)
    for k in metrics[4:]:
        vals[k] = vals['pulse_spectrum']-vals[k[6:]]
    return vals


def subset(r, excluded):
    return [s for s in rows if s['panel']==r['panel'] and s['greedy']>=r['greedy']
            and (r['cut']=='all' or (r['cut']=='episode')==(s['episode']==r['episode']))
            and (s['a'],s['b']) not in excluded]


for r in old:
    for key,v in averages(subset(r,set())).items():
        assert float(r[key])==v

ret = checked(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
dialog = checked(root/'S01/sperm-whale-dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')


def vector(r):
    n = D(r['nClicks'])
    if n<3 or n!=int(n):
        return ()
    start = D(r['TsTo'])
    gaps = [D(r.get('ICI'+str(k)) or 'NaN') for k in range(1,int(n))]
    if start<0 or any(not v.is_finite() or v<=0 for v in gaps):
        return ()
    return list(accumulate([start]+gaps))+gaps[:2]


left = {j:vector(r) for j,r in enumerate(ret) if r['Tag']=='sw061b'}
right = [vector(r) for r in dialog if r['REC'][:6]=='sw061b']
links,back = defaultdict(list),defaultdict(list)
for j,x in left.items():
    for k,y in enumerate(right):
        if x and len(x)==len(y) and all(abs(a-b)<=D('.002') for a,b in zip(x,y)):
            links[j].append(k)
            back[k].append(j)
valid = {j for j,ks in links.items() if len(ks)==1 and len(back[ks[0]])==1}
idx = {r['clip']:int(r['s19a_line'])-2 for r in original['members'] if r['mode']=='possible'}
edges = {(r['a'],r['b']) for r in rows if r['panel']=='matched'}
removed = {(a,b) for a,b in edges if D(ret[idx[a]]['nClicks'])!=D(ret[idx[b]]['nClicks'])}
assert len(removed)==3 and removed=={(a,b) for a,b in edges if {idx[a],idx[b]}-valid}

means = []
for r in old:
    sample = subset(r,removed)
    vals = averages(sample) if sample else {}
    rec = {k:r[k] for k in ['panel','greedy','cut','episode']}
    for k in ['groups','pairs','directions']+metrics+['early_level','early_profile']:
        rec['before_'+k] = r[k]
        rec[k] = vals.get(k,0 if k in ('groups','pairs','directions') else '')
    means.append(rec)
write('means',means)

comparison = []
for panel in ('matched','level'):
    groups = defaultdict(list)
    for r in rows:
        if r['panel']==panel and (r['a'],r['b']) not in removed:
            groups[r['episode']].append(r)
    solutions = {e:original['solve'](g) for e,g in groups.items()}
    for r in original['summary']:
        if r['panel']!=panel:
            continue
        es = [e for e in groups if r['cut']=='all' or (r['cut']=='episode')==(e==r['episode'])]
        rec = {k:r[k] for k in ['panel','cut','episode','metric']}
        for k in ('episodes','pool','maximum','sets','low','high'):
            rec['before_'+k] = r[k]
        rec.update(episodes=len(es),pool=sum(len(groups[e]) for e in es),
                   maximum=sum(solutions[e][0] for e in es),
                   sets=prod(solutions[e][1] for e in es) if es else 0)
        for side in ('low','high'):
            v = mean(solutions[e][2][r['metric'],side][0] for e in es) if es else None
            rec[side] = v if v is not None else ''
            rec[side+'_pct'] = round(float(v)*100,5) if v is not None else ''
        comparison.append(rec)
        if r['cut']=='all' and r['metric']=='minus_early_spectrum':
            print(rec)
write('bounds',comparison)
