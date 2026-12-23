"""Frozen within-visit comparison of incoming coda contour at pressure exits."""
import argparse
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import median, mean

import numpy as np

S=10_000_000
TOL=20_000
S01="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
INDEX="71ebb24a1c571dc862165ef97cfc51cf1e87cfc851c9f083cb22efc680253c2a"
DATES={"106b":"2014-04-16","114b":"2014-04-24","119b":"2014-04-29",
       "061b":"2015-03-02","078c":"2015-03-19","085a":"2015-03-26","090b":"2015-03-31"}
ALL={**DATES,"106a":DATES["106b"],"114a":DATES["114b"],"119a":DATES["119b"],
     "078a":DATES["078c"],"078b":DATES["078c"],"090a":DATES["090b"]}


def ticks(s): return int(Decimal(s)*S)
def digest(p,sha): assert hashlib.sha256(p.read_bytes()).hexdigest()==sha


@dataclass(frozen=True)
class Call:
    row:int
    tag:str
    rec:str
    role:int
    times:tuple
    @property
    def first(self):return self.times[0]
    @property
    def fifth(self):return self.times[4]
    @property
    def end(self):return self.times[-1]
    @property
    def gaps(self):return tuple(b-a for a,b in zip(self.times[:4],self.times[1:5]))
    @property
    def span(self):return math.log((self.fifth-self.first)/S)
    @property
    def contour(self):return math.log(self.gaps[3]/median(self.gaps[:3]))


