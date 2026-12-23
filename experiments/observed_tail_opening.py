"""Exploratory marked-role forecast; no source data redistribution."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from random import Random
from itertools import product

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = {"2014-04-16":("106a","106b"), "2014-04-24":("114b","114a"),
        "2014-04-29":("119a","119b"), "2015-03-02":("061b",),
        "2015-03-19":("078a","078b","078c"), "2015-03-26":("085a",),
        "2015-03-31":("090a","090b")}
FLAGS = {"061b":26830,"078a":35600,"085a":34260,"090b":32485,
         "106a":30655,"106b":32175,"114b":23390,"119a":33470,"119b":31620}
TOL=20000
SEC=10000000

def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==HASH
    views=defaultdict(list)
    tags={x for group in DAYS.values() for x in group}
    with path.open(newline="",encoding="utf-8-sig") as f:
        for row,r in enumerate(csv.DictReader(f),2):
            tag=r["REC"][2:6]
            if tag not in tags: continue
            gaps=tuple(round(float(r[f"ICI{k}"])*SEC) for k in range(1,int(r["nClicks"])))
            assert all(g>0 for g in gaps)
            t=round(float(r["TsTo"])*SEC)
            times=[t]
            for g in gaps: times.append(times[-1]+g)
            views[tag].append((row,r["REC"],int(r["Whale"]),tuple(times),gaps))
    return views

def alike(a,b):
    return len(a[4])==len(b[4]) and len(a[4])>=2 and all(abs(x-y)<=TOL for x,y in zip(a[4],b[4]))

def collect(views, lead):
    counts=Counter()
    cases=[]
    for date,tags in DAYS.items():
        tag=tags[0]
        v=views[tag]
        disputed={a[0] for a in v if a[2]==1 and any(alike(a,b) for t in tags[1:] for b in views[t] if b[2]==1)}
        recs=defaultdict(list)
        for a in v: recs[a[1]].append(a)
        for rec,seq in sorted(recs.items()):
            seq.sort(key=lambda a:(a[3][0],a[0]))
            freq=Counter(a[3][0] for a in seq)
            marks=sorted((t,a[0]) for a in seq for t in a[3])
            collide=set()
            for i,(t,r) in enumerate(marks):
                j=i+1
                while j<len(marks) and marks[j][0]-t<=TOL:
                    if marks[j][1]!=r:
                        collide.add((t,r)); collide.add(marks[j])
                    j+=1
            # Opposite-role copies in the same excerpt only when their annotated
            # time intervals overlap or adjacent onsets are within 250 ms.
            copies=set()
            for i,a in enumerate(seq):
                for b in seq[i+1:]:
                    if b[3][0]>max(a[3][-1],a[3][0]+SEC//4): break
                    if a[2]!=b[2] and alike(a,b): copies.update((a[0],b[0]))
            def clean(a, end):
                return (a[0] not in disputed and a[0] not in copies and freq[a[3][0]]==1
                        and not any((t,a[0]) in collide for t in a[3] if t<=end)
                        and end<(FLAGS.get(tag,10**9)-30)*SEC)
            for i,a in enumerate(seq):
                if a[2]<=1: continue
                counts["A candidates"]+=1
                if i==0 or seq[i-1][2]!=1:
                    counts["no adjacent B history"]+=1; continue
                b=seq[i-1]; onset=a[3][0]; landmark=onset+SEC
                if len(b[3])<3 or b[3][-1]>=onset or onset-b[3][0]>8*SEC:
                    counts["B history short/overlap/old"]+=1; continue
                obs=[t for t in a[3] if t<=landmark]
                if len(obs)<4:
                    counts["too few A observed"]+=1; continue
                if any(old[3][-1]>=onset for old in seq[:i-1]):
                    counts["older call still active"]+=1; continue
                if not clean(a,landmark) or not clean(b,b[3][-1]):
                    counts["ambiguous source/clock"]+=1; continue
                counts["issued"]+=1
                if i+1==len(seq):
                    counts["no following mark"]+=1; continue
                z=seq[i+1]
                if z[3][0]<=landmark+lead or z[3][0]>landmark+8*SEC:
                    counts["outside lead/horizon"]+=1; continue
                if z[2]!=1 or len(z[3])<3:
                    counts["next not measurable B"]+=1; continue
                if not clean(z,z[3][2]):
                    counts["ambiguous target"]+=1; continue
                # Features at fixed landmark; only observed A gaps.
                bg=math.log(b[4][1]/b[4][0])
                ag=math.log(a[4][1]/a[4][0])
                cue=math.log((obs[-1]-obs[-2])/(obs[-2]-obs[-3]))
                y=math.log(z[4][1]/z[4][0])
                hist=[bg, ag,(onset-b[3][0])/SEC,sum(onset-8*SEC<=c[3][0]<onset for c in seq[:i]),len(obs)]
                cases.append((date,rec,a[2],b[0],a[0],z[0],hist,cue,y))
                counts["scored"]+=1
    assert len({r[5] for r in cases})==len(cases)
    return cases,counts

def fit(x,y,tr,te):
    mu=x[tr].mean(axis=0); sd=x[tr].std(axis=0); sd[sd==0]=1
    a=(x[tr]-mu)/sd; m=y[tr].mean()
    w=np.linalg.solve(a.T@a+10*np.eye(a.shape[1]),a.T@(y[tr]-m))
    return m+(x[te]-mu)/sd@w,w[-1]

def evaluate(rows,draws=499):
    x=np.array([r[6] for r in rows]); cue=np.array([r[7] for r in rows]); y=np.array([r[8] for r in rows])
    days=np.array([r[0] for r in rows]); unique=sorted(set(days))
    def cv(v):
        preds=np.zeros(len(rows)); slopes=[]
        for d in unique:
            te=days==d; tr=~te
            preds[te],s=fit(v,y,tr,te); slopes.append(s)
        return preds,slopes
    def date_mae(p): return np.array([np.mean(abs(p[days==d]-y[days==d])) for d in unique])
    base,_=cv(x); aug,slopes=cv(np.column_stack((x,cue)))
    b=date_mae(base); a=date_mae(aug); repeat=date_mae(x[:,0]); gains=b-a
    print("date n persistence baseline augmented gain slope")
    for d,r,h,v,g,s in zip(unique,repeat,b,a,gains,slopes):
        print(d,sum(days==d),*(f"{n:.8f}" for n in (r,h,v,g,s)))
    print("equal-date",*(f"{n:.8f}" for n in (repeat.mean(),b.mean(),a.mean(),gains.mean())))
    print("delete-one-date",min(np.mean(np.delete(gains,i)) for i in range(len(unique))),max(np.mean(np.delete(gains,i)) for i in range(len(unique))))
    sign=sum(np.dot(gains,s)>=sum(gains)-1e-12 for s in product((-1,1),repeat=len(unique)))
    print("date-sign-flips",sign,2**len(unique))
    groups=defaultdict(list)
    for i,r in enumerate(rows):groups[r[1:3]].append(i)
    rng=Random(20261222); null=[]
    for _ in range(draws):
        shuffled=cue.copy()
        for ids in groups.values():
            offset=rng.randrange(len(ids)); shuffled[ids]=cue[ids[offset:]+ids[:offset]]
        p,_=cv(np.column_stack((x,shuffled))); null.append((b-date_mae(p)).mean())
    print("rotation", "movable",sum(len(v) for v in groups.values() if len(v)>1),
          "null_mean",np.mean(null),"upper_tail",(1+sum(v>=gains.mean()-1e-12 for v in null))/(draws+1))
    print("wins/losses/ties",sum(abs(aug-y)<abs(base-y)),sum(abs(aug-y)>abs(base-y)),sum(abs(aug-y)==abs(base-y)))
    for i in np.argsort(abs(aug-y)-abs(base-y))[-5:][::-1]:
        print("counterexample",rows[i][:6],"target",y[i],"baseline",base[i],"augmented",aug[i])
    return rows

def main():
    p=argparse.ArgumentParser(); p.add_argument("source",type=Path); p.add_argument("--details",action="store_true");args=p.parse_args()
    views=read(args.source)
    print("input",HASH,"primary rows",[(d,len(views[t[0]])) for d,t in DAYS.items()])
    for lead in (250,500):
        rows,count=collect(views,lead*SEC//1000)
        print("lead",lead, "counts",dict(count))
        if len(rows)>=2 and len({r[0] for r in rows})>=2: evaluate(rows)
        if args.details:
            for r in rows: print("DETAIL",r)
if __name__=="__main__":main()
