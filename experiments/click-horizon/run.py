"""Replay from a directory with DominicaCodas.csv and roles.csv."""
import sys
from pathlib import Path
from runpy import run_path
from collections import Counter
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
cat = run_path(str(exp/'caller-by-type/run.py'))
tag = run_path(str(exp/'onset-order/score.py'))
_, old, _ = cat['read'](root/'DominicaCodas.csv')
calls = []
for k in (7,8,9):
    rows = old[f'{k}i', k]
    calls.extend(c for c in rows if c.name in cat['roster'](rows))
assert len(calls) == 94


def weights(d,w):
    n = Counter(zip(w,d))
    m = Counter(i for i,j in n)
    return np.array([1/(len(m)*m[i]*n[i,j]) for i,j in zip(w,d)])


def forecast(first,method,drop=None,detail=False):
    rows = [c for c in calls if len(c.gaps)+1 >= first and c.day != drop]
    d,w,y = (np.array(z) for z in zip(*[(c.day,c.name,len(c.gaps)+1) for c in rows]))
    x = np.log([c.gaps[:first-1] for c in rows])
    ds = []
    for k in range(first,10):
        ix = y==k
        if method=='near':
            a = (x[:,None]-x[ix])**2
            a[d[:,None]==d[ix]] = np.inf
            ds.append(np.sqrt(a.cumsum(2).min(1)))
        else:
            refs = []
            for day,name in zip(d,w):
                train = ix & (d!=day)
                if method=='new':
                    train &= w!=name
                refs.append(weights(d[train],w[train])@x[train])
            a = (x-refs)**2
            ds.append(np.sqrt(a if method=='last' else a.cumsum(1)))
    a = np.stack(ds,1)
    p = (a<=a.min(1,keepdims=True)+1e-10).astype(float)
    p /= p.sum(1,keepdims=True)
    score = []
    for k in range(first,10):
        ix = y==k
        score.append(weights(d[ix],w[ix])@p[ix,k-first])
    if detail:
        for i,c in enumerate(rows):
            print('call',first,c.line,y[i],*(p[i].argmax(0)+first))
    return np.array([np.mean(score,0),score[8-first],p[y==8,8-first].sum(0),
                     p[y!=8,8-first].sum(0)])


np.set_printoptions(precision=4,linewidth=140)
for first in (7,8):
    for method in ('mean','near','new','last'):
        print(first,method,forecast(first,method,detail=method=='mean'))
    for method in ('mean','near'):
        z = np.array([forecast(first,method,d)[0] for d in sorted({c.day for c in calls})])
        delta = z-z[:,2:3]
        print('deletion',first,method,delta.min(0),delta.max(0))

data = tag['read'](root/'roles.csv',tag['DEV'],retagged=True,collapse_zeros=True)
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]


def joining(shift,exact):
    rows = []
    for rec,block in data.items():
        others = [(x[0]+shift*tag['MS'],x[-1]+shift*tag['MS']) for a,x in block.values() if a!=1]
        for i,(a,x) in block.items():
            if a!=1 or len(x)<7 or (exact and len(x)>9):
                continue
            before = sum(x[0]-2000*tag['MS']<=s<x[0] for s,t in others)
            busy = any(s<=x[0]<=t for s,t in others)
            joined = any(x[0]<s<x[6] for s,t in others)
            rows.append((rec[2:6],i,len(x),[*np.log(np.diff(x[:7])),before,busy,joined]))
    day,line,n,x = map(np.array,zip(*rows))
    y = (n==8 if exact else n>=8).astype(float)
    join = x[:,-1].astype(bool)
    losses = []
    for date in sorted(set(day)):
        mask = day==date
        tr = x[~mask]
        sd = tr.std(0)
        z = (x-tr.mean(0))/np.where(sd==0,1,sd)
        mu = y[~mask].mean()
        pred = []
        for b in (z[:,:-1],z):
            t = b[~mask]
            coef = np.linalg.solve(t.T@t+10*np.eye(t.shape[1]),t.T@(y[~mask]-mu))
            pred.append(np.clip(mu+b[mask]@coef,0,1))
        losses.append(((pred-y[mask])**2).mean(1))
        if not shift:
            print('date',exact,date,mask.sum(),join[mask].sum(),losses[-1])
            for r in zip(line[mask],n[mask],join[mask],*pred):
                print('trial',exact,*r)
    print('join',shift,exact,[(sum(j),int(y[j].sum())) for j in (join,~join)],
          np.mean(losses,0),sum(a>b for a,b in losses))


for shift in (0,-2,2):
    for exact in (False,True):
        joining(shift,exact)