def read(path):
    digest(path,S01)
    tags=defaultdict(list); recs=defaultdict(list)
    with path.open(newline="",encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag=r["REC"][2:6]
            if tag not in ALL:continue
            n=int(r["nClicks"]); t=ticks(r["TsTo"])
            gaps=[ticks(r[f"ICI{k}"]) for k in range(1,n)]
            assert n>=1 and all(g>0 for g in gaps)
            times=tuple(itertools.accumulate([t]+gaps))
            c=Call(i,tag,r["REC"],int(r["Whale"]),times)
            tags[tag].append(c); recs[c.rec].append(c)
    return tags,recs


def conflicts(recs):
    rejected=set()
    for rec,cs in recs.items():
        marks=sorted((t,c.row) for c in cs for t in c.times)
        owners={c.row:c for c in cs}
        for i,(t,row) in enumerate(marks):
            for u,other in marks[i+1:]:
                if u-t>TOL:break
                if row==other:continue
                for a,v in ((row,t),(other,u)):
                    c=owners[a]
                    if len(c.times)>=5 and v in c.times[:5]:
                        rejected.add(a)
    return rejected


def links(tags,rejected):
    by_row=defaultdict(list); modes=[]
    for a,b in itertools.combinations(sorted(tags),2):
        if ALL[a]!=ALL[b]:continue
        buckets=defaultdict(list)
        for x,y in itertools.product(tags[a],tags[b]):
            if min(len(x.times),len(y.times))<5:continue
            if max(abs(u-v) for u,v in zip(x.gaps,y.gaps))<=TOL:
                delta=y.first-x.first
                buckets[(delta+S//2)//S].append((x,y))
        if not buckets:continue
        ranked=sorted(buckets,key=lambda k:len(buckets[k]),reverse=True)
        peak=ranked[0]
        if len(buckets[peak])<5 or (len(ranked)>1 and len(buckets[ranked[1]])==len(buckets[peak])):
            continue
        candidates=buckets[peak]
        left=Counter(x.row for x,y in candidates);right=Counter(y.row for x,y in candidates)
        valid=[(x,y) for x,y in candidates if left[x.row]==right[y.row]==1]
        modes.append((a,b,peak,len(candidates),len(valid)))
        for x,y in valid:
            by_row[x.row].append(y);by_row[y.row].append(x)
    return by_row,modes


def feature(c,recs):
    prior=[r for r in recs[c.rec] if r.first<c.first and r.end<c.first and c.first-r.first<=60*S]
    vals=[]
    for role in (2,1):
        cs=sorted((r for r in prior if r.role==role), key=lambda r:(r.first,r.row))
        prev=cs[-1] if cs else None
        span_ok=prev is not None and len(prev.times)>=5
        vals.extend((prev.span if span_ok else 0, int(span_ok),
                     math.log1p((c.first-prev.first)/S if prev else 60),
                     sum(r.role==role and c.first-30*S<=r.first<c.first for r in recs[c.rec])))
        if role==2:vals.append(prev.contour if span_ok else 0)
    return np.array([c.span]+vals)


def extract(tags,recs,path,rejected,mapped):
    digest(path,INDEX)
    counts=Counter(); dates=defaultdict(Counter); events=[]; single=[]
    with path.open(newline="") as f:
        for w in csv.DictReader(f):
            tag=w["tag"]
            counts["index_total"]+=1
            if tag not in DATES:
                counts["not_development"]+=1;continue
            c=dates[DATES[tag]]
            c["development"]+=1;counts["development"]+=1
            if w["check_tail"]!="0" or abs(Decimal(w["duration_seconds"])-Decimal("210"))>Decimal(".001"):
                c["merged_or_tail"]+=1;counts["merged_or_tail"]+=1;continue
            e=ticks(w["start_seconds"])+90*S
            assert abs(ticks(w["end_seconds_exclusive"])-(e+120*S))<=10_000
            counts["eligible_windows"]+=1;c["eligible_windows"]+=1
            selected=[]
            for name,start,end in (("far",e-60*S,e-35*S),("near",e-30*S,e-5*S)):
                pool=[a for a in tags[tag] if a.role==2 and len(a.times)>=5 and
                        start<=a.first and a.fifth<end]
                c[name+"_prefixes"]+=len(pool);counts[name+"_prefixes"]+=len(pool)
                eligible=[a for a in pool if a.row not in rejected]
                c[name+"_conflicts"]+=len(pool)-len(eligible);counts[name+"_conflicts"]+=len(pool)-len(eligible)
                best=max(eligible,key=lambda a:(a.fifth,a.row),default=None)
                selected.append(best)
                if best:
                    c[name+"_windows"]+=1;counts[name+"_windows"]+=1
                    single.append(dict(window=w["window_id"],side=name,row=best.row,
                                       lead=(e-best.fifth)/S))
            if not all(selected):continue
            counts["both"]+=1;c["both"]+=1
            far,near=selected
            if far.rec!=near.rec:
                counts["REC_mismatch"]+=1;c["REC_mismatch"]+=1;continue
            def focal(a):
                q=mapped[a.row]
                if len(q)==1 and q[0].role==1 and q[0].row not in rejected:return q[0].tag
                return None
            stronger=focal(far) and focal(far)==focal(near)
            x=feature(near,recs)-feature(far,recs)
            event=dict(date=DATES[tag],tag=tag,window=w["window_id"],exit_s=e/S,
                far_row=far.row,near_row=near.row,far_lead=(e-far.fifth)/S,
                near_lead=(e-near.fifth)/S,far_ratio=math.exp(far.contour),
                near_ratio=math.exp(near.contour),delta=near.contour-far.contour,
                far_link=focal(far) or "",near_link=focal(near) or "",
                two_tag=bool(stronger),x=x)
            counts["pairs"]+=1;c["pairs"]+=1
            if stronger:counts["two_tag"]+=1;c["two_tag"]+=1
            events.append(event)
    return events,counts,dates,single


def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-700,700)))
def fit(rows,enhanced):
    X=np.array([np.r_[r["x"],r["delta"]] if enhanced else r["x"] for r in rows])
    sd=np.sqrt(np.mean(X*X,axis=0));sd[sd==0]=1;Z=X/sd
    beta=np.zeros(X.shape[1])
    for _ in range(100):
        p=sigmoid(Z@beta)
        grad=Z.T@(p-1)+beta
        H=Z.T@((p*(1-p))[:,None]*Z)+np.eye(X.shape[1])
        step=np.linalg.solve(H,grad);beta-=step
        if np.max(abs(step))<1e-10:break
    else:raise RuntimeError("Not converged")
    assert np.max(abs(grad))<1e-7
    def pred(r):
        x=np.r_[r["x"],r["delta"]] if enhanced else r["x"]
        return float(sigmoid(np.dot(x/sd,beta)))
    return pred,float(beta[-1])

