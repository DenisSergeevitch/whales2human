"""Specificity of #3235's original target template on matched substitutions."""
import csv
from collections import Counter
import hashlib
import importlib.util
import math
from pathlib import Path
import sys
import tempfile
import numpy as np
from scipy.signal.windows import tukey

root,external = map(Path,sys.argv[1:])
source = external.read_bytes()
if hashlib.sha256(source).hexdigest()!='8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a':
    raise ValueError('Expected score.py at SeiOkami/whales2human b33a42156bdf05bd0047870badb58dbfbb1ac8fe')
manifest = Path(__file__).with_name('stereo-caller-label.sha256').read_bytes()
assert hashlib.sha256(manifest).hexdigest()=='1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
counts = Counter()
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/'external'/'score.py'
    path.parent.mkdir()
    path.write_bytes(source)
    (Path(tmp)/'stereo-caller-label.sha256').write_bytes(manifest)
    spec = importlib.util.spec_from_file_location('external3235',path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    crops,marks = m.read_inputs(root/'S07',root/'S19A/retagged.csv',counts)

comp,blocks = m.components(crops,counts)
raw = m.planted(crops,marks,comp,blocks,counts,[],m.best_match,m.fit_nuisance)
cases = m.decisions(raw,'masked')
assert len(cases)==101 and m.totals(cases)==[[140,404,6],[220,404,5]]
print('Reproduced original',m.totals(cases),flush=True)
clip = {c.clip:c for c in crops}
pool = {}
for c in crops:
    if c.clip not in comp or not c.complete or len(c.marks)<4:
        continue
    last = len(c.marks)-1
    if not m.isolated(c,last,marks):
        continue
    pos = c.center(c.marks[last])
    pulse = None if pos is None else c.segment(pos,90)
    template = m.target_template(c,last,marks)
    if template is not None and pulse is not None:
        tapered = pulse*tukey(180,.25)[:,None]
        if np.linalg.norm(tapered)>0:
            pool[c.clip] = (template,tapered)
assert len(pool)==counts['eligible_final_donors']==180


def context(c):
    for j in range(len(c.marks)-1,0,-1):
        if not m.isolated(c,j,marks):
            continue
        t = c.marks[j]
        p = c.center(t)
        prior = m.nuisance_donor(c,j,marks)
        if p is None or prior is None:
            continue
        y = c.segment(p,3600)
        if y is not None and not any(2280<=abs(c.frame(u)-p)<=3240 for u,*_ in marks[c.rec]):
            return t,y,m.fit_nuisance(y,3600,prior)
    raise AssertionError('missing original context')


def alarms(x,w,gate):
    v,pos = m.best_match(x,3600+m.MASKED_SEARCH,w)
    return int(v>gate),pos-3600


records = []
for r in sorted(cases,key=lambda v:v['clip']):
    c,d = clip[r['clip']],clip[r['donor']]
    t,y,removal = context(c)
    earlier = [clip[i] for i in pool if clip[i].rec==c.rec and clip[i].marks[-1]<t]
    original = min((a for a in earlier if a.slot!=c.slot and comp[a.clip]!=comp[c.clip]),
                   key=lambda a:(t-a.marks[-1],a.clip))
    assert original.clip==d.clip
    third = [a for a in earlier if a.slot!=d.slot and comp[a.clip] not in {comp[c.clip],comp[d.clip]}]
    other = min(third,key=lambda a:(abs(a.marks[-1]-d.marks[-1]),a.clip),default=None)
    w = pool[d.clip][0]
    entry = dict(rec=c.rec,block=r['block'],recipient=c.clip,target=d.clip,other=other.clip if other else None)
    for k,(mode,bg) in enumerate(zip(('raw','sub'),(y,y-removal))):
        training = sorted(a['masked'][k][0] for a in raw if a['block']!=r['block'])
        gate = training[math.ceil(.95*len(training))-1]
        assert gate==r['scored'][k][3] and len(training)>=20
        out = Counter()
        out['blank_alert'],loc = alarms(bg,w,gate)
        out['blank_near'] = out['blank_alert']*sum(abs(loc-shift)<=60 for shift in m.OFFSETS)
        for label,donor in [('target',d),('other',other)]:
            if donor is None:
                continue
            pulse = pool[donor.clip][1]
            inject = pulse*(10**(-12/20)*np.linalg.norm(y[3510:3690])/np.linalg.norm(pulse))
            for shift in m.OFFSETS:
                mixture = bg.copy()
                mixture[3510+shift:3690+shift] += inject
                alert,at = alarms(mixture,w,gate)
                out[label+'_alert'] += alert
                out[label+'_near'] += alert*(abs(at-shift)<=60)
        assert (out['target_near'],out['blank_alert'])==(r['scored'][k][0],r['scored'][k][2])
        entry[mode] = out
        entry[mode+'_gate'] = gate
    records.append(entry)


def groups(rows):
    return sorted({v['block'] for v in rows})


def triples(rows):
    taken = set()
    for r in rows:
        ids = {comp[r[k]] for k in ('recipient','target','other')}
        assert len(ids)==3
        if taken.isdisjoint(ids):
            taken.update(ids)
            yield r


def inventory(rows):
    a,b = ({r[k] for r in rows if r[k]} for k in ['target','other'])
    return dict(n=len(rows),target_clips=len(a),other_clips=len(b),donor_union=len(a|b),
                target_components=len({comp[i] for i in a}),other_components=len({comp[i] for i in b}),
                all_components=len({comp[r['recipient']] for r in rows}|{comp[i] for i in a|b}))


matched = [r for r in records if r['other']]
panels = dict(original=records,matched=matched,greedy=list(triples(matched)))
all_blocks = groups(records)
print({k:inventory(v) for k,v in panels.items()})
summary,rates = [],[]
for panel,rows in panels.items():
    for method in ('raw','sub'):
        for block in ['all']+all_blocks:
            sub = [v for v in rows if block=='all' or v['block']==block]
            gates = {r[method+'_gate'] for r in records if r['block']==block}
            if block!='all':
                assert len(gates)==1
            row = dict(panel=panel,method=method,block=block,**inventory(sub),
                       gate=next(iter(gates)) if gates else '',trials=4*len(sub))
            for label in ('blank','target','other'):
                for measure in ('near','alert'):
                    k = label+'_'+measure
                    row[k] = '' if label=='other' and panel=='original' else sum(v[method][k] for v in sub)
            summary.append(row)
        if panel=='original':
            continue
        for omit in ['none']+all_blocks:
            cells = [r for r in summary if r['panel']==panel and r['method']==method and
                     r['block'] not in ('all',omit) and r['n']]
            if not cells:
                continue
            row = dict(panel=panel,method=method,omit=omit,blocks=len(cells),n=sum(v['n'] for v in cells))
            for k in ('blank_alert','blank_near','target_alert','target_near','other_alert','other_near'):
                row[k] = sum(v[k]/v['n' if k=='blank_alert' else 'trials'] for v in cells)/len(cells)
            row['near_difference'] = row['target_near']-row['other_near']
            rates.append(row)
for suffix,items in [('',summary),('-rates',rates)]:
    with Path(__file__).with_name('id-bandnull-impostor'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)
