"""Local recurrence and conditional switches on seven development dates."""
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


def chains(h,field,shift):
    for rec,block in sorted(data.items()):
        other = [x[0]+shift*tag['MS'] for a,x in block.values() if a!=1]
        seq = []
        for s,e,i,k in sorted((x[0],x[-1],i,str(len(x)) if field=='count' else meta[i][field])
                              for i,(a,x) in block.items() if a==1):
            if seq and not 0<s-seq[-1][1]<=h*S:
                yield rec[:6],seq,other
                seq = []
            seq.append((s,e,i,k))
        if seq:
            yield rec[:6],seq,other


def forecast(pairs,detail):
    d,k,x,y = map(np.array,zip(*pairs))
    z = np.column_stack([k[:,None]==np.unique(k),x])
    loss = []
    for day in sorted(set(d)):
        test = d==day
        sd = z[~test].std(0)
        v = (z-z[~test].mean(0))/np.where(sd>1e-9,sd,1)
        mu = y[~test].mean()
        pred = []
        for b in [v[:,:-1],v]:
            u = b[~test]
            coef = np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(y[~test]-mu))
            pred.append(np.clip(mu+b[test]@coef,0,1))
        loss.append(((pred-y[test])**2).mean(1))
        if detail:
            print('fold',day,test.sum(),y[test].sum(),*loss[-1],coef[-1])
    print('forecast',np.mean(loss,0),sum(a>b for a,b in loss),
          [(int(m.sum()),int(y[m].sum())) for m in (x[:,-1]==1,x[:,-1]==0)])


def compare(triples,filtering):
    pool = defaultdict(list)
    for d,id_,a,b,c in triples:
        pool[d,b].append(c)
        pool[id_,b].append(c)
    byday = defaultdict(list)
    ways = Counter()
    for d,id_,a,b,c in triples:
        if a==b or (filtering and a=='1+1+3') or (filtering==2 and b=='1+1+3'):
            continue
        # Only prefix filters. In the strict panel exclude dominant successors too.
        if filtering==2 and c=='1+1+3':
            continue
        refs = [[v for v in pool[j,b] if filtering!=2 or v!='1+1+3'] for j in (d,id_)]
        byday[d].append([int(a==c),*(r.count(a)/len(r) for r in refs)])
        if a==c:
            ways[a,b]+=1
    allrows = sum(byday.values(),[])
    print('return',filtering,len(allrows),np.sum(allrows,0),len(byday))
    if filtering==0:
        print('ways',ways)
        for day,v in sorted(byday.items()):
            print('date',day,len(v),np.sum(v,0))


def analyze(h,field,shift=0,detail=False):
    print('panel',h,field,shift)
    pairs,triples,runs = [],[],[]
    strata = defaultdict(lambda:[[],[]])
    same = aba = follow = 0
    for day,seq,other in chains(h,field,shift):
        n = len(seq)
        key = seq[0][2]
        counts = Counter(r[3] for r in seq)
        same += sum(v*(v-1) for v in counts.values())/n
        if n>=3:
            aba += sum(v*(v-1)*(n-v) for v in counts.values())/(n*(n-1))
            follow += (n-2)*sum(v*(n-v) for v in counts.values())/(n*(n-1))
        for k,g in groupby(seq,key=lambda r:r[3]):
            group = list(g)
            runs.append((len(group),(group[-1][1]-group[0][0])/S,k,group[0][2]))
        streak = 1
        for j,((s,e,i,a),(t,_,l,b)) in enumerate(zip(seq,seq[1:])):
            gap = (t-e)/S
            active = int(any(e<u<t for u in other))
            feats = [(e-s)/S,streak,gap,sum(0<s-u<=8*S for u in other),active]
            pairs.append((day,a,feats,int(a!=b)))
            strata[day,a,(gap>2)+(gap>4)][active].append(a!=b)
            if detail:
                print('pair',day,i,l,a,b,*feats)
            if j+2<n:
                c = seq[j+2][3]
                triples.append((day,key,a,b,c))
                if detail and a!=b:
                    print('path',day,i,l,seq[j+2][2],a,b,c)
            streak = streak+1 if a==b else 1
    print('repeat',len(pairs),sum(1-r[-1] for r in pairs),same,'shuffle',aba,follow)
    print('runs',len(runs),sum(r[0] for r in runs),median(r[0] for r in runs),
          median(r[1] for r in runs),max(runs),Counter(r[0] for r in runs))
    forecast(pairs,detail)
    matched = defaultdict(list)
    for (d,k,g),(u,v) in strata.items():
        if u and v:
            matched[d].append(fmean(v)-fmean(u))
    print('matched',len(matched),sum(map(len,matched.values())),fmean(fmean(v) for v in matched.values()))
    compare(triples,0)
    if detail:
        compare(triples,1)
        compare(triples,2)


guy = 'guy_coda_type'
analyze(8,guy,detail=True)
for h in (5,12):
    analyze(h,guy)
for field in ('decision_tree_coda_type','count'):
    analyze(8,field)
for shift in (-2,2):
    analyze(8,guy,shift)
