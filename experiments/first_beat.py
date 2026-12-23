"""First-click forecasts. Run with the two public CSVs, see first-beat-plan.md."""
from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
import csv
from datetime import datetime
import hashlib
from itertools import accumulate, product
from pathlib import Path
import sys
from types import SimpleNamespace as Event

import numpy as np
import pandas as pd

S=10**9
L=10**7
DEV={"106","114","119","061","078","085","090"}
CUT={"061b":26830,"078a":35600,"085a":34260,"090b":32485,"106a":30655,
     "106b":32175,"114b":23390,"119a":33470,"119b":31620}
SOURCE="dswp-2014-2016-retagged-maor-2025.csv"
HASH={SOURCE:"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
      "clickspec.csv":"f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}
OWN="period elapsed due phase b4 b12 bclick prevchange has3".split()
SHARE=OWN+"a4 a12 a_age aperiod a_rate_lag current_lag recent_order".split()
ARRIVE=SHARE+"real on_due on_phase on_age".split()
BANDS=[f"band{i}" for i in range(8)]


def check(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=HASH[path.name]:
        raise ValueError(f"Unexpected version of {path.name}")


def load(d):
    check(d/SOURCE)
    days=defaultdict(set)
    events=defaultdict(list)
    marks=defaultdict(list)
    focal=defaultdict(list)
    with (d/SOURCE).open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag=r["Tag"][2:]
            day=datetime.strptime(r["Date"][-4:]+tag[:3],"%Y%j").date().isoformat()
            days[day].add(tag)
            t=round(float(r["TsTo"])*S)
            n=int(r["nClicks"])
            g=tuple(round(float(r[f"ICI{i}"])*S) for i in range(1,min(41,n)))
            times=list(accumulate(g,initial=t))
            role=int(r["Whale"])
            valid=r["Focal"] in ("0.0","1.0") and (role==1)==(r["Focal"]=="1.0")
            ipi=float(r["IPI1"] or 0)
            a=Event(t=t,uid=int(r["codaNUM2018"]),role=role,valid=valid,tag=tag,
                    day=day,rec=r["REC"],marks=times,ipi=ipi if 1<=ipi<=10 else np.nan,
                    g=g,dual=False,train_ok=(2<=n<=41 and min(g)>0))
            marks[tag].extend(times)
            events[tag,a.rec].append(a)
            if role==1 and valid and 4<=n<=41:
                focal[day,n].append(a)
    for block in focal.values():
        for a in block:
            a.dual=any(b.tag!=a.tag and max(abs(i-j) for i,j in zip(a.g,b.g))<=2_000_000
                       for b in block)
    for times in marks.values():
        times.sort()
    views={min(tags) for tags in days.values()}
    return {k:sorted(v,key=lambda e:(e.t,e.uid)) for k,v in events.items() if k[0] in views},marks


def first_spectra(d):
    path=d/"clickspec.csv"
    check(path)
    features={}
    with path.open() as f:
        reader=csv.reader(f)
        hz=np.array(next(reader)[2:],float)
        masks=[(hz>=k)&(hz<k+1000) for k in range(2000,10000,1000)]
        for uid,num,*p in reader:
            if num!="1":
                continue
            x=np.array(p,float)
            db=10*np.log10([x[m].sum() for m in masks])
            assert np.isfinite(db).all() and int(uid) not in features
            features[int(uid)]=db-db.mean()
    return features


def number(marks,t,margin):
    return bisect_right(marks,t+margin)-bisect_left(marks,t-margin)


def trial(block,t,x,marks,spec):
    tag=block[0].tag
    real=int(x is not None)
    direction="out" if real and x.role==1 else "in"
    row=dict(direction=direction,day=block[0].day,dev=int(tag[:3] in DEV),
             tag=tag,rec=block[0].rec,uid=x.uid if real else 0,t=t/S,real=real)
    if t+L>=(CUT.get(tag,float("inf"))-30)*S or (real and not x.valid):
        return row,"role or release"
    if number(marks,t,L)!=real:
        return row,"other mark at decision"
    prev=[p for p in block if p.t<t and p.valid]
    nonwear=[p for p in prev if p.role!=1]
    if direction=="out" and not nonwear:
        return row,"no target"
    role=1 if direction=="in" else nonwear[-1].role
    b=[p for p in prev if p.role==role]
    a=nonwear if direction=="in" else [p for p in prev if p.role==1]
    if len(b)<2:
        return row,"short history"
    p=(b[-1].t-b[-2].t)/S
    age=(t-b[-1].t)/S
    if not (1<=p<=8 and age<=8):
        return row,"pace or age"
    if any(number(marks,c.t,2_000_000)>1 for c in b[-2:]):
        row["prior_ambiguous"]=1
    else:
        row["prior_ambiguous"]=0

    # Both history models stop before t. No later click of the cue is read here.
    ap=(a[-1].t-a[-2].t)/S if len(a)>1 else 0
    aa=min(12,(t-a[-1].t)/S) if a else 12
    past_period=(b[-2].t-b[-3].t)/S if len(b)>2 else p
    elapsed=age+L/S
    due=p-elapsed
    def count(events,limit):
        return sum(t-z.t<=limit*S for z in events)
    last_click=max(s for z in b for s in z.marks if s<t)
    row.update(target=role,b1=b[-1].uid,b2=b[-2].uid,period=p,elapsed=elapsed,due=due,
               phase=elapsed/p,b4=count(b,4),b12=count(b,12),bclick=(t-last_click)/S,
               prevchange=p-min(8,past_period),has3=int(len(b)>2),a4=count(a,4),a12=count(a,12),
               a_age=aa,aperiod=min(8,ap),a_rate_lag=min(8,ap)-p,current_lag=aa-age,
               recent_order=int(aa<age),on_due=real*due,on_phase=real*elapsed/p,on_age=real*aa,
               repeat=max(0,min(6,due)),ipi=x.ipi if real else np.nan)
    if real and x.uid in spec:
        row.update(zip(BANDS,spec[x.uid]))

    # Freeze all predictors above. The following fields are for scoring or audits only.
    now=t+L
    nxt=next((z for z in block if z.role==role and z.t>now),None)
    if not nxt or nxt.t>now+6*S:
        return row,"no return within horizon"
    if not nxt.valid or nxt.t>=(CUT.get(tag,float("inf"))-30)*S or number(marks,nxt.t,2_000_000)!=1:
        return row,"ambiguous return"
    wait=(nxt.t-now)/S
    row.update(next_id=nxt.uid,wait=wait,soon=int(wait<=.25),
               intervening=int(any(now<z.t<nxt.t for z in block)),
               ongoing=int(any(max(z.marks)>=t for z in b)),
               disputed=int(any(z.dual for z in b[-2:]+[nxt]+([x] if real else []))),
               bad_train=int(any(not z.train_ok for z in b[-2:]+[nxt]+([x] if real else []))))
    if real and x.g and x.g[0]>L:
        row.update(second_s=x.g[0]/S,before2=int(nxt.t<t+x.g[0]))
    return row,"scored"


def opportunities(d,out):
    blocks,marks=load(d)
    spectra=first_spectra(d)
    rows=[]
    for (tag,rec),block in sorted(blocks.items()):
        def add(t,x):
            r,status=trial(block,t,x,marks[tag],spectra)
            rows.append(dict(**r,status=status))
        for x in block:
            add(x.t,x)
        wear=[v for v in block if v.role==1]
        for x,y in zip(wear,wear[1:]):
            for k in range(1,33):
                t=x.t+k*(S//4)
                if t>=y.t:
                    break
                add(t,None)
    tab=pd.DataFrame(rows)
    tab.groupby(["real","direction","day","status"]).size().rename("n").reset_index().to_csv(
        out/"funnel.csv",index=False)
    tab[tab.real.eq(1)].to_csv(out/"opportunities.csv",index=False)
    ok=tab[tab.status.eq("scored")].reset_index(drop=True)
    ok.to_csv(out/"features.csv",index=False)
    print("counts",tab.groupby(["direction","real","status"]).size())
    return ok


def ridge(t,q,cols,y,weights=None):
    if weights is None:
        weights=np.ones(len(t))
    x=t[cols].to_numpy(float)
    z=q[cols].to_numpy(float)
    mu=np.average(x,axis=0,weights=weights)
    sigma=np.sqrt(np.average((x-mu)**2,axis=0,weights=weights))
    sigma[sigma<1e-8]=1
    def design(m):
        return np.c_[np.ones(len(m)),np.clip((m-mu)/sigma,-4,4)]
    X,Z=design(x),design(z)
    left=X.T*weights
    beta=np.linalg.solve(left@X+np.diag([0]+[10]*len(cols)),left@y)
    return np.clip(Z@beta,0,[6,1,1])


def predict(data,mode):
    blocks=[]
    for day,full in data.groupby("day"):
        t=data[data.dev.eq(1)&data.day.ne(day)]
        q=full[full.real.eq(1)]
        if len(t)<3 or q.empty:
            continue
        view=q[["direction","day","dev","tag","rec","uid","t","next_id","wait","soon","before2",
                "second_s","repeat","intervening","ongoing","prior_ambiguous","disputed","bad_train"]].copy()
        view["mode"]=mode
        own=t[t.real.eq(1)]
        y=own[["wait","soon","before2"]].to_numpy()
        if not np.isfinite(y).all():
            raise ValueError("Check second mark labels")
        forecasts={"fixed":np.tile([np.median(y[:,0]),*np.mean(y[:,1:],axis=0)],(len(q),1)),
                   "clock":ridge(own,q,OWN,y),"history":ridge(own,q,SHARE,y)}
        if mode=="probe":
            # A probe has no actual second click. Never score a click-two label for probes.
            target=t[["wait","soon","before2"]].fillna(0).to_numpy()
            w=np.where(t.real.eq(1),len(t)/(2*len(own)),len(t)/(2*(len(t)-len(own))))
            forecasts["offline"]=ridge(t,q,SHARE,target,w)
            forecasts["arrival"]=ridge(t,q,ARRIVE,target,w)
        if mode in ("pulse","spectrum"):
            forecasts["sound"]=ridge(own,q,SHARE+(["ipi"] if mode=="pulse" else BANDS),y)
        for label,pred in forecasts.items():
            view[label]=pred[:,0]
            view[label+"_soon"]=pred[:,1]
            if label not in ("arrival","offline"):
                view[label+"_before2"]=pred[:,2]
        blocks.append(view)
    return pd.concat(blocks,ignore_index=True)


def analyse(d,out):
    out.mkdir(exist_ok=True,parents=True)
    tab=opportunities(d,out)
    result=[]
    for direction,v in tab.groupby("direction"):
        real=v[v.real.eq(1)]
        print(direction,"missing second",real.before2.isna().sum())
        result.append(predict(real,"main"))
        result.append(predict(real[real.ipi.notna()],"pulse"))
        if direction=="in":
            result.append(predict(v,"probe"))
        else:
            result.append(predict(real[real.band0.notna()],"spectrum"))
    predictions=pd.concat(result,ignore_index=True)
    predictions.to_csv(out/"predictions.csv",index=False)
    summarize(predictions,out)
    return tab,predictions


def summarize(table,out):
    rows=[]
    for (direction,mode,day),v in table.groupby(["direction","mode","day"]):
        row=dict(direction=direction,mode=mode,day=day,dev=int(v.dev.iloc[0]),n=len(v),
                 soon=int(v.soon.sum()),early=int(v.before2.sum()))
        for model in ["fixed","repeat","clock","history","offline","arrival","sound"]:
            if v[model].isna().all():
                continue
            err=abs(v[model]-v.wait)
            row[model]=err.mean()
            row[model+"_250"]=(err<=.25).mean()
            for target in ("soon","before2"):
                c=model+"_"+target
                if c in v and not v[c].isna().all():
                    row[c]=((v[c]-v[target])**2).mean()
        rows.append(row)
    summary=pd.DataFrame(rows)
    summary.to_csv(out/"daily.csv",index=False)
    for (direction,mode,dev),v in summary.groupby(["direction","mode","dev"]):
        print(direction,mode,"dev" if dev else "later",len(v),"dates",v.n.sum(),"returns",v.early.sum(),
              "early",v["fixed repeat clock history offline arrival sound".split()].mean().dropna().round(4).to_dict())


if __name__=="__main__":
    analyse(*map(Path,sys.argv[1:]))
