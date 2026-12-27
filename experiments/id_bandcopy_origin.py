"""Rotate complete source pairs as external residual calibration sets."""
import csv
from collections import defaultdict
from bisect import bisect_right
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
from statistics import median, mean
import sys
from tempfile import TemporaryDirectory


here = Path(__file__).resolve().parent
root, src = map(Path, sys.argv[1:])


def write(key,rows):
    with (here/f'id-bandcopy-origin-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


# Isolate the original script's output and reproduce the frozen decisions.
with TemporaryDirectory() as work:
    tmp = Path(work)
    for filename,digest in [
        ('id_bandnull_transfer.py','74e8e44e54ed2e13cad0b5fc3b0c0bca81e2c088d92335b86a221973ff54c680'),
        ('stereo_caller_label.py','6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e'),
        ('stereo-caller-label.sha256','1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383')]:
        data = (src/filename).read_bytes()
        assert sha256(data).hexdigest()==digest
        (tmp/filename).write_bytes(data)
    old = runpy.run_path(str(tmp/'id_bandnull_transfer.py'))
    for key,digest in [('pairs','acc2c4451ddc55c6514b733ddd040f4e68b248a554247ada5417b78dc70af166'),
                       ('selected','a12a393b7c7a08de2eb8f5a460fff1c709c793edd8e119d8f8b9f1ad0c116d39'),
                       ('summary','e82135df840fd9c6cdb7136681031b33c167caf9f309bb56113d09baaaff7f3b')]:
        assert sha256((tmp/f'id-bandnull-transfer-{key}.csv').read_bytes()).hexdigest()==digest


orig = (1360,1381)
picked = old['picked']
ep,comp = old['episode'],old['comp']
sources = [orig]+list(picked)
donors = dict(old['donors'])
for i in orig:
    donors[i] = old['extract'](i)
    for r in donors[i]:
        r['score'] = old['residual'](r['band'],540,r['delay'])
limits = {s:max(r['score'] for i in s for r in donors[i]) for s in sources}
assert abs(limits[orig]-.03293495129697365)<1e-12
assert set(map(comp.get,orig)).isdisjoint(comp[i] for s in picked for i in s)
print('source episodes',list(map(ep.get,orig)),set(ep[i] for i,j in picked),flush=True)

# Recreate scores for every original offer, retaining its test pair.
offers = defaultdict(list)
for i,j in picked:
    ws,os = donors[i],donors[j]
    for w,o in product(ws,os):
        a,b = [median(r['delay'] for r in side if r is not held)
               for side,held in [(ws,w),(os,o)]]
        if abs(a-b)<=4:
            continue
        events = []
        for role,r in [('W',w),('O',o)]:
            p = old['strongest'](r['band'],540)
            d = old['measure'](r['raw'],r['band'],p,r['floor'])
            decision = old['classify'](d,a,b)[0] if d is not None else '-'
            if decision!='-':
                events.append(('solo' if decision==role else 'wrong',old['residual'](r['band'],p,d)))
        both = sum(kind=='solo' for kind,v in events)==2
        for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
            decision,score = old['decide'](w,o,a,b,db,shift)
            if decision!='-':
                events.append(('mix',score))
        for kind,v in events:
            offers['all',i,j,kind].append(v)
            if both:
                offers['both',i,j,kind].append(v)

kinds = ('mix','solo','wrong')
for r in old['details']:
    n = [len(offers[r['panel'],r['w'],r['o'],kind]) for kind in kinds]
    assert n==[r['old_W']+r['old_O'],r['old_solo_hit'],r['old_solo_wrong']]
for values in offers.values():
    values.sort()


def evaluate(panel,tests,source):
    out = {}
    groups = defaultdict(list)
    for i,j in tests:
        lost = {}
        for k in kinds:
            values = offers[panel,i,j,k]
            count = len(values)-bisect_right(values,limits[source])
            out[k] = out.get(k,0)+len(values)
            out[k+'_lost'] = out.get(k+'_lost',0)+count
            if values:
                lost[k] = count/len(values)
        if 'solo' in lost and 'mix' in lost:
            groups[ep[i]].append(lost)
    for k in ['mix','solo']:
        out[k+'_rate'] = mean(mean(r[k] for r in g) for g in groups.values())
    out['gap'] = out['mix_rate']-out['solo_rate']
    return dict(episodes=len(groups),pairs=sum(map(len,groups.values())),**out)


fixed = evaluate('all',picked,orig)
assert [fixed[k+'_lost'] for k in kinds]==[35213-6186,802,31]
assert abs(fixed['gap']-(.7993385999900415-.27643604281098055))<1e-12
rows,summary = [],[]
metrics = ['mix_rate','solo_rate','gap']
for panel in ('all','both'):
    for s in picked:
        excluded = set(map(ep.get,orig+s))
        tests = [(i,j) for i,j in picked if ep[i] not in excluded]
        assert set(map(comp.get,orig+s)).isdisjoint(comp[i] for t in tests for i in t)
        for omit in ['']+sorted(set(ep[i] for i,j in tests)):
            target = [(i,j) for i,j in tests if ep[i]!=omit]
            alt = evaluate(panel,target,s)
            base = evaluate(panel,target,orig)
            rows.append(dict(panel=panel,w=s[0],o=s[1],source=ep[s[0]],omit=omit,
                             n=sum(len(donors[i]) for i in s),limit=limits[s],**alt,
                             **{'original_'+k:v for k,v in base.items()},
                             **{'diff_'+k:alt[k]-base[k] for k in metrics}))
    for omit in ['']+sorted(set(ep[i] for i,j in picked)):
        pool = [r for r in rows if r['panel']==panel and r['omit']==omit]
        if not pool:
            continue
        for source in ['all']+sorted(set(r['source'] for r in pool)):
            sample = [r for r in pool if source=='all' or r['source']==source]
            for k in ['limit']+metrics+['original_'+m for m in metrics]+['diff_'+m for m in metrics]:
                vals = [r[k] for r in sample]
                balanced = mean(mean(r[k] for r in sample if r['source']==g)
                                for g in set(r['source'] for r in sample))
                center = limits[orig] if k=='limit' else 0
                summary.append(dict(panel=panel,omit=omit,source=source,metric=k,n=len(vals),
                                    low=min(vals),median=median(vals),high=max(vals),
                                    average=mean(vals),balanced=balanced,
                                    below=sum(v<center for v in vals),above=sum(v>center for v in vals)))
write('sources',rows)
write('summary',summary)
