#!/usr/bin/env python3
"""Frozen unknown-count coda reconstruction. Only aggregates leave the source."""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import itertools as it
import json
import math
from pathlib import Path
import numpy as np

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAD = {5092,5111,5528,6319,6371,6627,6629,7497,8078,8305,8315,8563}
ARMS = ("intact","erase1","erase2","erase3","false1","edge1")
MODELS = ("identity","ordered","shuffled","grid")
SIGMA = .02
PENALTY = 2.
TOL = 1e-10
MATCH = .025
LOSS_TICKS = math.lcm(*range(4,11))  # 2520: exact normalized event-loss units


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def read(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == SHA
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    keys = collections.Counter(int(r["codaNUM2018"]) for r in rows)
    out, rejected = [], collections.Counter()
    for r in rows:
        k = int(r["codaNUM2018"])
        if keys[k] != 1 or not 1 <= k <= 8878 or k in BAD:
            rejected["key"] += 1
            continue
        try:
            date = dt.datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date().isoformat()
            n = int(r["nClicks"])
            if not 4 <= n <= 10:
                rejected["count"] += 1
                continue
            if "NOISE" in r["CodaType"].upper():
                rejected["noise"] += 1
                continue
            gaps = np.array([float(r[f"ICI{i}"]) for i in range(1,n)])
            if not np.all(np.isfinite(gaps)) or np.any(gaps < .015):
                rejected["gap"] += 1
                continue
        except (ValueError, KeyError):
            rejected["parse"] += 1
            continue
        points = np.r_[0., np.cumsum(gaps)]
        points /= points[-1]
        out.append((k,date,n,points))
    train = [r for r in out if r[0] <= 4930]
    test = [r for r in out if r[0] > 4930]
    assert set(r[1] for r in train).isdisjoint(r[1] for r in test)
    assert len(test) >= 500 and len({r[1] for r in test}) >= 8
    return train, test, dict(rejected)


def templates(train, model):
    for n in range(4,11):
        if model == "grid":
            yield n, 0, np.linspace(0,1,n)
            continue
        candidates = sorted((r for r in train if r[2] == n),
                            key=lambda r:(digest(f"train:{r[0]}"),r[0]))[:150]
        for k,_,_,p in candidates:
            if model == "shuffled":
                gaps = np.random.default_rng(20261227+k).permutation(np.diff(p))
                p = np.r_[0.,np.cumsum(gaps)]
                p /= p[-1]
            yield n,k,p


def bank(train, model):
    by_m = collections.defaultdict(list)
    for n,k,p in templates(train,model):
        for d in range(min(3,n-2)+1):
            for deleted in it.combinations(range(n),d):
                kept = np.array([i for i in range(n) if i not in deleted])
                v = p[kept]
                z = (v-v[0])/(v[-1]-v[0])
                by_m[n-d].append((z[1:-1],p,kept,k,d))
    return {m:(np.array([r[0] for r in rs]), np.array([r[4]*PENALTY for r in rs]),rs)
            for m,rs in by_m.items()}


def corrupt(k,p,arm):
    n=len(p)
    if arm.startswith("erase"):
        d=int(arm[-1])
        if n-2<d:
            return None
        drop=sorted(range(1,n-1),key=lambda j:(digest(f"erase:{k}:{j}"),j))[:d]
        return np.delete(p,drop)
    if arm=="false1":
        j=int(np.argmax(np.diff(p)))
        f=.1+.8*int(digest(f"false:{k}")[:8],16)/(2**32-1)
        return np.insert(p,j+1,p[j]+f*(p[j+1]-p[j]))
    if arm=="edge1":
        return p[1:] if int(digest(f"edge:{k}")[:2],16)%2==0 else p[:-1]
    return p.copy()


def reconstruct(obs, p, kept):
    v=p[kept]
    pred=np.interp(p,v,obs)
    left=p<v[0]; right=p>v[-1]
    pred[left]=obs[0]+(p[left]-v[0])*(obs[1]-obs[0])/(v[1]-v[0])
    pred[right]=obs[-1]+(p[right]-v[-1])*(obs[-1]-obs[-2])/(v[-1]-v[-2])
    return pred


def decode(cases, banks):
    """Batch candidates by observed retained count; only input is observed marks."""
    by_m=collections.defaultdict(list)
    best=[None]*len(cases)
    for i,(_,_,_,_,obs) in enumerate(cases):
        for remove in [-1]+list(range(1,len(obs)-1)):
            kept=obs if remove<0 else np.delete(obs,remove)
            m=len(kept)
            if m not in banks:
                continue
            z=(kept-kept[0])/(kept[-1]-kept[0])
            by_m[m].append((i,remove,kept,z[1:-1]))
    for m,queries in sorted(by_m.items()):
        vectors,penalties,items=banks[m]
        denom=2*SIGMA**2
        for start in range(0,len(queries),96):
            q=queries[start:start+96]
            z=np.array([r[3] for r in q])
            if m==2:
                scores=np.broadcast_to(penalties,(len(q),len(items))).copy()
            else:
                # Direct squared differences avoid BLAS floating-status warnings.
                scores=np.zeros((len(q),len(items)))
                for col in range(m-2):
                    scores+=(z[:,col,None]-vectors[None,:,col])**2
                scores=scores/denom+penalties
            scores+=np.array([PENALTY*(r[1]>=0) for r in q])[:,None]
            minima=np.min(scores,axis=1)
            idx=np.argmax(scores <= minima[:,None]+TOL,axis=1)
            for a,(i,remove,obs,_) in enumerate(q):
                j=int(idx[a]); value=float(scores[a,j])
                old=best[i]
                if old is not None and (value>old[0]+TOL or (abs(value-old[0])<=TOL and remove>=old[1])):
                    continue
                _,p,kept,key,d=items[j]
                best[i]=(value,remove,reconstruct(obs,p,kept),int(key),list(map(int,kept)),int(d))
    assert all(x is not None for x in best)
    return best


def metrics(truth,pred,obs):
    i=j=hit=0
    while i<len(truth) and j<len(pred):
        if abs(truth[i]-pred[j])<=MATCH:
            hit+=1;i+=1;j+=1
        elif truth[i]<pred[j]:
            i+=1
        else:
            j+=1
    fp=len(pred)-hit; fn=len(truth)-hit
    return [(fp+fn)/len(truth),int(fp+fn==0),int(len(pred)==len(truth)),
            int(len(pred)!=len(obs) or not np.allclose(pred,obs,rtol=0,atol=1e-10)),fp,fn]


def summarize(cases, vals):
    names=("loss","exact","count","modified","fp","fn")
    # equal date mean for inference, pooled quantities also reported
    out={}
    for arm in ARMS:
        sub=[i for i,c in enumerate(cases) if c[3]==arm]
        dates=sorted({cases[i][1] for i in sub})
        out[arm]={"n":len(sub),"dates":len(dates),"day":{},"pooled":{},"equal_date":{},"comparisons":{},"count_strata":{},"year":{},"day_loss_ticks":{}}
        o=out[arm]
        for model in MODELS:
            a=np.array(vals[model])
            day=np.array([a[[i for i in sub if cases[i][1]==date]].mean(axis=0) for date in dates])
            o["day"][model]={date:dict(zip(names,map(float,s))) for date,s in zip(dates,day)}
            o["day_loss_ticks"][model]={date:sum((int(vals[model][i][4])+int(vals[model][i][5]))*
                    (LOSS_TICKS//cases[i][2]) for i in sub if cases[i][1]==date) for date in dates}
            for year in sorted({d[:4] for d in dates}):
                yd=[i for i,d in enumerate(dates) if d.startswith(year)]
                yi=[i for i in sub if cases[i][1].startswith(year)]
                y=o["year"].setdefault(year,{"dates":len(yd),"codas":len(yi),"equal_date":{},"pooled":{}})
                y["equal_date"][model]=dict(zip(names,map(float,day[yd].mean(axis=0))))
                y["pooled"][model]=dict(zip(names,map(float,a[yi].mean(axis=0))))
            o["equal_date"][model]=dict(zip(names,map(float,day.mean(axis=0))))
            o["pooled"][model]=dict(zip(names,map(float,a[sub].mean(axis=0))))
            o["count_strata"][model]={str(n):dict(n=len(ix),**dict(zip(names,map(float,a[ix].mean(axis=0)))))
                for n in sorted({cases[i][2] for i in sub}) if (ix:=[i for i in sub if cases[i][2]==n])}
        o["day_n"]={date:sum(cases[i][1]==date for i in sub) for date in dates}
        for rival in ("identity","shuffled","grid"):
            ticks=np.array([o["day_loss_ticks"][rival][d]-o["day_loss_ticks"]["ordered"][d] for d in dates],dtype=np.int64)
            diff=ticks/np.array([LOSS_TICKS*o["day_n"][d] for d in dates],dtype=np.int64)
            boot=diff[np.random.default_rng(20261228).integers(0,len(diff),(10000,len(diff)))].mean(axis=1)
            lo,hi=np.quantile(boot,[.025,.975])
            loo=[float(np.delete(diff,i).mean()) for i in range(len(diff))]
            base=o["equal_date"][rival]["loss"]
            o["comparisons"][rival]={"gain":float(diff.mean()/base) if base else None,
                "difference":float(diff.mean()),"ci95":[float(lo),float(hi)],"positive_dates":int(np.sum(ticks>0)), "tied_dates":int(np.sum(ticks==0)), "negative_dates":int(np.sum(ticks<0)),
                "leave_one_date_out":[min(loo),max(loo)]}
    return out


def run(path):
    tr,te,rejected=read(path)
    cases=[]; truths=[]
    for k,date,n,p in sorted(te,key=lambda r:r[0]):
        for arm in ARMS:
            o=corrupt(k,p,arm)
            if o is None: continue
            # Absolute origin is arbitrary. Keep offset only for evaluator.
            # Decode receives observed relative span, not the original time origin.
            scale=o[-1]-o[0]
            cases.append((k,date,n,arm,(o-o[0])/scale))
            truths.append((p,o[0],scale))
    groups={}
    for i,c in enumerate(cases):
        groups.setdefault((c[1],c[2]),c[0])
    samplekeys={groups[g] for g in sorted(groups)[:12]}
    sample=[]; vals={}
    for model in MODELS:
        print("decoding",model,flush=True)
        predictions=[(0,-1,c[-1],0,[],0) for c in cases] if model=="identity" else decode(cases,bank(tr,model))
        vals[model]=[]
        for i,(c,b) in enumerate(zip(cases,predictions)):
            p,offset,scale=truths[i]
            pred=b[2]*scale+offset; observed=c[-1]*scale+offset
            v=metrics(p,pred,observed)
            vals[model].append(v)
            if c[0] in samplekeys:
                sample.append(dict(key=c[0],arm=c[3],model=model,chosen=b[3],retained=b[4],removed_observed=b[1],score=b[0],metrics=v))
    arms=summarize(cases,vals)
    passed=all(arms[a]["comparisons"][r]["gain"]>=.1 and arms[a]["comparisons"][r]["ci95"][0]>0
               for a in ("erase1","erase2") for r in ("identity","shuffled")) and arms["intact"]["equal_date"]["ordered"]["modified"]<=.1
    return dict(input_sha256=SHA,train_n=len(tr),test_n=len(te),train_dates=sorted({r[1] for r in tr}),
                test_dates=sorted({r[1] for r in te}),rejected=rejected,armpanels=arms,primary_gate=passed,
                template_counts={str(n):sum(1 for _ in [r for r in tr if r[2]==n][:150]) for n in range(4,11)},
                sample=sample)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("input");ap.add_argument("--output",required=True)
    a=ap.parse_args()
    out=run(a.input)
    Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    for arm,r in out["armpanels"].items():
        print(arm,r["n"],{m:round(r["equal_date"][m]["loss"],4) for m in MODELS})
    print("gate",out["primary_gate"],"train",out["train_n"],"test",out["test_n"])
