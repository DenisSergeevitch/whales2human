"""Verify time coverage by sweeping click-free spans and matching by dense distances."""
import numpy as np
import hashlib
import sys
from bisect import bisect_right
from fractions import Fraction
from math import isfinite
from pathlib import Path
from statistics import mean,median
from typing import NamedTuple
S = 10**9
PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
PAIRS = {
    'sw14_119': ('ab',187017),
    'sw15_078': ('bc',124262),
    'sw15_090': ('ab',144972),
    'sw15_061': ('bc',383384),
    'sw18_140': ('ab',209346),
    'sw19_241': ('ab',423011),
    'sw21_215': ('ab',1357005),
}
REFERENCE = tuple(PAIRS)[:3]
TEST = tuple(PAIRS)[3:]
BEFORE,AFTER,PREV = 62,95,5


class Trial(NamedTuple):
    tag: str
    q: int
    cue: bool
    key: int
    outcome: tuple
    features: tuple


def load(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda:f.read(2**20),b''):
            h.update(chunk)
        assert h.hexdigest()==PIN
    used = {d+k:{} for d,(seq,lag) in PAIRS.items() for k in seq}
    with path.open() as f:
        next(f)
        for row in f:
            key,sec,name,z = row.split()
            tag = name.strip('"')
            if tag in used:
                ns = round(Fraction(sec)*S)
                used[tag].setdefault(ns,(int(key.strip('"')),float(z) if z !='NA' else float('nan')))
    result = {}
    for tag,rec in used.items():
        times = sorted(rec)
        result[tag] = times,[rec[t][1] for t in times],[rec[t][0] for t in times]
    return result


def runs(times,gaps,limit,lead):
    ticks = {}
    k = 0
    for j in range(1,len(times)-1):
        k = k+1 if 200000000<=times[j]-times[j-1]<=1500000000 else 0
        if k < gaps:
            continue
        a = times[j]
        for t in range(a+(-a)%(5*S),min(times[j+1],a+limit),5*S):
            ticks[t-lead] = j
    return ticks


def segment(t,u,n):
    return t[bisect_right(t,u-n*S):bisect_right(t,u)]


