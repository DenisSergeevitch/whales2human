"""Independent Decimal gates and Newton ridge fit for the early-acceleration test."""
import argparse
import csv
import hashlib
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import accumulate
from math import log, log1p
from pathlib import Path
import numpy as np
from scipy.special import expit

VIEWS="106a 106b;114b 114a;119a 119b;061b;078a 078b 078c;085a;090a 090b;091b 091a;097a;100b 100a;115b;133b 133a;134a".split(";")
DATES="2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split()
TAG_DATE={tag:day for day,views in zip(DATES,VIEWS) for tag in views.split()}
PRIMARY={views.split()[0] for views in VIEWS}
PIN="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

def rows(path):
    with path.open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def construct(source):
    raw=rows(source);g=defaultdict(list)
    for i,r in enumerate(raw,2):
        times=tuple(accumulate([D(r[f"ICI{k}"]) for k in range(1,int(r["nClicks"]))],initial=D(r["TsTo"])))
        g[r["REC"]].append((times[0],i,int(r["Whale"]),times))
    out={};scored=[]
    for rec,group in sorted(g.items()):
        tag=rec[2:6]
        if tag not in TAG_DATE:continue
        group.sort()
        for a in group:
            s,i,role,clicks=a
            if role!=2:continue
            def reject(reason):out[i]=(reason,None,None)
            if len(clicks)<3:reject("under_three");continue
            t=clicks[2]
            if any(s<=q[0]<=t and q[1]!=i for q in group):reject("start_already_marked");continue
            if any(abs(p-a_click)<=D(".002") and p<=t for q in group if q[1]!=i
                   for p in q[3] for a_click in clicks[:3]):
                reject("prefix_collision");continue
            old=[q for q in group if s-60<=q[0]<s]
            byrole={r:[q for q in old if q[2]==r][-2:] for r in (1,2)}
            if any(len(v)!=2 for v in byrole.values()) or any(len(q[3])<3 or q[3][2]>=s for v in byrole.values() for q in v):
                reject("insufficient_history");continue
            if any(sum(q[0]==h[0] for q in old)>1 for v in byrole.values() for h in v):
                reject("tied_history");continue
            nxt=sorted(q for q in group if t<q[0]<=t+4)
            if not nxt:reject("censored_no_mark");continue
            if len(nxt)>1 and nxt[0][0]==nxt[1][0]:reject("censored_tie");continue
            b0,b1=byrole[1];a0,a1=byrole[2];b=nxt[0]
            def span(q):return log(float(q[3][2]-q[0]))
            def shape(q):return log(float((q[3][1]-q[0])/(q[3][2]-q[3][1])))
            x=[log1p(float(t-b1[0])),log1p(float(t-a1[0])),
               log1p(float(b1[0]-b0[0])),log1p(float(a1[0]-a0[0])),
               span(a),span(b1),shape(b1),span(a1),shape(a1),
               1+sum(q[2]==2 and q[0]>=t-30 for q in old),
               sum(q[2]==1 and q[0]>=t-30 for q in old),
               sum(q[2] not in (1,2) and q[0]>=t-30 for q in old),
               log1p(float(t-max(q[0] for q in old))),shape(a)]
            y=int(b[2]==1)
            out[i]=("scored",b[1],y)
            if tag in PRIMARY:scored.append((TAG_DATE[tag],i,rec,x,y,float(b[0]-t)))
    return out,scored

def newton(train,dim):
    x=np.array([r[3][:dim] for r in train]).reshape(len(train),dim);y=np.array([r[4] for r in train])
    counts=Counter(r[0] for r in train)
    w=np.array([len(train)/len(counts)/counts[r[0]] for r in train])
    mu=(w[:,None]*x).sum(axis=0)/w.sum()
    sd=np.sqrt((w[:,None]*(x-mu)**2).sum(axis=0)/w.sum());sd[sd<1e-12]=1
    z=np.column_stack([np.ones(len(train)),(x-mu)/sd])
    penalty=np.diag([0]+[1]*dim)
    beta=np.zeros(dim+1)
    def loss(b):
        a=z@b
        return float(w@(np.logaddexp(0,a)-y*a)+.5*b@penalty@b)
    for _ in range(100):
        p=expit(z@beta)
        grad=z.T@(w*(p-y))+penalty@beta
        if np.max(np.abs(grad))<1e-8:break
        h=z.T@((w*p*(1-p))[:,None]*z)+penalty
        direction=np.linalg.solve(h,grad)
        step=1.
        while loss(beta-step*direction)>loss(beta) and step>1e-6:step/=2
        beta-=step*direction
    assert np.max(np.abs(grad))<1e-6
    return mu,sd,beta
def prob(model,x):
    mu,sd,beta=model
    return float(expit(beta[0]+((np.array(x)-mu)/sd)@beta[1:]))
def check(source,details):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==PIN
    selected,data=construct(source)
    given={int(r["cue"]):r for r in rows(details)}
    assert set(selected)==set(given)
    discrepancies=[]
    for i,(status,b,y) in selected.items():
        r=given[i]
        actual=(r["status"],int(r["target"]) if r["target"] else None,int(r["y"]) if r["y"] else None)
        if actual!=(status,b,y):discrepancies.append((i,actual,(status,b,y)))
    print("gate/label check",len(selected),"mismatches",discrepancies)
    assert not discrepancies
    maxdiff=0.; date_scores=defaultdict(list)
    for day in sorted({r[0] for r in data}):
        tr=[r for r in data if r[0]!=day];te=[r for r in data if r[0]==day]
        mods=[newton(tr,dim) for dim in (0,13,14)]
        for _,i,rec,x,y,margin in te:
            r=given[i]
            assert abs(float(r["margin"])-margin)<=1e-6
            p=[prob(m,x[:dim]) for m,dim in zip(mods,(0,13,14))]
            for k,q in zip(("intercept","p0","p1"),p):
                maxdiff=max(maxdiff,abs(q-float(r[k])))
            date_scores[day].append([(q-y)**2 for q in p])
    means=np.mean([np.mean(v,axis=0) for v in date_scores.values()],axis=0)
    print("independent fit",len(data),"unique measured primary; equal-date Brier",*means,"max probability difference",maxdiff)
    assert maxdiff<1e-5
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("details",type=Path)
    a=p.parse_args();check(a.source,a.details)
