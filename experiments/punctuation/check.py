"""Decimal reconstruction, augmented least squares and Pacific contrast."""
import csv
import sys
import hashlib
from pathlib import Path
from decimal import Decimal as D
from collections import Counter,defaultdict
from statistics import fmean,median
from math import log
import numpy as np

roles,pacific,out = map(Path,sys.argv[1:])
assert hashlib.sha256(pacific.read_bytes()).hexdigest()=='96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
blocks = defaultdict(list)
groups = defaultdict(list)
ends = {}
with roles.open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        s = D(r['TsTo']).quantize(D('.0000001'))
        g = [D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks'])))]
        g = [v for v in g if v]
        wear = int(r['Whale'])==1
        blocks[rec].append((s,s+sum(g),wear,i,g,r['guy_coda_type']))
        if len(g)>=3:
            if wear:
                ends[i] = (len(g)+1,int(g[-1]>g[-2]))
                if min(g)<D('.01'):
                    print('tiny',i,len(g)+1,min(g))
            groups['wear' if wear else 'others'].append((rec[2:6],g))
with pacific.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        n = int(r['nclicks'])
        if 4<=n<=31:
            g = [D(r[f'ICI{j}']) for j in range(1,n)]
            if min(g)>0:
                groups['Pacific'].append((r['date'],g))
for label,rows in groups.items():
    for floor in [0,D('.01')]:
        for k in [4,5,6,7,8,9,10,'6+']:
            days = defaultdict(list)
            for d,g in rows:
                if min(g)>=floor and (len(g)>=5 if k=='6+' else len(g)==k-1):
                    days[d].append(int(g[-1]>g[-2]))
            a = sum(days.values(),[])
            if a:
                print(label,floor,k,len(a),sum(a),round(fmean(a),4),len(days))
            if k==5:
                five = days
        diff = [fmean(days[d])-fmean(five[d]) for d in days.keys() & five.keys()]
        print('paired',label,floor,len(diff),sum(v>0 for v in diff),fmean(diff),median(diff))
lines = [s.split() for s in out.read_text().splitlines()]
assert ends=={int(t[1]):tuple(map(int,t[2:])) for t in lines if t[0]=='end'}
late = Counter()
for label in ['early','pause']:
    rows = {}
    for rec,events in blocks.items():
        for s,e,wear,i,g,kind in events:
            if not wear or len(g)<2:
                continue
            rest = [(u,v,b) for u,v,b,j,_,_ in events if i!=j]
            oth = [(u,v) for u,v,b in rest if not b]
            if label=='early':
                p = e-g[-1]
                if len(g)>=3 and g[-1]>D('.05') and all(v<s or u>p for u,v in oth):
                    late[g[-2]>g[-3],any(0<u-p<=D('.05') for u,v in oth)]+=1
                gaps = g[:2]
                t = s+sum(gaps)
                if not all(v<s or u>t for u,v in oth):
                    continue
                y = any(0<u-t<=D('.1') and u<e for u,v in oth)
                kind = ''
            else:
                gaps = g
                t = e
                if not any(0<s-u<=8 for u,v in oth) or max((u for u,v,b in rest),default=e)<=e+5:
                    continue
                if any(u<=e<=v for u,v,b in rest):
                    continue
                y = min(u-e for u,v,b in rest if u>e)>5
            prior = [s-u for u,v in oth if 0<s-u<=8]
            x = [log((t-s)/len(gaps)),log(t-s),len(gaps)+1,len(prior),
                 sum(b and 0<s-u<=8 for u,v,b in rest),float(min(prior,default=8)),
                 sum(s<=u<=t for u,v in oth)]
            rows[i] = (rec[2:6],x,kind,log(gaps[-1]/gaps[-2]),int(y))
    ref = {int(t[2]):list(map(float,t[3:])) for t in lines if t[:2]==['trial',label]}
    assert rows.keys()==ref.keys()
    d,x,k,r,y = map(np.array,zip(*rows.values()))
    mat = np.column_stack([x,k[:,None]==np.unique(k),r])
    expected = np.array([ref[i] for i in rows])
    np.testing.assert_allclose(expected[:,:2],np.column_stack([y,r]),atol=1e-10)
    for day in set(d):
        train = d!=day
        z = mat-mat[train].mean(0)
        sd = z[train].std(0)
        z /= np.where(sd<1e-9,1,sd)
        for j,b in enumerate([z[:,:-1],z]):
            a = np.column_stack([np.ones(len(b)),b])
            penalty = np.sqrt(10)*np.eye(a.shape[1])[1:]
            fit = np.linalg.lstsq(np.vstack([a[train],penalty]),np.r_[y[train],np.zeros(len(penalty))],rcond=None)[0]
            np.testing.assert_allclose(np.clip(a[~train]@fit,0,1),expected[~train,2+j],atol=1e-9)
    print('verified',label,len(y),sum(y))
print('penultimate',late)

for keys in [('date',),('loc','date'),('loc','date','clan_name')]:
    strata = defaultdict(lambda:[[],[]])
    with pacific.open(encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            if len(row["date"])!=10 or row["date"][:4]!=row["year"]:
                continue
            n = int(row['nclicks'])
            if 5<=n<=31:
                g = [D(row[f'ICI{j}']) for j in range(1,n)]
                if min(g)>0:
                    strata[tuple(row[k] for k in keys)][int(n>5)].append(int(g[-1]>g[-2]))
    for minimum in (1,5,10):
        pairs = [(fmean(b)-fmean(a),min(len(a),len(b))) for a,b in strata.values() if min(len(a),len(b))>=minimum]
        diff,weight = zip(*pairs)
        print('strata',keys,minimum,len(pairs),sum(v>0 for v in diff),sum(v==0 for v in diff),
              round(fmean(diff),4),round(float(np.average(diff,weights=weight)),4))
print('dates',sorted({d for d,g in groups['Pacific'] if len(d)!=10})[:8])
