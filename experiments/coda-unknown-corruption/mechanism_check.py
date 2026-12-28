#!/usr/bin/env python3
"""Independent source/filter, scalar candidate search, DP matching and summary audit."""
import csv, datetime, hashlib, itertools, json, math, statistics, sys
from collections import Counter, defaultdict
import numpy as np

source, original, result=sys.argv[1:]
out=json.load(open(result));ref=json.load(open(original))
assert hashlib.sha256(open(source,"rb").read()).hexdigest()==out["input_sha256"]==ref["input_sha256"]
rows=list(csv.DictReader(open(source,encoding="utf-8-sig")));counts=Counter(int(r["codaNUM2018"]) for r in rows)
bad={5092,5111,5528,6319,6371,6627,6629,7497,8078,8305,8315,8563}
train=[];test=[]
def h(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
for r in rows:
    k=int(r["codaNUM2018"]);n=int(r["nClicks"])
    if k in bad or counts[k]!=1 or not 1<=k<=8878 or not 4<=n<=10 or "NOISE" in r["CodaType"].upper():continue
    try:
        date=datetime.datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").date().isoformat()
        gaps=[float(r["ICI"+str(j)]) for j in range(1,n)]
        if any(not math.isfinite(x) or x<.015 for x in gaps):continue
    except (ValueError,KeyError):continue
    p=list(itertools.accumulate([0.]+gaps));p=[x/p[-1] for x in p]
    (train if k<=4930 else test).append((k,date,n,p,r["CodaType"]))
assert len(train)==out["train_n"] and len(test)==out["test_n"]
assert not ({r[1] for r in train}&{r[1] for r in test})
truth={r[0]:r[3] for r in test}
policies=["".join(map(str,p)) for p in itertools.product((0,1),repeat=3)]
arms=["erase1","erase2","erase3"]
models=["ordered","shuffled","grid","count_median","type_mean"]
names=["loss","exact","count","modified","fp","fn"]
def close(a,b,t=1e-8):assert abs(a-b)<t,(a,b)
def make_bank(model):
    profiles=[];pid=0
    for n in range(4,11):
        cand=[r for r in train if r[2]==n]
        if model=="grid":profiles.append((0,n,[i/(n-1) for i in range(n)]))
        elif model=="count_median":
            pid+=1; profiles.append((pid,n,[statistics.median(r[3][i] for r in cand) for i in range(n)]))
        elif model=="type_mean":
            for t in sorted({r[4] for r in cand}):
                sub=[r for r in cand if r[4]==t]
                if len(sub)<10:continue
                pid+=1;profiles.append((pid,n,[statistics.mean(r[3][i] for r in sub) for i in range(n)]))
        else:
            for k,_,n,p,_ in sorted(cand,key=lambda r:(h("train:"+str(r[0])),r[0]))[:150]:
                if model=="shuffled":
                    g=[p[i+1]-p[i] for i in range(n-1)]
                    perm=np.random.default_rng(20261227+k).permutation(g)
                    p=list(itertools.accumulate([0.]+list(perm)));p=[x/p[-1] for x in p]
                profiles.append((k,n,p))
    bank=defaultdict(list)
    for k,n,p in profiles:
        for d in range(min(3,n-2)+1):
            for removed in itertools.combinations(range(n),d):
                kept=[i for i in range(n) if i not in removed]
                left=p[kept[0]];span=p[kept[-1]]-left
                v=[(p[i]-left)/span for i in kept[1:-1]]
                bank[len(kept)].append((k,n,p,kept,v,d))
    return bank,len(profiles)
def observed(key,p,k):
    dropped=set(sorted(range(1,len(p)-1),key=lambda j:(h("erase:%d:%d"%(key,j)),j))[:k])
    return [v for j,v in enumerate(p) if j not in dropped]

def choose_all(obs,n,bank):
    best={a:None for a in policies}
    for rm in [-1]+list(range(1,len(obs)-1)):
        o=[v for j,v in enumerate(obs) if j!=rm]
        first=o[0];span=o[-1]-first;z=[(v-first)/span for v in o[1:-1]]
        options=[]
        for key,nn,p,keep,v,d in bank.get(len(o),[]):
            cost=sum((a-b)**2 for a,b in zip(z,v))/(2*.02**2)+2*(d+(rm>=0))
            options.append((cost,nn==n,keep[0]==0 and keep[-1]==nn-1,key,p,keep))
        for C,E in itertools.product((0,1),repeat=2):
            valid=[r for r in options if (not C or r[1]) and (not E or r[2])]
            if not valid:continue
            val=min(r[0] for r in valid)
            cost,_,_,key,p,keep=next(r for r in valid if r[0]<=val+1e-10)
            for F in (0,1):
                if F and rm>=0:continue
                pol=f"{C}{E}{F}";old=best[pol]
                if old is None or cost<old[0]-1e-10:best[pol]=(cost,rm,key,p,keep,o)
    return best
def reconstruct(b,obs):
    if b is None:return obs,None,None,[],None
    val,rm,k,p,keep,o=b;pred=[]
    for j in range(len(p)):
        if j in keep:pred.append(o[keep.index(j)]);continue
        hi=max(1,next((i for i,x in enumerate(keep) if x>j),len(keep)-1));lo=hi-1
        a,b=p[keep[lo]],p[keep[hi]]
        pred.append(o[lo]+(p[j]-a)/(b-a)*(o[hi]-o[lo]))
    return pred,val,k,keep,rm
def match(t,p):
    m=[[0]*(len(p)+1) for _ in range(len(t)+1)]
    for i,x in enumerate(t,1):
        for j,y in enumerate(p,1):
            m[i][j]=max(m[i-1][j],m[i][j-1],m[i-1][j-1]+int(abs(x-y)<=.025))
    return m[-1][-1]

checks=0
groups={}
for key,date,n,_,_ in sorted(test):
    groups.setdefault((date,n),key)
samplekeys={groups[g] for g in sorted(groups)[:6]}
for model in models:
    print("scalar replay",model,flush=True)
    bank,num=make_bank(model);assert num==out["template_counts"][model]
    lookup={(r["key"],r["arm"],r["policy"]):r for r in out["sample"] if r["model"]==model}
    for key in sorted(samplekeys):
        p=truth[key]
        for arm in arms:
            k=int(arm[-1])
            if len(p)-2<k:continue
            obs=observed(key,p,k);b=choose_all(obs,len(p),bank)
            for pol in policies:
                r=lookup[(key,arm,pol)]
                pred,val,template,keep,rm=reconstruct(b[pol],obs)
                assert (template,keep,rm)==(r["template"],r["kept"],r["removed"]),(model,pol,key,r,template,keep,rm)
                if val is None:assert r["score"] is None
                else:close(val,r["score"])
                hit=match(p,pred);fp=len(pred)-hit;fn=len(p)-hit
                v=[(fp+fn)/len(p),int(fp+fn==0),int(len(pred)==len(p)),
                    int(len(pred)!=len(obs) or any(abs(x-y)>1e-10 for x,y in zip(pred,obs))),fp,fn]
                for x,y in zip(v,r["metrics"]):close(x,y)
                checks+=1
# Independent check of sufficient statistics, exact date signs and all bootstrap intervals.
agg=0
for arm in arms:
    kk=int(arm[-1]);eligible=[r for r in test if r[2]-2>=kk];ds=Counter(r[1] for r in eligible)
    base=out["identity"][arm]
    assert base["day_n"]==dict(ds) and base["n"]==len(eligible)
    for d in ds:assert base["ticks"][d]==sum(kk*(2520//r[2]) for r in eligible if r[1]==d)
    for model in models:
        b=out["banks"][model]
        if model in ["ordered","shuffled","grid"]:
            assert b["000"][arm]["ticks"]==ref["armpanels"][arm]["day_loss_ticks"][model]
        for pol in policies:
            p=b[pol][arm]
            assert p["day_n"]==dict(ds) and p["n"]==len(eligible)
            for d,n in ds.items():close(p["day"][d]["loss"],p["ticks"][d]/(2520*n));agg+=1
            for metric in names:
                close(statistics.mean(p["day"][d][metric] for d in ds),p["equal_date"][metric])
                close(sum(p["day"][d][metric]*ds[d] for d in ds)/len(eligible),p["pooled"][metric]);agg+=2
            close(sum(v["loss"]*v["n"] for v in p["count_strata"].values())/len(eligible),p["pooled"]["loss"]);agg+=1
            if pol=="111" and not p["fallback"]:
                close(p["equal_date"]["count"],1.);close(p["equal_date"]["fp"],p["equal_date"]["fn"]);agg+=2
            for other,comp in [(base,p["vs_identity"]),(b["000"][arm],p["vs_000"])]:
                ticks=[other["ticks"][d]-p["ticks"][d] for d in sorted(ds)]
                vals=[x/(2520*ds[d]) for d,x in zip(sorted(ds),ticks)]
                close(statistics.mean(vals),comp["gain"])
                assert (sum(x>0 for x in ticks),sum(x==0 for x in ticks),sum(x<0 for x in ticks))==(comp["wins"],comp["ties"],comp["losses"])
                boot=sorted(sum(vals[j] for j in ix)/len(vals) for ix in np.random.default_rng(20261228).integers(0,len(vals),(10000,len(vals))))
                def quantile(p):
                    x=p*(len(boot)-1);i=int(x);return boot[i]+(boot[i+1]-boot[i])*(x-i)
                close(quantile(.025),comp["ci95"][0]);close(quantile(.975),comp["ci95"][1])
                loo=[statistics.mean(vals[:j]+vals[j+1:]) for j in range(len(vals))]
                close(min(loo),comp["loo"][0]);close(max(loo),comp["loo"][1]);agg+=8
# Independently verify count x endpoint interactions for all banks/arms at both F levels.
for model in models:
    for arm in arms:
        for F in ("0","1"):
            a=out["banks"][model];ds=a["00"+F][arm]["day_n"]
            t=[a["10"+F][arm]["ticks"][d]+a["01"+F][arm]["ticks"][d]-a["00"+F][arm]["ticks"][d]-a["11"+F][arm]["ticks"][d] for d in sorted(ds)]
            vals=[v/(2520*ds[d]) for v,d in zip(t,sorted(ds))]
            c=out["count_endpoint_interactions"][model][arm][F]
            close(statistics.mean(vals),c["gain"])
            assert (sum(x>0 for x in t),sum(x==0 for x in t),sum(x<0 for x in t))==(c["wins"],c["ties"],c["losses"])
            boot=sorted(sum(vals[j] for j in ix)/len(vals) for ix in np.random.default_rng(20261228).integers(0,len(vals),(10000,len(vals))))
            def qt(p):
                x=p*(len(boot)-1);i=int(x);return boot[i]+(boot[i+1]-boot[i])*(x-i)
            close(qt(.025),c["ci95"][0]);close(qt(.975),c["ci95"][1])
            loo=[statistics.mean(vals[:j]+vals[j+1:]) for j in range(len(vals))]
            close(min(loo),c["loo"][0]);close(max(loo),c["loo"][1]);agg+=8
print(json.dumps({"input_verified":True,"split_verified":True,"scalar_cases_verified":checks,"aggregate_quantities_verified":agg,
                  "original_000_verified":True,"all_policies_verified":True},sort_keys=True))
