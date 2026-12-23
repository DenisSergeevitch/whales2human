"""Read pinned S19A and forecast marked events on held-out days."""
import csv
import sys
from collections import Counter, defaultdict
from math import log
from pathlib import Path
from runpy import run_path
from statistics import median
import numpy as np

src = Path(sys.argv[1])
tag = run_path(str(Path(__file__).resolve().parents[1]/'onset-order/score.py'))
M = tag['MS']
S = 1000*M
data = tag['read'](src,tag['DEV'],collapse_zeros=True,retagged=True)
with src.open(encoding='utf-8-sig') as stream:
    kinds = {i:r['guy_coda_type'] for i,r in enumerate(csv.DictReader(stream),2)}
for rec in ['sw061b002_14375','sw085a001_1109','sw085a002_9376']:
    del data[rec]
lengths, types = defaultdict(list), defaultdict(list)
print('kept',sum(map(len,data.values())),len(data))
for rec,block in data.items():
    for i,(role,x) in block.items():
        if role==1 and len(x)>=4:
            a,b,c = np.diff(x)[-3:]
            row = (rec[2:6],log(c/b),log(b/a))
            lengths[len(x)].append(row)
            types[len(x),kinds[i]].append(row)
            print('end',i,len(x),int(c>b))
for group in (lengths,types):
    for key,rows in sorted(group.items()):
        days = set(d for d,r,q in rows)
        wins = sum(median(r for d,r,q in rows if d==day)>median(q for d,r,q in rows if d==day) for day in days)
        print('slow',key,len(rows),sum(r>0 for d,r,q in rows),round(np.expm1(median(r for d,r,q in rows))*100,2),wins,len(days))


def sample(pause=0,shift=0,full=False,delay=0):
    for rec,block in sorted(data.items()):
        others = [(x[0]+shift*M,x[-1]+shift*M) for a,x in block.values() if a!=1]
        for i,(a,x) in block.items():
            if a!=1 or len(x)<3:
                continue
            s,t = x[0],x[-1] if pause else x[2]
            prior = [s-u for u,v in others if 0<s-u<=8*S]
            during = sum(s<=u<=t for u,v in others)
            if pause:
                starts = [z[0] for j,(b,z) in block.items() if i!=j]
                if not prior or not any(u>t+pause*S for u in starts):
                    continue
                if any(z[0]<=t<=z[-1] for j,(b,z) in block.items() if i!=j):
                    continue
                y = not any(t<u<=t+pause*S for u in starts)
            else:
                if any(u<=t and v>=s for u,v in others) or (full and x[-1]<=t+100*M):
                    continue
                y = any(t+delay*M<u<=t+100*M and u<x[-1] for u,v in others)
            n = len(x) if pause else 3
            own = sum(b==1 and 0<s-z[0]<=8*S for b,z in block.values())
            base = [log((t-s)/(n-1)),log(t-s),n,len(prior),own,min(prior,default=8*S)/S,during]
            change = log((t-x[n-2])/(x[n-2]-x[n-3]))
            yield rec[2:6],i,base,kinds[i] if pause else '',change,int(y)


def score(label,rows,detail=False,omit=None):
    days,ids,base,kind,r,y = map(np.array,zip(*(q for q in rows if q[0]!=omit)))
    x = np.column_stack([base,kind[:,None]==np.unique(kind),r])
    losses = []
    for d in sorted(set(days)):
        test = days==d
        tr = x[~test]
        scale = tr.std(0)
        z = (x-tr.mean(0))/np.where(scale>1e-9,scale,1)
        mu = y[~test].mean()
        pred = []
        for v in (z[:,:-1],z):
            u = v[~test]
            beta = np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(y[~test]-mu))
            pred.append(np.clip(mu+v[test]@beta,0,1))
        loss = ((pred-y[test])**2).mean(1)
        losses.append([*loss,loss[0]>loss[1],beta[-1]>0])
        if detail:
            print('day',label,d,test.sum(),y[test].sum(),*loss,beta[-1])
            for q in zip(ids[test],y[test],r[test],*pred):
                print('trial',label,*q)
    a,b,w,p = np.sum(losses,axis=0)
    h = len(losses)
    if omit is None:
        print('score',label,len(y),y.sum(),len(set(days[y>0])),h,a/h,b/h,w,p,
              [(int(m.sum()),int(y[m].sum())) for m in (r>0,r<=0)])
    return (a-b)/h


for label,params in [('early',{}),('full',dict(full=True)),('delay',dict(delay=50)),
                     ('minus',dict(shift=-2)),('plus',dict(shift=2)),
                     ('pause',dict(pause=5)),('short',dict(pause=3)),('long',dict(pause=8))]:
    rows = list(sample(**params))
    score(label,rows,label in ('early','pause'))
    print('delete',label,[round(float(score(label,rows,omit=d)),6) for d in sorted(set(q[0] for q in rows))])
