"""Fixed S04 boundary interventions. Only aggregate counts are written."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


source = Path(sys.argv[2]).read_bytes()
if sha256(source).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected the published T-3306 strictagree script')
m = {}
exec(compile(source.split(b'\nexpected = ')[0],sys.argv[2],'exec'),m)


def screen(v):
    return (4<=len(v)<=7 and v[-1]-v[0]<=192000 and
            all(5760<=z<=43200 for z in np.diff(v)))


def evaluate(y,raw,trim,path):
    edge = (raw<=960)|(len(y)-1-raw<=960)
    t = raw[~edge] if trim else raw
    groups,stats = m['proposals'](y,t,None)
    gap = groups['inclusive','gap']
    rms = groups['inclusive','level']
    c = Counter(files=1,peaks=len(t),edge_before=int(edge.sum()),
                edge_after=0 if trim else int(edge.sum()),groups=len(gap),
                large=0,blocked=0,cuts=stats['inclusive','level']['accepted'])
    for ix in gap:
        if len(ix)<8:
            continue
        c['large']+=1
        loc = []
        for p in t[ix]:
            start = max(0,p-144)
            loc.append(start+np.argmax(abs(y[start:p+145])))
        c['blocked']+=int(min(loc)<48 or max(loc)+144>len(y))
    assert len(rms)==len(gap)+c['cuts']
    assert c['cuts']<=c['large']-c['blocked']
    whole = [ix for ix in rms if len(ix)>=2]
    gated = [ix for ix in whole if screen(t[ix])]
    marks,rows = m['references'](path,True)
    match = m['align'](t,marks)
    truth = {i:frozenset(match[j] for j in v) for i,v in enumerate(rows)
             if v<=match.keys()}
    c.update(rows=len(rows),marks=len(marks),matched=len(match),complete=len(truth))
    recovered = {'complete':set(truth)}
    for label,seq in [('level',whole),('screen',gated)]:
        sets = set(map(frozenset,seq))
        ids = {i for i,v in truth.items() if v in sets}
        owner = {j:k for k,ix in enumerate(seq) for j in ix}
        assert ids=={i for i,v in truth.items() if v<=owner.keys()
                     and len({owner[j] for j in v})==1 and
                     len(seq[owner[next(iter(v))]])==len(v)}
        recovered[label] = ids
        c[label+'_outputs'] = len(sets)
        c[label+'_hits'] = len(sets.intersection(truth.values()))
        c[label+'_rows'] = len(ids)
    return c,recovered


totals = defaultdict(Counter)
for date,files in m['inventory']('S04'):
    x,fs = m['sf'].read(files['.flac'])
    assert fs==60000 and x.ndim==1 and m['sf'].info(files['.flac']).subtype=='PCM_16'
    for arm in ('original','trim','line'):
        if arm!='trim':
            pad = {'padtype':'line'} if arm=='line' else {}
            y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5,**pad))
            raw = m['detect'](y,24,960)
        counts,ids = evaluate(y,raw,arm=='trim',files['.xls'])
        if arm=='original':
            baseline = ids
        for key,hit in ids.items():
            counts[key+'_gain'] = len(hit-baseline[key])
            counts[key+'_lost'] = len(baseline[key]-hit)
        for group in ('all',date):
            totals[group,arm].update(counts)
    del x,y

for label,expected in [('May20',(849,83,120,58)),('May23',(375,54,47,30))]:
    c = totals[label,'original']
    assert tuple(c[k] for k in ('level_outputs','level_rows','screen_outputs','screen_rows'))==expected
out = [dict(date=date,arm=arm,**counts) for (date,arm),counts in totals.items()]
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
