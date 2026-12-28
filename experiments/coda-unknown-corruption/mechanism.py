#!/usr/bin/env python3
"""Exploratory C/E/F factorial, preserving T-4019 candidate rules."""
import argparse, csv, itertools, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import score as s

POLICIES=["".join(map(str,p)) for p in itertools.product((0,1),repeat=3)]
ARMS=["erase1","erase2","erase3"]
BANKS=["ordered","shuffled","grid","count_median","type_mean"]
NAMES=["loss","exact","count","modified","fp","fn"]
TICKS=2520

def profile_bank(tr,model,path):
    types={int(r["codaNUM2018"]):r["CodaType"] for r in csv.DictReader(open(path,encoding="utf-8-sig"))}
    groups=defaultdict(list)
    for k,_,n,p in tr:
        groups[(n,types[k] if model=="type_mean" else "")].append(p)
    profiles=[]
    for (n,t),ps in sorted(groups.items()):
        if model=="type_mean" and len(ps)<10:continue
        p=np.mean(ps,axis=0) if model=="type_mean" else np.median(ps,axis=0)
        assert np.all(np.diff(p)>0) and p[0]==0 and p[-1]==1
        profiles.append((n,len(profiles)+1,p))
    by_m=defaultdict(list)
    for n,key,p in profiles:
        for d in range(min(3,n-2)+1):
            for delete in itertools.combinations(range(n),d):
                kept=np.array([i for i in range(n) if i not in delete])
                v=p[kept];z=(v-v[0])/(v[-1]-v[0])
                by_m[n-d].append((z[1:-1],p,kept,key,d))
    return {m:(np.array([r[0] for r in rows]),np.array([r[4]*s.PENALTY for r in rows]),rows)
            for m,rows in by_m.items()},len(profiles)

def choose_policies(cases,bank):
    # Share every squared-distance evaluation across the 8 restrictions.
    queries=defaultdict(list)
    for i,(_,_,n,_,obs) in enumerate(cases):
        for rm in [-1]+list(range(1,len(obs)-1)):
            keep=obs if rm<0 else np.delete(obs,rm)
            m=len(keep)
            if m in bank:
                z=(keep-keep[0])/(keep[-1]-keep[0])
                queries[m].append((i,rm,keep,z[1:-1],n))
    chosen={policy:[None]*len(cases) for policy in POLICIES}
    for m,qs in sorted(queries.items()):
        v,pen,items=bank[m]
        sizes=np.array([len(r[1]) for r in items])
        interior=np.array([r[2][0]==0 and r[2][-1]==len(r[1])-1 for r in items])
        cols={(n,e):np.flatnonzero(((sizes==n) if n else np.ones(len(items),dtype=bool))&
                                   (interior if e else np.ones(len(items),dtype=bool)))
              for n in [0]+list(range(4,11)) for e in (0,1)}
        for start in range(0,len(qs),64):
            batch=qs[start:start+64];z=np.array([q[3] for q in batch])
            distances=np.zeros((len(batch),len(items)))
            for col in range(m-2):distances+=(z[:,col,None]-v[None,:,col])**2
            distances=distances/(2*s.SIGMA**2)+pen
            distances+=np.array([s.PENALTY*(q[1]>=0) for q in batch])[:,None]
            all_rows=np.arange(len(batch));ns=np.array([q[4] for q in batch])
            for C,E in itertools.product((0,1),repeat=2):
                for n in ([0] if not C else sorted(set(ns))):
                    idx=cols[(n,E)]
                    if not len(idx):continue
                    rows=all_rows if not C else np.flatnonzero(ns==n)
                    ss=distances[np.ix_(rows,idx)]
                    mn=ss.min(axis=1)
                    inds=idx[np.argmax(ss<=mn[:,None]+s.TOL,axis=1)]
                    for row,j in zip(rows,inds):
                        i,rm,obs,_,_=batch[int(row)];j=int(j);value=float(distances[row,j])
                        for F in (0,1):
                            if F and rm>=0:continue
                            pol=f"{C}{E}{F}";old=chosen[pol][i]
                            if old is not None and (value>old[0]+s.TOL or (abs(value-old[0])<=s.TOL and rm>=old[1])):continue
                            _,p,kept,key,d=items[j]
                            chosen[pol][i]=(value,rm,obs,p,kept,int(key))
    return chosen

