"""Frozen RMS detection on S07 mono. Score fixed and translated anchors only."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import random
import subprocess
import sys
import numpy as np


def checked(raw,digest):
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('Input digest mismatch')
    return raw


def audit(name,digest):
    return checked(subprocess.check_output(['git','show',
                   '134c8a46e:experiments/s07-join-audit/'+name]),digest)


root = Path(sys.argv[1])
parent = {}
source = checked(Path(sys.argv[2]).read_bytes(),
                 '4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb')
exec(compile(source.split(b'\nexpected = ')[0],'id-centre-strictagree.py','exec'),parent)
a = {'__file__':'common.py'}
exec(compile(audit('common.py','016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'),
             'common.py','exec'),a)
mapping = audit('clip-rows.csv','32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')
lines = {int(r['clip']):int(r['line']) for r in csv.DictReader(mapping.decode().splitlines())}
dcfile = root/'S01'/'DominicaCodas.csv'
checked(dcfile.read_bytes(),a['DC_SHA'])
dc = a['load_dc'](dcfile)
pool = a['decoy_pool'](dc)
paths = {c:root/'S07'/f'{c}.wav' for c in range(1,363)}
checked(b''.join(sha256(p.read_bytes()).digest() for p in paths.values()),
        '3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3')


def supported(c,path,row):
    det = a['clip_detections'](str(path))[2][0]
    def fits(r):
        best = a['best_anchored'](det,a['pattern'](r['ici']),.5,.005,.00025,.002)[0]
        return best/r['n']>=.8
    if len(det)<3 or not fits(row):
        return False
    options = [j for j in pool[row['n']] if dc[j]['date']!=row['date']]
    sample = random.Random(c).sample(options,min(40,len(options)))
    return sum(fits(dc[j]) for j in sample)<=.25*len(sample)


def screen(v):
    return (4<=len(v)<=7 and v[-1]-v[0]<=192000 and
            all(5760<=z<=43200 for z in np.diff(v)))


def evaluate(path,row):
    x,rate = parent['sf'].read(path)
    assert rate==44100 and x.ndim==1
    y = parent['sosfiltfilt'](parent['sos'],parent['resample_poly'](x,320,147))
    t = parent['detect'](y,24,960)
    groups,_ = parent['proposals'](y,t,None)
    outputs = {m:[t[ix] for ix in groups['inclusive',m]] for m in ['gap','level']}
    outputs['screen'] = [v for v in outputs['level'] if screen(v)]
    marks = np.rint((.5+a['pattern'](row['ici']))*96000).astype(int)
    assert len(marks)==row['n'] and min(np.diff(marks))>384
    stats = Counter(clips=1,eligible=int(screen(marks)))
    for label,offset in [('nominal',0),('minus',-24000),('plus',24000)]:
        target = marks+offset
        assert target[0]>=0 and target[-1]<len(y)
        match = parent['align'](t,target)
        full = len(match)==len(target)
        stats[label+'_complete'] = int(full)
        for method,proposals in outputs.items():
            hit = any(len(v)==len(target) and max(abs(v-target))<=192 for v in proposals)
            assert hit==(full and any(set(v)==set(t[list(match.values())]) for v in proposals))
            stats[label+'_'+method] = int(hit)
    return stats


records = []
for c,path in paths.items():
    assert lines[c]==610+c
    row = dc[lines[c]]
    assert row['ok'] and row['n']>=3
    records.append((row['date'],supported(c,path,row),evaluate(path,row)))
assert sum(ok for d,ok,r in records)==328
dates = sorted({d for d,ok,r in records})
assert len(dates)==12
out = []
for subset in ('supported','all'):
    panels = [('all',dates)]+[('only_'+d,[d]) for d in dates]+[
        ('omit_'+d,[s for s in dates if s!=d]) for d in dates]
    for panel,keep in panels:
        totals = Counter(dict.fromkeys(records[0][2],0))
        for d,ok,r in records:
            if d in keep and (ok or subset=='all'):
                totals.update(r)
        out.append(dict(subset=subset,panel=panel,**totals))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
