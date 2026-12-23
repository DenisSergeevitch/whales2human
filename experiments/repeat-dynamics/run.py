"""Forecast from the marked end of a wearer call."""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from runpy import run_path
from statistics import median, fmean
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
tag = run_path(str(exp/'onset-order/score.py'))
audit = run_path(str(exp/'half-second/sections.py'))
roles = root/'roles.csv'
data = tag['read'](roles,tag['DEV'],collapse_zeros=True,retagged=True)
meta = audit['rows'](roles,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = audit['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
keys = audit['crosswalk'](meta,original)
for i,event in data.pop('sw061b00').items():
    data.setdefault('sw061b00_'+keys[i],{})[i] = event
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]
S = tag['MS']*1000
from math import log
from typing import NamedTuple


class Call(NamedTuple):
    s: int
    t: int
    i: int
    role: int
    k: str
    n: int
    pace: float
    z: np.ndarray
    ok: bool


def call(i,a,x,field):
    g = np.diff(x)/S
    z = np.log(g)
    return Call(x[0],x[-1],i,a,meta[i][field],len(x),log(g.mean()),z-z.mean(),min(g)>=.01)


def slope(y):
    x = np.arange(len(y))-(len(y)-1)/2
    return (x@y)/(x@x)


def dist(a,b):
    return np.sqrt(np.mean((a.z-b.z)**2))


def collect(h,field):
    runs,tests = [],[]
    for rec,block in sorted(data.items()):
        d = rec[2:6]
        wear,other = [],[]
        for i,(a,x) in block.items():
            (wear if a==1 else other).append(call(i,a,x,field))
        wear.sort(key=lambda c:(c.s,c.i))
        run = []
        for j,b in enumerate(wear):
            if not b.ok:
                run = []
                continue
            wait = (b.s-wear[j-1].t)/S if j else 0
            if not run or not 0<wait<=h or (run[-1].k,run[-1].n)!=(b.k,b.n):
                run = []
            run.append(b)
            c = wear[j+1] if j+1<len(wear) else None
            eligible = c and c.ok and 0<c.s-b.t<=h*S
            p = [a.pace for a in run]
            if len(run)>=3 and (not eligible or (c.k,c.n)!=(b.k,b.n)):
                cadence = np.diff([a.s for a in run])/S
                runs.append((d,b.k,run[0].i,b.i,len(run),slope(p),p[-1]-p[0],
                             int(all(np.diff(p)<0)),slope(np.log(cadence))))
            if not eligible:
                continue
            base = [b.n,b.pace,len(run),wait if len(run)>1 else 0,
                    sum(0<=b.t-o.s<=8*S for o in other)]
            extras = {}
            if len(run)>=3:
                last = dist(b,run[-2])
                extras['drift'] = [slope(p),p[-1]-p[0],dist(b,run[0])]
                extras['noise'] = [last,last-dist(run[-2],run[-3])]
            cue = max((o for o in other if 0<=b.t-o.t<=8*S),key=lambda o:(o.t,o.i),default=None)
            prev = None
            if cue and cue.ok:
                prev = max((o for o in other if o.role==cue.role and o.s<cue.s),
                           key=lambda o:(o.s,o.i),default=None)
            if prev and prev.ok and 0<cue.s-prev.t<=8*S:
                extras['other'] = [(b.t-cue.t)/S,(cue.s-prev.t)/S,prev.k,
                                   int(cue.k!=prev.k),abs(cue.pace-prev.pace),prev.i,cue.i]
            tests.append((d,b.k,b.i,c.i,base,extras,int(c.k!=b.k)))
    return runs,tests


def matrices(rows,key):
    d,k,i,j,b,e,y = map(np.array,zip(*rows))
    base = np.column_stack([b,k[:,None]==np.unique(k)])
    if key in ('noise','drift'):
        return d,y,base,np.array([r[key] for r in e])
    q = [r['other'] for r in e]
    hist = np.array([r[2] for r in q])
    base = np.column_stack([base,[r[:2] for r in q],hist[:,None]==np.unique(hist)])
    return d,y,base,np.array([r[3:5] for r in q])


def fit(d,y,x,a,group=False):
    fold = np.where(d=='085a','078a',d) if group else d
    pred = np.zeros((len(y),2))
    for f in sorted(set(fold)):
        m = fold!=f
        if not any(m):
            return np.array([[np.nan,np.nan]])
        for j,v in enumerate((x,np.column_stack([x,a]))):
            sd = v[m].std(0)
            z = (v-v[m].mean(0))/np.where(sd>1e-9,sd,1)
            mu = y[m].mean()
            u = z[m]
            w = np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(y[m]-mu))
            pred[~m,j] = np.clip(mu+z[~m]@w,0,1)
    return np.array([((pred[d==f]-y[d==f,None])**2).mean(0) for f in sorted(set(d))])


def score(key,rows,detail):
    if not rows:
        return
    d,y,x,a = matrices(rows,key)
    days = sorted(set(d))
    loss = fit(d,y,x,a)
    paired = sum(len(set(y[d==f]))==2 for f in days)
    print('score',key,len(d),y.sum(),len(days),paired,*loss.mean(0),sum(u>v for u,v in loss))
    if not detail:
        return
    for f,r in zip(days,loss):
        print('day',key,f,sum(d==f),sum(y[d==f]),*r)
    print('group',key,*fit(d,y,x,a,True).mean(0))
    for day in days:
        m = d!=day
        u,v = fit(d[m],y[m],x[m],a[m]).mean(0)
        print('drop',key,day,u-v)
    if key=='noise':
        by = defaultdict(lambda:[[],[]])
        for r in rows:
            by[r[:2]][r[-1]].append(r[5]['noise'][1])
        dif = defaultdict(list)
        for (day,k),(u,v) in by.items():
            if u and v:
                dif[day].append(fmean(v)-fmean(u))
        print('paired',[(k,len(v),round(fmean(v),5)) for k,v in sorted(dif.items())])
        print('noise',[(sum(y==j),a[y==j].mean(0)) for j in (0,1)])
    if key.startswith('other'):
        print('other',key,[(sum(a[:,0]==j),y[a[:,0]==j].sum()) for j in (0,1)])


def analyze(h=8,field='guy_coda_type',detail=False):
    print('panel',h,field)
    runs,rows = collect(h,field)
    if detail:
        for r in runs:
            print('run',*r)
        for d,k,i,j,b,e,y in rows:
            print('trial',d,k,i,j,y,*b,*e.get('drift',[]),*e.get('noise',[]),'cue',*e.get('other',[]))
    for col in [5,8]:
        by = defaultdict(list)
        for r in runs:
            by[r[0]].append(r[col])
        med = {d:median(v) for d,v in sorted(by.items())}
        print('trend',col,len(runs),sum(r[col]<0 for r in runs),np.expm1(fmean(med.values())),sum(v<0 for v in med.values()),len(med))
        if detail:
            print('med',col,med)
    print('ends',sum(r[6]<0 for r in runs),sum(r[7] for r in runs))
    main = [r for r in rows if 'drift' in r[5]]
    for key in ('drift','noise'):
        score(key,main,detail)
    for key,pool in [('other',main),('otherAll',rows)]:
        subset = [r for r in pool if 'other' in r[5]]
        score(key,subset,detail)
        score(key+'Same',[r for r in subset if not r[5]['other'][3]],False)


analyze(detail=True)
analyze(5)
analyze(12)
analyze(field='decision_tree_coda_type')
