"""Exploratory bridge, not a reconstruction of #6 movement-conditioned fits."""
import argparse
import collections as C
import csv
import hashlib
import importlib.util
import itertools
import math
import sys
from pathlib import Path
from dataclasses import dataclass

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHA6 = "2bea8e9cf5f7ac3563fc9d8395ca2e8f76c26dd36da4aa968a29160a014d5bb6"
SHA9 = "5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015"

def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Bad input hash: {path.name}")

def module(path, name, sha):
    checked(path, sha)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

@dataclass(frozen=True)
class Case:
    day: str
    rec: str
    role: int
    prior: int
    cue: int
    target: int
    onset: float
    prev: float
    current: float
    incoming: float
    reduced: tuple
    parent9: tuple = ()

    @property
    def key(self):
        return self.day, self.prior, self.cue, self.target

def history(prior, cue, starts):
    recent = [(s,r) for s,r in starts if cue-16 <= s < cue]
    return cue-prior, sum(r==1 for s,r in recent), sum(r!=1 for s,r in recent)

def nine(src, p9):
    groups, _, claims = p9.load(src)
    events, gates, _, _ = p9.select(groups, p9.disputed_rows(claims))
    assert len(events)==54
    rows=[]
    for e in events:
        prev=e.history[1]
        rows.append(Case(e.day,e.rec,e.cue.role,prev.row,e.cue.row,e.target.row,
                         e.cue.start, math.exp(prev.logspan), math.exp(e.y),
                         math.exp(e.cue.logspan),
                         history(prev.start,e.cue.start,[(c.start,c.role) for c in groups[e.rec]]),
                         e.features))
    print("PR9 GATES", dict(gates))
    return rows, events

