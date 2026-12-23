"""Triadic timing comparisons with one view per date."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean
from math import comb, log, prod
from typing import NamedTuple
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


def analyze(third=3,width=8,offset=0,both=False,details=False,omit=None):
    tr = {1,2,3}
    pooled = defaultdict(list)
    binscore = []
    counts = Counter()
    for rec,block in sorted(data.items()):
        day = rec[2:6]
        if day==omit or not tr.issubset({a for a,x in block.values()}):
            continue
        events = sorted((x[0],x[-1],a,i) for i,(a,x) in block.items())
        pair = [r for r in events if r[2] in tr-{third}]
        other = [r for r in events if r[2]==third]
        counts['blocks']+=1
        for j,(s,e,a,i) in enumerate(pair[:-1]):
            t,_,b,l = pair[j+1]
            end = max(v for u,v,_,_ in pair[:j+1])
            if .25*S<=t-end<=5*S:
                for u,_,_,m in other:
                    if s<=u<t:
                        gap = u>end
                        central = int(4*(u-end)>=t-end and 4*(u-end)<=3*(t-end))
                        pooled['gap'].append((day,int(a!=b),gap,central))
                        if details:
                            print('gap',rec,i,l,m,int(a!=b),int(gap),central)
            if j==0 or not S<t-s<=8*S:
                continue
            z = pair[j-1][0]
            if not 0<s-z<=8*S or {r for u,_,r,_ in pair if 0<s-u<=8*S}!=tr-{third}:
                continue
            if any(0<=s-u<=8*S for u,_,_,_ in other):
                continue
            new = int(any(0<u-s<=S for u,_,_,_ in other))
            y = abs(log((t-s)/(s-z)))
            pooled['entry'].append((day,a,int(s-z>2*S),new,y))
            if details:
                print('entry',rec,pair[j-1][-1],i,l,new,y)
        freq = Counter(u for u,v,r,i in events)
        for j,(s,e,a,i) in enumerate(events[:-1]):
            t,_,target,l = events[j+1]
            if freq[s]>1 or t-s>8*S:
                continue
            past = {r:[u for u,_,b,_ in events[:j+1] if b==r and s-u<=16*S] for r in sorted(tr)}
            if not all(z and s-z[-1]<=8*S for z in past.values()):
                continue
            if freq[t]>1 or target not in tr:
                counts['excluded']+=1
                continue
            def credit(metric):
                w = [r for r in tr if metric(r)==min(map(metric,tr))]
                return int(target in w)/len(w)
            scores = [credit(lambda r:-past[r][-1]),credit(lambda r:past[r][-1]),
                      credit(lambda r:-sum(s-u<=8*S for u in past[r]))]
            pooled['all'].append((day,*scores))
            if all(len(v)>=2 for v in past.values()):
                scores.append(credit(lambda r:abs(2*past[r][-1]-past[r][-2]-s)))
                pooled['predict'].append((day,*scores))
                if details:
                    print('predict',rec,i,l,target,*scores)
        w = width*S
        edges = range(((events[0][0]-offset*S)//w+1)*w+offset*S,events[-1][0]-w,w)
        arr = np.array([[sum(left<=s<left+w and r==a for s,_,r,_ in events)
                         for a in [*sorted(tr-{third}),third]] for left in edges],dtype=int)
        if len(arr)<2:
            continue
        def select(z):
            return ((np.minimum if both else np.maximum)(z[1:],z[:-1])>0).all(axis=1)
        mask = select(arr)
        if not any(mask):
            continue
        dx = np.diff(arr,axis=0)[mask]
        base = dx[:,:2].sum(1)
        cue = dx[:,2]
        loss = abs(base+cue).sum()
        null = abs(base[:,None]+cue).sum()/len(dx)
        errors = []
        for shift in range(len(arr)):
            z = arr.copy()
            z[:,2] = np.roll(arr[:,2],shift)
            eligible = select(z)
            if eligible.any():
                errors.append(abs(np.diff(z.sum(1))[eligible]).mean())
        binscore.append((day,len(dx),loss,null,fmean(errors)*len(dx)))
        if details:
            for pos,diff in zip(np.where(mask)[0],dx):
                print('bin',rec,edges[pos]//S,*diff)
    print('panel',third,width,offset,both,omit,counts)
    days = sorted(set(k[0] for k in binscore))
    for d in [None]+(days if details else []):
        v = [r[1:] for r in binscore if not d or r[0]==d]
        if v:
            n,a,b,c = np.sum(v,axis=0)
            print('bins',d,n,a/n,b/n,c/n)
    if not details and (width!=8 or offset or both):
        return
    cells = defaultdict(lambda:[[],[]])
    for d,a,g,r,v in pooled['entry']:
        cells[d,a,g][r].append(v)
    print('entryscore',[(len(v),fmean(v) if v else None) for r in (1,0)
          for v in [[z[-1] for z in pooled['entry'] if z[-2]==r]]],
          [(key,fmean(b)-fmean(a)) for key,(a,b) in cells.items() if a and b][:10])
    for arm in (1,0):
        v = [(g,c) for d,r,g,c in pooled['gap'] if r==arm]
        print('gaps',arm,len(v),sum(g for g,c in v),sum(g*c for g,c in v))
    for label in ('all','predict'):
        v = pooled[label]
        if v:
            print('next',label,len(v),np.mean([q[1:] for q in v],0))
            if details:
                for day in sorted({q[0] for q in v}):
                    sub = [q[1:] for q in v if q[0]==day]
                    print('day',label,day,len(sub),np.mean(sub,0))


analyze(details=True)
analyze(third=2)
analyze(offset=4)
analyze(width=6)
analyze(width=10)
analyze(both=True)
analyze(omit='061b')