def exclude(a,b,q,strict):
    x,y = segment(a,q,20),segment(b,q,20)
    diff = sorted(xi-yi for xi in x for yi in y if abs(xi-yi)<=3*S)
    threshold = max(3 if strict else 4,
                    (min(len(x),len(y))+(9 if strict else 4))//(10 if strict else 5))
    return any(r-l <= 4000000 for l,r in zip(diff,diff[threshold-1:]))


def grid(data,day,shift,strict=False):
    ab,cs = PAIRS[day]
    u,v = day+ab[0],day+ab[1]
    local = {u:data[u],v:([x+cs*10000000+shift*S for x in data[v][0]],*data[v][1:])}
    result = []
    for a,b in [(v,u),(u,v)]:
        A,za,ka = local[a]
        B,zb,kb = local[b]
        ea = runs(A,5,7*S,0)
        eb = runs(B,PREV,1500000000,5*S)
        for q in sorted(ea.keys() & eb.keys()):
            if q-BEFORE*S<max(A[0],B[0]) or q+AFTER*S>min(A[-1],B[-1]):
                continue
            i,j = ea[q],eb[q]
            if not all(map(isfinite,(za[i],za[i-5],zb[j],zb[j-PREV]))):
                continue
            if exclude(A,B,q,strict):
                continue
            r = observation(local,a,b,q,i,j)
            result.append(r)
    return result


def partition(times,end):
    start = end-60*S
    before = bisect_right(times,start)-1
    cursor = max(start,times[before]+2*S)
    widths = []
    i = before+1
    while times[i]<=end:
        if times[i]>cursor:
            widths.append(times[i]-cursor)
        cursor = times[i]+2*S
        i += 1
    if end>cursor:
        widths.append(end-cursor)
    if not widths:
        return (0,0,0.)
    return (sum(widths),min(6,len(widths)),max(widths)/sum(widths))


def observation(data,a,b,q,i,j):
    t = q+5000000000
    A,za,ka = data[a]
    B,zb,kb = data[b]
    features = []
    for times,z,end,last in [(B,zb,t,j),(A,za,q,i)]:
        w,k,h = partition(times,end)
        length = len(segment(times,end,60))
        gaps = [times[r]-times[r-1] for r in range(last-4,last+1)]
        features.extend([w/60000000000,k/6,h,length/100,median(gaps)/S,
                         z[last]/500,(z[last]-z[last-5])/20])
        if times is B:
            features.append((t-times[last])/1500000000)
    actual = partition(B,t+60*S)
    return Trial(b,q//S,q-A[i]>=2000000000,kb[j],actual,tuple(features))


def nearest(test,library,n):
    from scipy.spatial.distance import cdist
    X = np.asarray([r.features[:n] for r in test])
    Z = np.asarray([r.features[:n] for r in library])
    indices = []
    for start in range(0,len(test),120):
        dist = cdist(X[start:start+120],Z,metric='cityblock')
        cutoff = np.partition(dist,14,axis=1)[:,14]
        for row,limit in zip(dist,cutoff):
            idx = np.flatnonzero(row<=limit)
            indices.append(idx[np.argsort(row[idx],kind='stable')[:15]])
    return indices


def predict(rows,training):
    selected = {}
    for n in (8,15):
        selected[n] = {d:nearest(rows,samples,n) for d,samples in training.items()}

    def center(v):
        return [sum(k for w,k,h in v)/(6*len(v)),sum(h for w,k,h in v)/len(v)]
    def shift(v,amount):
        return [min(1,max(0,v[0]-amount)),min(1,max(0,v[1]+amount))]
    out = []
    for i,r in enumerate(rows):
        def examples(n):
            picks = [(d,j) for d,ix in selected[n].items() for j in ix[i]]
            return [training[d][j].outcome for d,j in sorted(picks)]
        others = examples(15)
        W,K,H = r.outcome
        shared = center(others)
        adjusted = center(sorted(others,key=lambda v:abs(v[0]-W))[:10])
        eps = int(r.cue)/20
        forecasts = [shift(shared,eps),shared,center(examples(8)),shift(shared,-eps),
                     shift(adjusted,eps),adjusted]
        errors = [[(x-K/6)**2,(y-H)**2] for x,y in forecasts]
        out.append((r,forecasts,errors))
    return out


def fmt(v):
    return ' '.join(f'{c:.8f}' for c in v)


def display(mode,by_day):
    metrics = {}
    for day,records in by_day.items():
        warnings = [v for v in records if v[0].cue]
        groups = {'warn':warnings,'all':records}
        if mode=='base':
            spaced = []
            last = {}
            for v in warnings:
                r = v[0]
                if r.q-last.get(r.tag,-1000)>=60:
                    last[r.tag] = r.q
                    spaced.append(v)
            groups['spaced'] = spaced
        for name,items in groups.items():
            n = len(items)
            counts = [sum(v[0].outcome[1]==k for v in items) for k in range(7)]
            print('n',mode,day,name,n,*counts)
            lost = np.asarray([v[2] for v in items]).mean(axis=0)
            joint = lost.sum(axis=1)
            print('loss',mode,day,name,fmt(joint),fmt([joint[1]-joint[0],joint[5]-joint[4]]))
            print('components',mode,day,name,fmt(lost[:2].ravel()))
            metrics.setdefault(name,{})[day] = joint
        if '--cases' in sys.argv:
            for r,p,e in records:
                w,k,h = r.outcome
                print('case',mode,r.tag,r.q,r.key,int(r.cue),w,k,fmt([h]),
                      *(fmt(v) for v in p),fmt(np.asarray(e).sum(axis=1)))
    for name,vals in metrics.items():
        for omit in ['none',*TEST]:
            joint = np.mean([v for k,v in vals.items() if k!=omit],axis=0)
            print('panel',mode,name,omit,fmt(joint),
                  fmt([joint[1]-joint[0],joint[2]-joint[0],joint[3]-joint[0],joint[5]-joint[4]]))


def run(path):
    data = load(path)
    for mode,shift in [('base',0),('minus',-1),('plus',1)]:
        training = {day:grid(data,day,shift) for day in REFERENCE}
        for day,rows in training.items():
            print('train',mode,day,len(rows),sum(r.cue for r in rows))
        display(mode,{d:predict(grid(data,d,shift),training) for d in TEST})


if __name__ == '__main__':
    run(Path(sys.argv[1]))