def six_inventory(src, p6):
    calls=C.defaultdict(list)
    included={tag for tags in p6.TAGS.values() for tag in p6.views(tags)}
    with src.open(newline="", encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag=r["REC"][2:6]
            if tag not in included: continue
            start=round(float(r["TsTo"])*p6.SECOND)
            gaps=[round(float(r[f"ICI{k}"])*p6.SECOND) for k in range(1,int(r["nClicks"]))]
            assert all(g>0 for g in gaps)
            calls[tag].append(p6.Call(i,r["REC"],int(r["Whale"]),tuple(itertools.accumulate(gaps,initial=start))))
    disputed=set()
    for tags in p6.TAGS.values():
        for tag in p6.views(tags):
            for a in calls[tag]:
                if a.role==1 and len(a.times)>=5 and any(
                    b.role==1 and len(b.times)>=5 and p6.alike(a,b)
                    for other in p6.views(tags) if other!=tag for b in calls[other]):
                    disputed.add(a.row)
    return calls,disputed

def six(src,p6):
    calls,disputed=six_inventory(src,p6)
    # The only change to the pinned selector: availability of motion is not a
    # requirement; pass EMPTY motion, never fabricated numbers. Do not use any
    # of its feature outputs in the bridge.
    original=p6.movement
    p6.movement=lambda *_: []
    rows=[]; logs={}
    try:
        for day,tags in p6.TAGS.items():
            tag=tags[0]
            trials,log=p6.select(day,tag,calls,{tag:None},disputed)
            logs.update(log)
            for e in trials:
                k=p6.SECOND
                rows.append(Case(day,e.cue.rec,e.cue.role,e.previous.row,e.cue.row,e.target.row,
                                 e.cue.start/k,e.previous.span/1000,e.target.span/1000,e.cue.span/1000,
                                 history(e.previous.start/k,e.cue.start/k,
                                         [(c.start/k,c.role) for c in calls[tag] if c.rec==e.cue.rec])))
    finally:
        p6.movement=original
    print("PR6 PROJECTION GATES",dict(sorted(C.Counter(logs.values()).items())),
          "disputed rows",len(disputed))
    return rows

def design(rows, family, scale, change):
    log=scale=="log"
    f=math.log if log else float
    x=[]
    for r in rows:
        if family=="reduced":
            x.append([f(r.prev),*r.reduced,f(r.incoming)])
        else:
            features=list(r.parent9)
            if not log:
                for i in (0,1,2,7): features[i]=math.exp(features[i])
            x.append(features)
    x=np.array(x)
    prior=np.array([f(r.prev) for r in rows]); y=np.array([f(r.current) for r in rows])
    return x,y-(prior if change else 0),prior

def solve(train,y,alpha):
    mu=train.mean(axis=0);sd=train.std(axis=0);sd=np.where(sd>1e-12,sd,1)
    z=(train-mu)/sd
    beta=np.linalg.solve(z.T@z+alpha*np.eye(z.shape[1]),z.T@(y-y.mean()))
    return mu,sd,y.mean(),beta

def predict(fit,x):
    mu,sd,ym,beta=fit
    return ym+(x-mu)/sd@beta

def equaldate(err,dates,mask=None):
    if mask is None: mask=np.ones(len(dates),bool)
    return np.mean([err[mask & (dates==d)].mean() for d in sorted(set(dates[mask]))])

def bridge(rows,family,scale,change,alpha,solver=solve):
    x,y,prior=design(rows,family,scale,change)
    n=len(rows); dates=np.array([r.day for r in rows])
    assert len(set(dates))>=4
    linear=np.empty((3,n));linear[2]=np.nan
    slopes={}; folds={}
    for day in sorted(set(dates)):
        tst=dates==day; tr=~tst
        m0=solver(x[tr,:-1],y[tr],alpha)
        m1=solver(x[tr],y[tr],alpha)
        slopes[day]=m1[-1][-1]
        linear[0,tst]=predict(m0,x[tst,:-1])
        linear[1,tst]=predict(m1,x[tst])
        groups=C.defaultdict(list)
        for i in np.flatnonzero(tst):
            groups[rows[i].rec,rows[i].role].append(i)
        for ids in groups.values():
            if len(ids)<2:continue
            ids.sort(key=lambda i:(rows[i].onset,rows[i].cue))
            decoy=x[ids].copy()
            decoy[:,-1]=x[ids[1:]+ids[:1],-1]
            linear[2,ids]=predict(m1,decoy)
    absolute=linear+(prior if change else 0)
    physical=np.exp(absolute) if scale=="log" else absolute
    truth=np.array([r.current for r in rows])
    errors=abs(physical-truth)*1000
    persistence=abs(np.array([r.prev for r in rows])-truth)*1000
    metrics=[equaldate(e,dates) for e in (errors[0],errors[1],persistence)]
    largest=max(sorted(set(dates)),key=lambda d:(dates==d).sum())
    omission=[equaldate(e,dates,dates!=largest) for e in (errors[0],errors[1],persistence)]
    mask=np.isfinite(errors[2])
    rotation=[equaldate(errors[j],dates,mask) for j in (1,2)] if mask.any() else [float("nan")]*2
    for d in sorted(set(dates)):
        maskd=dates==d
        folds[d]=(int(maskd.sum()),errors[0,maskd].mean(),errors[1,maskd].mean(),
                  persistence[maskd].mean(),slopes[d])
    return dict(slopes=slopes,folds=folds,linear=linear,absolute=absolute,
                physical=physical,metrics=metrics,omission=omission,omitted_date=largest,
                rotation=rotation,rotation_n=int(mask.sum()),nonpositive=np.sum(physical[:2]<=0,axis=1),
                date_wins=sum(v[2]<v[1] for v in folds.values()),errors=errors)

def cases_summary(rows, label):
    print("COHORT",label,len(rows),"dates",len({r.day for r in rows}),
          "REC",len({r.rec for r in rows}),"counts",dict(sorted(C.Counter(r.day for r in rows).items())),
          "role counts",dict(sorted(C.Counter(r.role for r in rows).items())))
    assert len({r.key for r in rows})==len(rows)

def run(args):
    checked(args.dialogues,SHA)
    p9=module(args.pr9,"bridge_pr9",SHA9);p6=module(args.pr6,"bridge_pr6",SHA6)
    r9,events=nine(args.dialogues,p9);r6=six(args.dialogues,p6)
    cases_summary(r9,"PR9");cases_summary(r6,"PR6-acoustic")
    left={r.key for r in r9};right={r.key for r in r6}
    print("OVERLAP",len(left&right),"only9",len(left-right),"only6",len(right-left),
          "date breakdown",dict(sorted(C.Counter(k[0] for k in left&right).items())))
    results={}
    for label,rows,family in [("9",r9,"reduced"),("6-proxy",r6,"reduced"),("9-parent",r9,"parent")]:
        for scale,change,alpha in itertools.product(("log","raw"),(False,True),(1,10)):
            s=bridge(rows,family,scale,change,alpha)
            key=label,scale,"change" if change else "absolute",alpha;results[key]=s
            print("FIT",*key,"POS",sum(x>0 for x in s["slopes"].values()),"/",len(s["slopes"]),
                  "MAE",*[f"{x:.5f}" for x in s["metrics"]],"datewins",s["date_wins"],
                  "omit",s["omitted_date"],*[f"{x:.5f}" for x in s["omission"]],
                  "rot",s["rotation_n"],*[f"{x:.5f}" for x in s["rotation"]],
                  "nonpositive",*s["nonpositive"])
            for d,vals in s["folds"].items():
                print("DATE",*key,d,vals[0],*[f"{x:.9f}" for x in vals[1:]])
            if key[1:]==("raw","change",10) and family=="reduced":
                i=int(np.argmax(s["errors"][1]-s["errors"][0]))
                print("COUNTEREXAMPLE",label,rows[i].key,"actual",rows[i].current,
                      "prior",rows[i].prev,"cue",rows[i].incoming,
                      "baseline/cue",s["physical"][:2,i])
    # Original log/absolute lambda=1 is the exact published feature design.
    parent,coeff=p9.evaluate(events)
    lookup={r["target"]:r for r in parent}
    pr=results["9-parent","log","absolute",1]
    assert max(abs(coeff[d]-pr["slopes"][d]) for d in coeff)<1e-8
    for j,row in enumerate(r9):
        old=lookup[row.target]
        assert abs(old["baseline"]-pr["absolute"][0,j])<1e-8
        assert abs(old["enhanced"]-pr["absolute"][1,j])<1e-8
    print("PR9 EXACT REPLAY",*[p9.rmse(parent,k) for k in ("baseline","enhanced","persistence")])
    majority=lambda s,positive: sum((v>0 if positive else v<0) for v in s["slopes"].values())>len(s["slopes"])/2
    h1=all(majority(results["9-parent","log","absolute",a],False) and
           majority(results["9-parent","raw","absolute",a],True) for a in (1,10))
    h2=all(majority(results["9","raw","change",a],False) and
           majority(results["6-proxy","raw","change",a],True) for a in (1,10))
    print("H1 scale alone",h1,"H2 selection alone",h2)
    return r9,r6,results

def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("dialogues","pr6","pr9"):p.add_argument("--"+name,type=Path,required=True)
    return p.parse_args()

if __name__=="__main__":
    run(arguments())