def summarize(cases,vals,fall):
    o={}
    for arm in ARMS:
        indices=[i for i,r in enumerate(cases) if r[3]==arm]
        days=sorted({cases[i][1] for i in indices});days_ix={d:[i for i in indices if cases[i][1]==d] for d in days}
        a=np.array(vals); day={d:dict(zip(NAMES,map(float,a[ix].mean(axis=0)))) for d,ix in days_ix.items()}
        ticks={d:sum((int(vals[i][4])+int(vals[i][5]))*(TICKS//cases[i][2]) for i in ix) for d,ix in days_ix.items()}
        o[arm]={"n":len(indices),"dates":len(days),"day_n":{d:len(ix) for d,ix in days_ix.items()},"day":day,"ticks":ticks,
            "equal_date":{k:float(np.mean([day[d][k] for d in days])) for k in NAMES},"pooled":dict(zip(NAMES,map(float,a[indices].mean(axis=0)))),
            "fallback":sum(fall[i] for i in indices),
            "count_strata":{str(n):{"n":len(ix),"loss":float(a[ix,0].mean())} for n in sorted({cases[i][2] for i in indices})
                            if (ix:=[i for i in indices if cases[i][2]==n])}}
    return o

def contrast_ticks(tick,day_n):
    days=sorted(day_n)
    vals=[tick[d] for d in days]
    delta=np.array([v/(TICKS*day_n[d]) for d,v in zip(days,vals)])
    boot=delta[np.random.default_rng(20261228).integers(0,len(days),(10000,len(days)))].mean(axis=1)
    loo=[float(np.delete(delta,i).mean()) for i in range(len(days))]
    return {"gain":float(delta.mean()),"ci95":np.quantile(boot,[.025,.975]).tolist(),
            "wins":sum(v>0 for v in vals),"ties":sum(v==0 for v in vals),"losses":sum(v<0 for v in vals),
            "loo":[min(loo),max(loo)]}

def contrast(rival,model):
    assert rival["day_n"]==model["day_n"]
    tick={d:rival["ticks"][d]-model["ticks"][d] for d in model["day_n"]}
    return contrast_ticks(tick,model["day_n"])

def interactions(out):
    # Descriptive additive contrast of the two clues, conditional on F.
    result={}
    for model,panels in out["banks"].items():
        result[model]={}
        for arm in ARMS:
            result[model][arm]={}
            for F in ("0","1"):
                day_n=panels["00"+F][arm]["day_n"]
                ticks={d:panels["10"+F][arm]["ticks"][d]+panels["01"+F][arm]["ticks"][d]-
                         panels["00"+F][arm]["ticks"][d]-panels["11"+F][arm]["ticks"][d] for d in day_n}
                result[model][arm][F]=contrast_ticks(ticks,day_n)
    return result

def run(path,original):
    tr,te,_=s.read(path)
    cases=[];truths=[]
    for k,date,n,p in sorted(te,key=lambda r:r[0]):
        for arm in ARMS:
            o=s.corrupt(k,p,arm)
            if o is None:continue
            # Interior deletions preserve both endpoints, so observed scale is 1.
            scale=o[-1]-o[0];cases.append((k,date,n,arm,(o-o[0])/scale));truths.append((p,o[0],scale))
    groups={}
    for k,d,n,_,_ in cases:groups.setdefault((d,n),k)
    sample_keys={groups[x] for x in sorted(groups)[:6]}
    base=summarize(cases,[s.metrics(p,o*scale+offset,o*scale+offset) for (_,_,_,_,o),(p,offset,scale) in zip(cases,truths)],[0]*len(cases))
    out={"input_sha256":s.SHA,"train_n":len(tr),"test_n":len(te),"identity":base,"banks":{},"sample":[],"template_counts":{}}
    for model in BANKS:
        print("mechanism",model,flush=True)
        if model in ["ordered","shuffled","grid"]:
            bank=s.bank(tr,model);n_profile=sum(1 for _ in s.templates(tr,model))
        else:bank,n_profile=profile_bank(tr,model,path)
        out["template_counts"][model]=n_profile
        chosen=choose_policies(cases,bank);panels={}
        for pol in POLICIES:
            vals=[];fall=[]
            for i,(c,b) in enumerate(zip(cases,chosen[pol])):
                p,offset,scale=truths[i];obs=c[-1]
                if b is None:
                    pred=obs;fall.append(1);key,rm,kept,value=None,None,[],None
                else:
                    value,rm,o,template,kept,key=b
                    pred=s.reconstruct(o,template,kept);kept=list(map(int,kept));fall.append(0)
                v=s.metrics(p,pred*scale+offset,obs*scale+offset);vals.append(v)
                if c[0] in sample_keys:out["sample"].append({"key":c[0],"arm":c[3],"model":model,"policy":pol,
                           "template":key,"removed":rm,"kept":kept,"score":value,"metrics":v})
            panels[pol]=summarize(cases,vals,fall)
        for pol in POLICIES:
            for arm in ARMS:
                panel=panels[pol][arm]
                panel["vs_identity"]=contrast(base[arm],panel)
                panel["vs_000"]=contrast(panels["000"][arm],panel)
                if pol=="000" and model in ["ordered","shuffled","grid"]:
                    ref=original["armpanels"][arm]
                    assert panel["ticks"]==ref["day_loss_ticks"][model],(model,arm)
                    for name,v in panel["equal_date"].items():
                        assert abs(v-ref["equal_date"][model][name])<1e-10
        out["banks"][model]=panels
    out["count_endpoint_interactions"]=interactions(out)
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("input");ap.add_argument("original");ap.add_argument("--output",required=True);a=ap.parse_args()
    o=run(a.input,json.load(open(a.original)));Path(a.output).write_text(json.dumps(o,separators=(",",":"),sort_keys=True)+"\n")
    for model,panel in o["banks"].items():
        print(model)
        for policy,arms in panel.items():
            print(policy,[round(arms[a]["equal_date"]["loss"],5) for a in ARMS])
