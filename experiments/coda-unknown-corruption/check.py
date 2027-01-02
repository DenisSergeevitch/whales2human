#!/usr/bin/env python3
"""Independent scalar replay of sampled cases and arithmetic of date aggregates."""
import csv
import datetime
import hashlib
import itertools
import json
import math
import sys
from collections import Counter
import numpy as np

def h(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def close(a,b):
    return abs(a-b)<1e-8

path, result_path = sys.argv[1:]
result = json.load(open(result_path))
assert hashlib.sha256(open(path,"rb").read()).hexdigest()==result["input_sha256"]
rows=list(csv.DictReader(open(path,encoding="utf-8-sig")))
cnt=Counter(int(r["codaNUM2018"]) for r in rows)
train=[];test=[]
bad={5092,5111,5528,6319,6371,6627,6629,7497,8078,8305,8315,8563}
for r in rows:
    k=int(r["codaNUM2018"]);n=int(r["nClicks"])
    if k in bad or cnt[k]!=1 or not 1<=k<=8878 or not 4<=n<=10 or "NOISE" in r["CodaType"].upper():continue
    try:
        date=datetime.datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").date().isoformat()
        g=[float(r["ICI"+str(j)]) for j in range(1,n)]
        if any(not math.isfinite(x) or x<.015 for x in g):continue
    except (ValueError,KeyError):continue
    p=list(itertools.accumulate([0.]+g));p=[x/p[-1] for x in p]
    (train if k<=4930 else test).append((k,date,n,p))
assert len(train)==result["train_n"] and len(test)==result["test_n"]
assert not ({r[1] for r in train}&{r[1] for r in test})
ref={r[0]:r[3] for r in test}

def make_observed(k,p,arm):
    if arm[:5]=="erase":
        erased=set(sorted(range(1,len(p)-1),key=lambda j:(h("erase:%d:%d"%(k,j)),j))[:int(arm[-1])])
        return [v for j,v in enumerate(p) if j not in erased]
    if arm=="edge1":
        return p[1:] if int(h("edge:"+str(k))[:2],16)%2==0 else p[:-1]
    if arm=="false1":
        j=max(range(len(p)-1),key=lambda i:p[i+1]-p[i])
        f=.1+.8*int(h("false:"+str(k))[:8],16)/4294967295
        return p[:j+1]+[p[j]+f*(p[j+1]-p[j])]+p[j+1:]
    return p[:]

def make_bank(model):
    banks={}
    for n in range(4,11):
        candidates=sorted([r for r in train if r[2]==n],key=lambda r:(h("train:"+str(r[0])),r[0]))[:150]
        if model=="grid":candidates=[(0,"",n,[j/(n-1) for j in range(n)])]
        for k,_,_,p in candidates:
            if model=="shuffled":
                gaps=[p[i+1]-p[i] for i in range(n-1)]
                order=np.random.default_rng(20261227+k).permutation(gaps)
                p=list(itertools.accumulate([0.]+list(order)));p=[x/p[-1] for x in p]
            for d in range(min(3,n-2)+1):
                for dropped in itertools.combinations(range(n),d):
                    keep=[i for i in range(n) if i not in dropped]
                    left=p[keep[0]];span=p[keep[-1]]-left
                    z=[(p[i]-left)/span for i in keep[1:-1]]
                    banks.setdefault(len(keep),[]).append((z,k,p,keep,d))
    return banks

def choose(obs,bank):
    best=None
    for remove in [-1]+list(range(1,len(obs)-1)):
        o=[v for j,v in enumerate(obs) if j!=remove]
        left=o[0];span=o[-1]-left
        z=[(v-left)/span for v in o[1:-1]]
        for x,key,p,keep,d in bank.get(len(o),[]):
            score=sum((a-b)**2 for a,b in zip(z,x))/(2*.02**2)+2*(d+(remove>=0))
            if best is None or score<best[0]-1e-10:
                best=(score,remove,key,p,keep,o)
    score,remove,key,p,keep,o=best
    pred=[]
    for j in range(len(p)):
        if j in keep:
            pred.append(o[keep.index(j)]);continue
        right=next((i for i,k in enumerate(keep) if k>j),len(keep)-1)
        right=max(1,right);left=right-1
        a,b=p[keep[left]],p[keep[right]]
        pred.append(o[left]+(p[j]-a)/(b-a)*(o[right]-o[left]))
    return score,remove,key,keep,pred

def match_dp(t,p):
    # LCS-style optimal matching; unlike scorer's linear greedy matcher.
    m=[[0]*(len(p)+1) for _ in range(len(t)+1)]
    for i,x in enumerate(t,1):
        for j,y in enumerate(p,1):
            m[i][j]=max(m[i-1][j],m[i][j-1],m[i-1][j-1]+int(abs(x-y)<=.025))
    return m[-1][-1]

checks=0
for model in ["identity","ordered","shuffled","grid"]:
    print("scalar replay",model,flush=True)
    bank={} if model=="identity" else make_bank(model)
    for r in result["sample"]:
        if r["model"]!=model:continue
        p=ref[r["key"]];o=make_observed(r["key"],p,r["arm"])
        if model=="identity":
            score,remove,key,keep,pred=0,-1,0,[],o
        else:
            score,remove,key,keep,pred=choose(o,bank)
        assert close(score,r["score"]), (r,score)
        assert (remove,key,keep)==(r["removed_observed"],r["chosen"],r["retained"]), (r,remove,key,keep)
        hit=match_dp(p,pred);fp=len(pred)-hit;fn=len(p)-hit
        v=[(fp+fn)/len(p),int(fp+fn==0),int(len(pred)==len(p)),
           int(len(pred)!=len(o) or any(abs(x-y)>1e-10 for x,y in zip(pred,o))),fp,fn]
        assert all(close(x,y) for x,y in zip(v,r["metrics"])), (r,v)
        checks+=1
# Independently verify all aggregate arithmetic, paired comparisons, bootstrap quantiles.
panels=result["armpanels"];aggregates=0
for arm,a in panels.items():
    expected=Counter(r[1] for r in test if arm!="erase3" or r[2]>=5)
    assert a["day_n"]==dict(expected) and a["n"]==sum(expected.values())
    for model,days in a["day"].items():
        for metric in a["equal_date"][model]:
            mean=sum(d[metric] for d in days.values())/len(days)
            weighted=sum(days[d][metric]*expected[d] for d in days)/sum(expected.values())
            assert close(mean,a["equal_date"][model][metric])
            assert close(weighted,a["pooled"][model][metric])
            aggregates+=2
    for model,days in a["day"].items():
        for d in days:
            assert abs(days[d]["loss"]*2520*expected[d]-a["day_loss_ticks"][model][d])<1e-6
            aggregates+=1
        for year,y in a["year"].items():
            yd=[d for d in days if d.startswith(year)]
            assert len(yd)==y["dates"] and sum(expected[d] for d in yd)==y["codas"]
            for metric in a["equal_date"][model]:
                eqmean=sum(days[d][metric] for d in yd)/len(yd)
                pooled=sum(days[d][metric]*expected[d] for d in yd)/y["codas"]
                assert close(eqmean,y["equal_date"][model][metric])
                assert close(pooled,y["pooled"][model][metric])
                aggregates+=2
    for rival,comp in a["comparisons"].items():
        ds=sorted(expected)
        ticks=[a["day_loss_ticks"][rival][d]-a["day_loss_ticks"]["ordered"][d] for d in ds]
        vals=[v/(2520*expected[d]) for d,v in zip(ds,ticks)]
        assert (sum(v>0 for v in ticks),sum(v==0 for v in ticks),sum(v<0 for v in ticks))==(comp["positive_dates"],comp["tied_dates"],comp["negative_dates"])
        aggregates+=3
        mean=sum(vals)/len(vals)
        assert close(mean,comp["difference"])
        if comp["gain"] is not None:assert close(mean/a["equal_date"][rival]["loss"],comp["gain"])
        loo=[(sum(vals)-x)/(len(vals)-1) for x in vals]
        assert close(min(loo),comp["leave_one_date_out"][0]) and close(max(loo),comp["leave_one_date_out"][1])
        rng=np.random.default_rng(20261228)
        boot=sorted(sum(vals[j] for j in ix)/len(vals) for ix in rng.integers(0,len(vals),(10000,len(vals))))
        def quantile(p):
            x=p*(len(boot)-1);i=int(x);return boot[i]+(boot[i+1]-boot[i])*(x-i)
        assert close(quantile(.025),comp["ci95"][0]) and close(quantile(.975),comp["ci95"][1])
        aggregates+=6
gate=all(panels[a]["comparisons"][r]["gain"]>=.1 and panels[a]["comparisons"][r]["ci95"][0]>0
         for a in ["erase1","erase2"] for r in ["identity","shuffled"]) and panels["intact"]["equal_date"]["ordered"]["modified"]<=.1
assert gate==result["primary_gate"]
print(json.dumps({"input_verified":True,"train_test_dates_disjoint":True,"scalar_cases_verified":checks,
                  "aggregate_quantities_verified":aggregates,"gate_verified":True}))
