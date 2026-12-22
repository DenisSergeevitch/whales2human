"""Does a record third gap predict another record?"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}

QUESTIONS=("record","tie","outside","inside")
MODES=("tail","next","five")


def features(gaps):
    # Extend the timing screen's seven features with curvature and order.
    a,b,c,*tail=gaps
    low,mid,high=sorted((a,b,c))
    total=a+b+c
    base=[log(a),log(b),log(c),log(total),float(low/total),float(mid/total),float(high/total)]
    signs=[(u>v)-(u<v) for u,v in ((a,b),(b,c),(c,a))]
    x=base+[v*v for v in base]+signs
    rank=int(c>a)+int(c>b)
    cues=[rank==2,len({a,b,c})<3,float((abs(b-c)-abs(b-a))/total),-abs(base[0]-base[2])]
    targets=[max(tail)>high,any(u in (a,b,c) for u in tail),
             sum(u<low or u>high for u in tail)/len(tail),
             next((i for i,v in enumerate(tail) if v<=low or v>=high),len(tail))]
    return x,list(map(float,cues)),list(map(float,targets)),rank


def read(key,path,training_dates,mode):
    fmt,digest=FILES[key]
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    counts=Counter()
    raw=[]
    with path.open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            counts["total"]+=1
            try:
                stamp=r["Date"].replace("-","/") if key=="S01" else r["date"]
                day=datetime.strptime(stamp.strip(),fmt).date().isoformat()
            except ValueError:
                counts["invalid date"]+=1
                continue
            if key in ("S01","S02"):
                training_dates.add(day)
            elif day in training_dates:
                counts["overlap"]+=1
                continue
            if key=="S03":
                n=next((j for j in range(1,26) if not r[f"ICI{j}"].strip()),26)
                if mode=="five" and any(r[f"ICI{j}"].strip() for j in range(5,26)):
                    counts["other length"]+=1
                    continue
            else:
                n=int(r["nClicks" if key=="S01" else "nclicks"])
            if n<5 or (mode=="five" and n!=5):
                counts["other length"]+=1
                continue
            try:
                gaps=[Fraction(r[f"ICI{j}"]) for j in range(1,5 if mode!="tail" else min(n,8))]
                if min(gaps)<=0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                counts["bad gaps"]+=1
                continue
            raw.append((day,i,*features(gaps)))
    n=Counter(r[0] for r in raw)
    kept=[r for r in raw if n[r[0]]>1]
    print("selection",mode,key,dict(counts),"singleton",len(raw)-len(kept),"kept",len(kept),
          "dates",sum(m>=2 for m in n.values()))
    return tuple(map(np.asarray,zip(*kept)))


def predict(x,t,z):
    mu,sd=x.mean(0),x.std(0)
    sd[sd<1e-12]=1
    w=(x-mu)/sd
    beta=np.linalg.solve(w.T@w+10*np.eye(w.shape[1]),w.T@(t-t.mean()))
    return t.mean()+((z-mu)/sd)@beta,beta[-1]


def supported(days,cue,y,indicator):
    return (len(days)>=30 and len(set(days))>=5 and len(days)-max(Counter(cue).values())>=8
            and (not indicator or min(sum(y),len(y)-sum(y))>=8))


def predictions(train,test,j):
    d,_,x,u,t,r=train
    dates,_,z,v,y,k=test
    a,b,t,y=u[:,j],v[:,j],t[:,j],y[:,j]
    moved=np.arange(len(y))
    grouped=defaultdict(list)
    for i,day in enumerate(dates):
        grouped[day].append(i)
    for ix in grouped.values():
        moved[ix]=np.roll(ix,-(len(ix)//2))
    basic=predict(x[:,:7],t,z[:,:7])[0]
    old=predict(np.c_[x[:,:7],a],t,np.c_[z[:,:7],b])[0]
    history=predict(x,t,z)[0]
    more,slope=predict(np.c_[x,a],t,np.c_[np.vstack([z,z]),np.r_[b,b[moved]]])
    ref=np.mean(t) if j<2 else np.median(t)
    values=np.c_[basic,old,history,more[:len(y)],np.full(len(y),ref),more[len(y):]]
    if j==0:
        rank=np.array([np.mean(t[r==i]) if np.any(r==i) else ref for i in range(3)])
        values=np.c_[values,rank[k]]
    if j<2:
        values=values.clip(0,1)
    enough=supported(d,a,t,j<2) and supported(dates,b,y,j<2)
    return values,slope,enough,grouped


def compare(mode,src,dst,train,test,j,details):
    vals,slope,enough,groups=predictions(train,test,j)
    days,lines,_,v,targets,rank=test
    y=targets[:,j]
    loss=(vals-y[:,None])**2 if j<2 else abs(vals-y[:,None])
    label=(mode,QUESTIONS[j],src,dst)
    daily=[]
    for day,ix in sorted(groups.items()):
        daily.append(loss[ix].mean(0))
        if details:
            print("date",*label,day,len(ix),*np.round(daily[-1],10))
    scores=np.array(daily)
    print("mean",*label,len(y),len(groups),round(sum(y),6),sum(v[:,j]) if j<2 else "-",
          "supported" if enough else "sparse",round(slope,9),*np.round(scores.mean(0),10))
    controls=[2,4,5]+([6] if j==0 else [])
    gains=scores[:,controls]-scores[:,[3]]
    omission=(gains.sum(0)-gains)/(len(scores)-1)
    boot=np.random.default_rng(42941).integers(0,len(scores),(9999,len(scores)))
    lo,hi=np.quantile(gains[boot].mean(1),[.025,.975],axis=0)
    for i,name in enumerate(("history","constant","rotation","rank")[:len(controls)]):
        print("gain",*label,name,*np.round([gains[:,i].mean(),lo[i],hi[i],
              min(omission[:,i]),max(omission[:,i])],10),sum(gains[:,i]>0))
    worst=np.argmax(loss[:,3]-loss[:,2])
    print("miss",*label,days[worst],lines[worst],y[worst],*np.round(vals[worst],9))


def tests(paths):
    for mode in MODES:
        dates=set()
        data={k:read(k,path,dates,mode) for k,path in zip(FILES,paths,strict=True)}
        for src in ("S01","S02"):
            for dst in data:
                if dst==src:
                    continue
                for j in range(len(QUESTIONS) if mode=="tail" else 1):
                    yield mode,src,dst,data[src],data[dst],j


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("paths",nargs=4,type=Path)
    parser.add_argument("--dates",action="store_true")
    args=parser.parse_args()
    for trial in tests(args.paths):
        compare(*trial,args.dates)
