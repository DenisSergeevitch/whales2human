"""Exploratory S01 annotated next-start forecast. No verified biological identities."""
import argparse
import csv
import hashlib
from collections import defaultdict, Counter
from pathlib import Path
from dataclasses import dataclass
from math import log, log1p
from bisect import bisect_left
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

PIN="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
VIEWS={
    "2014-04-16":("106a","106b"), "2014-04-24":("114b","114a"),
    "2014-04-29":("119a","119b"), "2015-03-02":("061b",),
    "2015-03-19":("078a","078b","078c"), "2015-03-26":("085a",),
    "2015-03-31":("090a","090b"), "2015-04-01":("091b","091a"),
    "2015-04-07":("097a",), "2015-04-10":("100b","100a"),
    "2016-04-24":("115b",), "2016-05-12":("133b","133a"),
    "2016-05-13":("134a",)}
TAGS={tag:day for day,views in VIEWS.items() for tag in views}
PRIMARY={v[0] for v in VIEWS.values()}
DEV=set(list(VIEWS)[:7])
TICKS=10_000_000
@dataclass(frozen=True)
class Mark:
    row:int
    rec:str
    role:int
    clicks:tuple
    @property
    def t(self): return self.clicks[0]
    @property
    def third(self): return self.clicks[2]
    def features(self):
        x,y=np.diff(self.clicks[:3])
        return log((x+y)/TICKS), log(x/y)

