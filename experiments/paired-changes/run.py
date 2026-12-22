"""Paired transitions on reused Dominica tag views."""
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


class Call(NamedTuple):
    s: int
    t: int
    i: int
    role: int
    k: str
    n: int
    pace: float
    ok: bool


def call(i,a,x,field):
    g = np.diff(x)/S
    return Call(x[0],x[-1],i,a,meta[i][field],len(x),log(g.mean()),min(g)>=.01)




def collect(h=8,field='guy_coda_type',shift=0,reverse=False,strict=False,old=False):
    groups = defaultdict(list)
    for rec,block in sorted(data.items()):
        events = []
        for i,(a,x) in block.items():
            q = shift*tag['MS']*(a!=1)
            events.append(call(i,a,[v+q for v in x],field))
        events.sort(key=lambda x:(x.s,x.i))
        prev,streak,last = {},{},{}
        for c in events:
            p = last.get(c.role)
            if p and p.ok and c.ok and 0<c.s-p.t<=h*S:
                prev[c.i] = p
                streak[c.i] = 1+streak[p.i] if (c.k,c.n)==(p.k,p.n) else 1
            else:
                streak[c.i] = 1
            last[c.role] = c
        for b in events:
            if (b.role==1)==reverse or b.i not in prev:
                continue
            p = prev[b.i]
            cues = [v for v in events if (v.role==1)==reverse and
                    (0<=p.t-v.t<=8*S if old else p.t<v.t<b.s)]
            if not cues:
                continue
            a = max(cues,key=lambda x:(x.t,x.i))
            if sum(c.t==a.t for c in cues)!=1 or a.i not in prev:
                continue
            u = prev[a.i]
            if strict and any(v.role not in (a.role,b.role) and v.t>=min(p.s,u.s)
                              and v.s<=b.t for v in events):
                continue
            aa = prev.get(u.i)
            groups[rec,max(a.role,b.role)].append((u,a,p,b,aa,streak[p.i]))
    return groups


def flags(r):
    u,a,p,b = r[:4]
    return int(a.k!=u.k),int(b.k!=p.k)


def original():
    rows = [(rec[2:6],r) for (rec,_),rs in collect(old=True).items() for r in rs if r[5]>=3]
    def prob(rs):
        n = len(rs)
        x,y = map(sum,zip(*(flags(r) for r in rs)))
        return comb(n-y,x)/comb(n,x)
    print('original',Counter(flags(r) for _,r in rows),prob([r for _,r in rows]),
          prod(prob([r for d,r in rows if d==day]) for day in sorted(set(d for d,r in rows))))


def transfer(f,linked):
    out = np.zeros(4)
    for j in range(2,len(f)):
        if not (linked[j-1] and linked[j]):
            continue
        for side in (0,1):
            if f[j-2][side] or f[j-1][side]:
                continue
            active = max(f[j-2][1-side],f[j-1][1-side])
            out[2*active]+=1
            out[2*active+1]+=f[j][side] and not f[j][1-side]
    return out


def assess(groups,detail=False):
    total = Counter()
    matched = defaultdict(lambda:[[],[]])
    hand = np.zeros(4)
    null = np.zeros(4)
    for (rec,role),rs in groups.items():
        n = len(rs)
        f = [flags(r) for r in rs]
        x,y = map(sum,zip(*f))
        total['bothNull']+=x*y/n
        total['both']+=f.count((1,1))
        total['a']+=x
        total['b']+=y
        total['n']+=n
        if n>=6:
            half = n//2
            v,w = (sum(a-b for a,b in z) for z in (f[:half],f[half:]))
            total['persist' if v*w>0 else 'flip' if v*w<0 else 'tie']+=1
        linked = [False]
        chunks = [[]]
        for j,(u,a,p,b,aa,streak) in enumerate(rs):
            l,r = f[j]
            matched[rec[2:6],p.k][l].append(r)
            if detail:
                print('case',rec,role,u.i,a.i,p.i,b.i,l,r,aa.i if aa else 0)
            if aa and int(aa.k!=u.k)==l:
                total['double'+str(l)]+=1
                total['stable'+str(l)]+=1-r
            if j:
                linked.append(rs[j-1][1].i==u.i and rs[j-1][3].i==p.i)
            if (j and b.s-rs[j-1][3].s>8*S) or l==r==1:
                chunks.append([])
            if l!=r:
                chunks[-1].append(l)
        for z in chunks:
            if len(z)>1:
                total['altN']+=len(z)-1
                total['alt']+=sum(a!=b for a,b in zip(z,z[1:]))
                total['altNull']+=2*sum(z)*(len(z)-sum(z))/len(z)
        hand+=transfer(f,linked)
        for t in range(n):
            null+=transfer([(f[(j+t)%n][0],f[j][1]) for j in range(n)],linked)/n
        for suffix in ('','All'):
            ab = [(a.pace-u.pace,b.pace-p.pace) for u,a,p,b,_,_ in rs if suffix or
                  ((u.k,u.n)==(a.k,a.n) and (p.k,p.n)==(b.k,b.n))]
            if not ab:
                continue
            v,w = np.array(ab).T
            total['count'+suffix]+=len(v)
            total['opp'+suffix]+=int((v*w<0).sum())
            total['oppNull'+suffix]+=float((v[:,None]*w<0).sum()/len(v))
            total['err'+suffix]+=float(abs(v+w).sum())
            total['errNull'+suffix]+=float(abs(v[:,None]+w).sum()/len(v))
            if len(v)>1:
                total['movable'+suffix]+=len(v)
    print('numbers',*(round(total[k],5) for k in 'n a b both bothNull altN alt altNull double0 stable0 double1 stable1 persist flip tie'.split()))
    print('transfer',hand.round(3),null.round(3))
    for suffix in ('','All'):
        print('pace'+suffix,*(round(total[k+suffix],5) for k in 'count movable opp oppNull err errNull'.split()))
    cells = [fmean(b)-fmean(a) for a,b in matched.values() if a and b]
    if cells:
        print('matched',len(cells),fmean(cells))


original()
for label,args in [('primary',{}),('five',dict(h=5)),('twelve',dict(h=12)),('tree',dict(field='decision_tree_coda_type')),
                   ('reverse',dict(reverse=True)),('strict',dict(strict=True)),('minus',dict(shift=-2)),('plus',dict(shift=2))]:
    groups = collect(**args)
    print('panel',label,len(groups))
    assess(groups,label=='primary')
    if label=='primary':
        for day in tag['DEV']:
            print('day',day)
            assess({k:v for k,v in groups.items() if k[0][2:6]==day})