def score(events):
    dates=sorted({e["date"] for e in events})
    if len(events)<10 or len(dates)<4:
        print("INCONCLUSIVE: paired support below frozen minimum",len(events),len(dates));return
    slopes={};gains=[]
    for date in dates:
        train=[e for e in events if e["date"]!=date]
        test=sorted((e for e in events if e["date"]==date),key=lambda e:e["exit_s"])
        p0,_=fit(train,False);p1,b=fit(train,True);slopes[date]=b
        for e,nxt in zip(test,test[1:]+test[:1]):
            e["base"]=p0(e);e["cue"]=p1(e)
            e["rotation"]=p1({**e,"delta":nxt["delta"]}) if len(test)>1 else None
        m0,m1=[mean((1-r[k])**2 for r in test) for k in ("base","cue")]
        gains.append(m0-m1);print("date scores",date,len(test),m0,m1,b)
    def brier(rows,k):
        return mean(mean((1-e[k])**2 for e in rows if e["date"]==d)
                    for d in sorted({e["date"] for e in rows}))
    a,b=brier(events,"base"),brier(events,"cue")
    rot=[e for e in events if e["rotation"] is not None]
    largest=max(dates,key=lambda d:sum(e["date"]==d for e in events))
    without=[e for e in events if e["date"]!=largest]
    flips=[mean(s*g for s,g in zip(signs,gains)) for signs in itertools.product((-1,1),repeat=len(gains))]
    p=sum(v>=mean(gains)-1e-12 for v in flips)/len(flips)
    print("Brier",a,b,"gain",a-b,"null .25","p",p)
    print("largest omission",largest,brier(without,"base"),brier(without,"cue"))
    print("rotation",len(rot),brier(rot,"cue") if rot else None,brier(rot,"rotation") if rot else None)
    if a-b>=.01 and b<.25 and sum(v>0 for v in slopes.values())>len(dates)/2 and sum(g>0 for g in gains)>len(dates)/2 and rot and brier(rot,"cue")<brier(rot,"rotation"):
        print("EXPLORATORY CANDIDATE; prior motion and recipient identity not independently established")
    else:print("FAILED operational classification")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues",required=True,type=Path)
    parser.add_argument("--windows",required=True,type=Path)
    parser.add_argument("--events",required=True,type=Path)
    args=parser.parse_args()
    tags,recs=read(args.dialogues)
    rejected=conflicts(recs);mapped,modes=links(tags,rejected)
    events,counts,dates,_=extract(tags,recs,args.windows,rejected,mapped)
    print("Independent tag-link bins",modes)
    print("Counts",dict(counts))
    for day,c in sorted(dates.items()):print(day,dict(c))
    for e in events:print("Matched",{k:v for k,v in e.items() if k!="x"})
    print("Near contour larger/equal/smaller",sum(e["delta"]>0 for e in events),
          sum(e["delta"]==0 for e in events),sum(e["delta"]<0 for e in events))
    score(events)
    fields=["date","tag","window","exit_s","far_row","near_row","far_lead","near_lead",
            "far_ratio","near_ratio","delta","far_link","near_link","two_tag"]
    if events and "base" in events[0]:fields+=["base","cue","rotation"]
    with args.events.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader();writer.writerows(events)

if __name__=="__main__":main()