def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==PIN
    groups=defaultdict(list)
    with path.open(newline="",encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            rec=r["REC"]; times=[round(float(r["TsTo"])*TICKS)]
            for j in range(1,int(r["nClicks"])):
                v=round(float(r[f"ICI{j}"])*TICKS)
                assert v>0, (i,j)
                times.append(times[-1]+v)
            groups[rec].append(Mark(i,rec,int(r["Whale"]),tuple(times)))
    return {k:sorted(v,key=lambda c:(c.t,c.row)) for k,v in groups.items()}

def build(groups, issued_features=None):
    events=[]; counters=defaultdict(Counter)
    details=[]
    for rec,marks in sorted(groups.items()):
        tag=rec[2:6]
        if tag not in TAGS:continue
        day=TAGS[tag]; counts=counters[tag]
        pulses=sorted((p,c.row) for c in marks for p in c.clicks)
        for i,a in enumerate(marks):
            if a.role!=2:continue
            base=dict(day=day,tag=tag,rec=rec,cue=a.row,target="",margin="",y="",p0="",p1="",intercept="",shift="")
            counts["candidates"]+=1
            def reject(status):
                counts[status]+=1; details.append(dict(base,status=status))
            if len(a.clicks)<3:reject("under_three");continue
            t=a.third
            recent=[c for c in marks if a.t<=c.t<=t and c.row!=a.row]
            if recent:
                counts["earlier_B_start"]+=any(c.role==1 for c in recent)
                reject("start_already_marked");continue
            collision=False
            for p in a.clicks[:3]:
                j=bisect_left(pulses,(p-TICKS//500,-1))
                while j<len(pulses) and pulses[j][0]<=min(p+TICKS//500,t):
                    if pulses[j][1]!=a.row:collision=True;break
                    j+=1
                if collision:break
            if collision:reject("prefix_collision");continue
            past=[c for c in marks[:i] if 0<a.t-c.t<=60*TICKS]
            history=[]
            for role in (1,2):
                h=[c for c in past if c.role==role]
                history.extend(h[-2:])
            if len(history)!=4 or [c.role for c in history]!=[1,1,2,2] or any(len(c.clicks)<3 or c.third>=a.t for c in history):
                reject("insufficient_history");continue
            if any(sum(d.t==c.t for d in past)>1 for c in history):
                reject("tied_history");continue
            b0,b1,a0,a1=history
            sec=lambda ticks:ticks/TICKS
            m=a.features()
            prevb,preva=b1.features(),a1.features()
            active=[c for c in past if t-c.t<=30*TICKS]
            f=[log1p(sec(t-b1.t)),log1p(sec(t-a1.t)),
               log1p(sec(b1.t-b0.t)),log1p(sec(a1.t-a0.t)),
               m[0],prevb[0],prevb[1],preva[0],preva[1],
               sum(c.role==2 for c in active)+1,
               sum(c.role==1 for c in active),
               sum(c.role not in (1,2) for c in active),
               log1p(sec(t-past[-1].t)),m[1]]
            if issued_features is not None:issued_features[a.row]=tuple(f)
            counts["issued"]+=1
            counts["issued_accel" if m[1]>0 else "issued_not_accel"]+=1
            future=[c for c in marks if t<c.t<=t+4*TICKS]
            if not future:reject("censored_no_mark");counts["censored_accel"]+=m[1]>0;continue
            if sum(c.t==future[0].t for c in future)>1:
                reject("censored_tie");counts["censored_accel"]+=m[1]>0;continue
            b=future[0];y=int(b.role==1)
            base.update(target=b.row,margin=sec(b.t-t),y=y,status="scored")
            details.append(base)
            counts["scored"]+=1
            counts["B"]+=y
            counts["scored_accel"]+=m[1]>0;counts["B_accel"]+=y and m[1]>0
            counts["guard_lost"]+=b.t-t<=TICKS//10
            events.append(dict(**base,x=f))
    return events,counters,details

def fit(train,dim,method="L-BFGS-B"):
    x=np.array([e["x"][:dim] for e in train]).reshape(len(train),dim)
    y=np.array([e["y"] for e in train])
    cnt=Counter(e["day"] for e in train)
    weights=np.array([len(train)/len(cnt)/cnt[e["day"]] for e in train])
    mu=np.average(x,axis=0,weights=weights)
    sd=np.sqrt(np.average((x-mu)**2,axis=0,weights=weights));sd[sd<1e-12]=1
    z=np.column_stack([np.ones(len(train)),(x-mu)/sd])
    def obj(b):
        a=z@b
        return float(np.sum(weights*(np.logaddexp(0,a)-y*a))+.5*(b[1:]@b[1:]))
    def grad(b):
        g=z.T@(weights*(expit(z@b)-y));g[1:]+=b[1:];return g
    r=minimize(obj,np.zeros(dim+1),jac=grad,method=method,options={"gtol":1e-8,"maxiter":2000,"ftol":1e-15} if method=="L-BFGS-B" else {"gtol":1e-7,"maxiter":2000})
    assert np.max(np.abs(grad(r.x)))<2e-4,(r.message,np.max(np.abs(grad(r.x))))
    return mu,sd,r.x

def predict(model,x):
    mu,sd,b=model
    return expit(b[0]+((np.array(x)-mu)/sd)@b[1:])

def score(events,train_pool=None,method="L-BFGS-B"):
    train_pool=events if train_pool is None else train_pool
    allpred=[];slopes={}
    for day in sorted({e["day"] for e in events}):
        tr=[e for e in train_pool if e["day"]!=day];te=[dict(e) for e in events if e["day"]==day]
        m0,m1,mnull=fit(tr,13,method),fit(tr,14,method),fit(tr,0,method)
        slopes[day]=m1[-1][-1]
        for e in te:
            e.update(p0=float(predict(m0,e["x"][:13])),p1=float(predict(m1,e["x"])),
                     intercept=float(predict(mnull,[])),shift="")
        strata=defaultdict(list)
        for e in te:strata[e["rec"]].append(e)
        for group in strata.values():
            if len(group)<2:continue
            for e,donor in zip(group,group[-1:]+group[:-1]):
                e["shift"]=float(predict(m1,e["x"][:13]+[donor["x"][-1]]))
        allpred.extend(te)
    return allpred,slopes

def daily(events,cols=("intercept","p0","p1")):
    groups=defaultdict(list)
    for e in events:groups[e["day"]].append(e)
    vals={}
    for day,gg in sorted(groups.items()):
        vals[day]=[np.mean([(e[col]-e["y"])**2 for e in gg]) for col in cols]
    return vals

def report(events,label,cols=("intercept","p0","p1")):
    if not events:print(label,"NONE");return
    scores=daily(events,cols);means=np.mean(list(scores.values()),axis=0)
    print(label,"n",len(events),"dates",len(scores),"B",sum(e["y"] for e in events),"equal-date",*means,
          "pooled",*[np.mean([(e[col]-e["y"])**2 for e in events]) for col in cols])
    if len(cols)==3:print("gain",means[1]-means[2],"date wins",sum(x[1]>x[2] for x in scores.values()))

def prefix_check(groups, features, details):
    # Reconstruct each issued decision after removing ALL later annotated clicks and starts.
    rec_lookup={c.row:(rec,c) for rec,marks in groups.items() for c in marks}
    for cue,f in features.items():
        rec,a=rec_lookup[cue]
        t=a.third
        truncated=[Mark(c.row,c.rec,c.role,tuple(p for p in c.clicks if p<=t))
                   for c in groups[rec] if c.t<=t]
        check={}
        build({rec:truncated},check)
        assert check[cue]==f,cue
    print("Future truncation preserved all issued feature arrays",len(features))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path);parser.add_argument("--details",type=Path,required=True)
    arg=parser.parse_args()
    groups=load(arg.source);features={}
    events,counts,details=build(groups,features)
    prefix_check(groups,features,details)
    primary=[e for e in events if e["tag"] in PRIMARY]
    alt=[e for e in events if e["tag"] not in PRIMARY]
    for tag in sorted(counts):print("counts",tag,TAGS[tag],"primary" if tag in PRIMARY else "alternate",dict(counts[tag]))
    agg=sum((counts[t] for t in PRIMARY),Counter())
    print("PRIMARY_COUNTS",dict(agg))
    if len(primary)<100 or len({e["day"] for e in primary})<5:
        print("INCONCLUSIVE support")
        predicted=[]
    else:
        predicted,slopes=score(primary)
        report(predicted,"PRIMARY")
        if alt:
            altpred,_=score(alt,primary);report(altpred,"ALTERNATE VIEW (same fits, not independent)")
        report([e for e in predicted if e["margin"]>.1],"100ms guard")
        report([e for e in predicted if e["day"] in DEV],"Development crossfits")
        report([e for e in predicted if e["day"] not in DEV],"Spent later crossfits")
        report([e for e in predicted if e["shift"]!=""],"Rotation",("p0","shift","p1"))
        ds=daily(predicted)
        for day,row in ds.items():print("date",day,"n",sum(e["day"]==day for e in predicted),"slope",slopes[day],"scores",*row)
        print("positive coefficient",sum(v>0 for v in slopes.values()),"of",len(slopes))
        largest=max(Counter(e["day"] for e in predicted).items(),key=lambda x:(x[1],x[0]))[0]
        omit,_=score([e for e in primary if e["day"]!=largest]);report(omit,"Omit + refit "+largest)
        delta=np.array([v[1]-v[2] for v in ds.values()])
        rng=np.random.default_rng(1330);boot=np.mean(rng.choice(delta,(10000,len(delta)),replace=True),axis=1)
        print("date resampling 2.5/97.5",np.quantile(boot,[.025,.975]))
        for y in (0,1):
            ex=max((e for e in predicted if e["y"]==y),key=lambda e:(e["p1"]-y)**2-(e["p0"]-y)**2)
            print("counterexample",ex["day"],ex["cue"],ex["target"],ex["y"],ex["p0"],ex["p1"],ex["margin"])
    lookup={e["cue"]:e for e in predicted}
    for d in details:
        if d["cue"] in lookup:
            e=lookup[d["cue"]]
            for k in ("p0","p1","intercept","shift"):d[k]=e[k]
    with arg.details.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(details[0]));w.writeheader();w.writerows(details)

if __name__=="__main__":main()
