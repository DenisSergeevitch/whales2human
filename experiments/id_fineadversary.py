"""Exhaustive shared-clip sensitivity of calibrated unmixed offers."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from itertools import product
from math import prod
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-fineadversary-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)



inputs = Path(sys.argv[1])


def study(key,name,digest):
    root = inputs if key in ('audioscreen','audiolink') else here
    return read(root/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
lagrows = study('audioguardfineties','lags','5c8ffad297801a02ab68f41be8ec8f4ac65679383f2db0ab717e1d681059e546')
for r in lagrows:
    r['chosen'] = int(r['chosen'])
    r['fine'] = float(r['fine'])
base = {r['clip']:r for r in lagrows if r['chosen']}
alternatives = [r for r in lagrows if not r['chosen']]
assert len(alternatives)==81 and len(base)==231

history = []
for r in source:
    q,a,b = t = (r['query'],r['same'],r['rival'])
    if set(t)<=clean and r['mixed']=='0':
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        history.append(t)
assert len(history)==109

tests = {}
groups = {}
for r in slots:
    if r['panel']!='unmixed' or not int(r['available']):
        continue
    q = r['clip']
    a,b = r['pair'].split()
    key = day[q],block[a],block[b]
    assert day[a]==day[b]<day[q]
    daily = defaultdict(list)
    for t in history:
        if day[t[0]]<day[q] and not {block[i] for i in t}.intersection(key[1:]):
            daily[day[t[0]]].append(t)
    assert len(daily)>=2 and ' '.join(sorted(daily))==r['history']
    assert sum(map(len,daily.values()))==int(r['trials'])
    groups[key] = daily
    tests[q,a,b] = key
assert len(tests)==34

past = {t for g in groups.values() for series in g.values() for t in series}
active = sorted({i for t in [*past,*tests] for i in t},key=int)
opts = {i:defaultdict(list) for i in active}
for r in lagrows:
    if r['clip'] in opts:
        opts[r['clip']][r['fine']].append(r['set_row'])
variable = [i for i in active if len(opts[i])>1]
print(len(past),len(groups),len(active),variable,Counter(map(len,opts.values())))

# Product over clips, shared across slots and calibration histories.
grid = list(product(*(opts[i] for i in variable)))
index = {v:j for j,v in enumerate(grid)}
z = {i:np.full(len(grid),base[i]['fine']) for i in active}
z.update(zip(variable,np.array(grid).T))
weight = np.array([prod(len(opts[i][z[i][j]]) for i in active) for j in range(len(grid))])
assert weight.sum()==prod(sum(map(len,v.values())) for v in opts.values())
changes = sum(z[i]!=base[i]['fine'] for i in active)
dist = {(q,a,b):np.minimum(abs(z[q]-z[a]),abs(z[q]-z[b])) for q,a,b in past}
limits = {key:np.median([np.median([dist[t] for t in ts],axis=0)
                         for ts in g.values()],axis=0) for key,g in groups.items()}
offers = {}
tab = []
bounds = study('audioguardfinebound','unmixed-slots','c4196b1e2b50a65031b5f83ae889a3c010e3d2c8c58de3888b60d8b0b11ec624')
for (q,a,b),key in tests.items():
    left,right = abs(z[q]-z[a]),abs(z[q]-z[b])
    pred = np.where((left==right)|(np.minimum(left,right)>limits[key]),'0',
                    np.where(left<right,name[a],name[b]))
    offers[q,a,b] = pred
    ref, = [r for r in bounds if r['clip']==q and r['pair']==f'{a} {b}']
    assert set(pred)<=set(ref['options'].split())
    assert (name[q] in (name[a],name[b]))==(ref['role']=='query')
    tab.append(dict(day=day[q],clip=q,pair=ref['pair'],role=ref['role'],
                    attained=' '.join(sorted(set(pred))),hit=int(weight[pred==name[q]].sum()),
                    error=int(weight[(pred!='0')&(pred!=name[q])].sum()),hold=int(weight[pred=='0'].sum())))
write('slots',tab)


def replay(j,rows=None):
    """Scalar recomputation without cached calibration groups."""
    x = {i:float(z[i][j]) for i in active}
    for (q,a,b),pred in offers.items():
        by_date = defaultdict(list)
        for u,v,w in history:
            if day[u]<day[q] and {block[a],block[b]}.isdisjoint((block[u],block[v],block[w])):
                by_date[day[u]].append(min(abs(x[u]-x[v]),abs(x[u]-x[w])))
        cutoff = median(median(g) for g in by_date.values())
        d,e = abs(x[q]-x[a]),abs(x[q]-x[b])
        winner = '' if d==e else name[a if d<e else b]
        issue = winner if min(d,e)<=cutoff else ''
        assert pred[j]==(issue or '0')
        if rows is not None:
            r = rows[q,a,b]
            assert cutoff==float(r['limit']) and min(d,e)==float(r['distance'])
            assert winner==r['winner'] and issue==r['offer']


choices = study('finepolicy','choices','ad31efd405af308bbbc65b63c81f6cd24323236b542433dad7525e5543397ef3')
prior = study('finepolicy','slots','3980a63a9b7b9465bd0af6d5c5312922b1e14f8163886ffadd0b5f6a9a9e0ffe')
for policy in sorted({r['policy'] for r in choices}):
    x = {r['clip']:float(r['fine']) for r in choices if r['policy']==policy}
    rows = {(r['clip'],*r['pair'].split()):r for r in prior
            if r['panel']=='unmixed' and r['policy']==policy}
    assert rows.keys()==tests.keys()
    replay(index[tuple(x[i] for i in variable)],rows)

hits = sum(p==name[q] for (q,a,b),p in offers.items())
wrong = sum((p!='0')&(p!=name[q]) for (q,a,b),p in offers.items() if name[q] in (name[a],name[b]))
outs = sum(p!='0' for (q,a,b),p in offers.items() if name[q] not in (name[a],name[b]))
summary = []
for h,w,o in sorted(set(zip(hits,wrong,outs))):
    ids = np.flatnonzero((hits==h)&(wrong==w)&(outs==o))
    j = min(ids,key=lambda k:changes[k])
    replay(j)
    edits = ' '.join(f'{i}={opts[i][z[i][j]][0]}' for i in variable if z[i][j]!=base[i]['fine'])
    summary.append(dict(hit=h,wrong=w,outsider=o,hold=len(tests)-h-w-o,lag_vectors=len(ids),
                        set_vectors=int(weight[ids].sum()),min_edits=changes[j],clip_to_set_row=edits))
assert sum(r['set_vectors'] for r in summary)==weight.sum()
write('joint',summary)
print(len(grid),weight.sum(),len(set(zip(*offers.values()))))

# Distinguish shared changes from marginal slot possibilities.
patterns = Counter()
for j in range(len(grid)):
    errors = tuple(f'{q}/{a}/{b}' for (q,a,b),p in offers.items() if p[j] not in ('0',name[q]))
    patterns[errors] += int(weight[j])
assert sum(patterns.values())==weight.sum()
write('patterns',[dict(errors=len(k),query_ref_ref=' '.join(k),set_vectors=v)
                  for k,v in sorted(patterns.items(),key=lambda kv:(len(kv[0]),kv[0]))])
