"""Pace separation after approach (T02, exploratory). Pass the original S01 dialogues CSV. Python 3.12+, standard library only."""
import csv, hashlib, random, sys
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    raise ValueError("Wrong S01 release")
tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
Call = namedtuple("Call", "t line role end gap")
records = defaultdict(list)
with source.open(newline="") as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        if r["REC"][:6] in tags:
            t = F(r["TsTo"])
            gap = F(r["ICI1"])*1000 if int(r["nClicks"])>=2 else 0
            records[r["REC"]].append(Call(t,i,r["Whale"],t+F(r["Duration"]),gap))

blocks = defaultdict(list)
excluded = Counter()
for rec, seq in sorted(records.items()):
    seq.sort()
    if len(set(c.t for c in seq))!=len(seq):
        excluded["tied record"]+=sum(c.role=="1" for c in seq)
        continue
    hist = defaultdict(list)
    for i,b in enumerate(seq):
        hist[b.role].append(b)
        if b.role!="1":
            continue
        if not i or seq[i-1].role=="1":
            excluded["no A"]+=1
            continue
        a = seq[i-1]
        if a.end>=b.t:
            excluded["unfinished A"]+=1
        elif min(len(hist[a.role]),len(hist[b.role]))<2:
            excluded["missing history"]+=1
        else:
            pa,pb = hist[a.role][-2],hist[b.role][-2]
            if any(z.end>=c.t or c.t-z.t>10 for z,c in [(pa,a),(pb,b)]):
                excluded["stale or overlap"]+=1
            elif min(c.gap for c in [pa,a,pb,b])<=0:
                excluded["no interval"]+=1
            else:
                blocks[rec,a.role].append((pa,a,pb,b))

def distance(x,y):
    # Monotone in absolute log ratio, exact at ties.
    return max(x,y)/min(x,y)

def score(cue,target,close):
    p,a = [c.gap for c in cue[:2]]
    q,b = [c.gap for c in target[2:]]
    d = distance(a,q)
    if a==q or d>=distance(p,q) or (close and d>F(11,10)):
        return (0,0,0)
    return (1,int((b-q)*(q-a)>0),int(distance(a,b)>d))

def rotation(v,k,close):
    return tuple(map(sum,zip(*(score(v[(i+k)%len(v)],t,close) for i,t in enumerate(v)))))

def trial(close):
    days = defaultdict(list)
    print("close",close,"all",tuple(map(sum,zip(*(rotation(v,0,close) for v in blocks.values())))))
    for (rec,label),v in blocks.items():
        if len(v)<2:
            continue
        days[rec[:6]].append([rotation(v,k,close) for k in range(len(v))])
        for r in v:
            if score(r,r,close)[0]:
                print("case",rec,*(c.line for c in r),*(float(c.gap) for c in r),*score(r,r,close)[1:])
    rng = random.Random(422)
    draws = [0.0]*9999
    obs,ctrl,wide,wide_ctrl = [],[],[],[]
    pooled = Counter()
    variable = 0
    for date,groups in sorted(days.items()):
        n,h,w = map(sum,zip(*(g[0] for g in groups)))
        if not n:
            continue
        # Exact distribution of the counts over all rotations, by convolution.
        mass = Counter({(0,0,0):1})
        for g in groups:
            nxt = Counter()
            for (a,b,c),weight in mass.items():
                for x,y,z in g:
                    nxt[a+x,b+y,c+z]+=weight
            mass = nxt
        mass.pop((0,0,0),None)
        rates = Counter()
        for (x,y,z),weight in mass.items():
            rates[F(y,x)] += weight
        variable += len(rates)>1
        obs.append(h/n)
        wide.append(w/n)
        ctrl.append(sum(v*y/x for (x,y,z),v in mass.items())/mass.total())
        wide_ctrl.append(sum(v*z/x for (x,y,z),v in mass.items())/mass.total())
        pooled.update(n=n,h=h,w=w)
        print(date,n,h,w,ctrl[-1],wide_ctrl[-1],len(rates))
        sample = rng.choices(list(map(float,rates)),weights=list(rates.values()),k=len(draws))
        draws = [x+y for x,y in zip(draws,sample)]
    if obs:
        print("pooled",pooled,"variable",variable,"equal",*map(mean,[obs,ctrl,wide,wide_ctrl]))
        print("p",(1+sum(x>=sum(obs)-1e-10 for x in draws))/10000)
        gains = [x-y for x,y in zip(obs,ctrl)]
        if len(gains)>1:
            print("omit",[(sum(gains)-x)/(len(gains)-1) for x in gains])
print("excluded",excluded,"eligible",sum(map(len,blocks.values())),
      "rotatable",sum(len(v) for v in blocks.values() if len(v)>1))
trial(False)
trial(True)
