"""Rebuild T-910 eligibility in decimal seconds and fit with explicit intercept."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np


def read(file,pin):
    if sha256(file.read_bytes()).hexdigest()!=pin:
        raise ValueError(file)
    with file.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def sample(root):
    spec=read(root/"S58B/codasp.csv","770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b")
    meta=read(root/"S58B/codamd.csv","e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    raw=read(root/"S19A/retag.csv","17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    auto={r["codanum"]:r for r in spec}
    human={r["codanum"]:r for r in meta}
    assert len(auto)==len(spec) and len(human)==len(meta)
    assert len({r["codaNUM2018"] for r in raw})==len(raw)
    rec=defaultdict(list)
    day_tags=defaultdict(set)
    day_dates=defaultdict(set)
    claims=defaultdict(list)
    eligible=Counter()
    stamp,span,end,role,tag={},{},{},{},{}
    for i,r in enumerate(raw,2):
        tag[i]=r["Tag"]
        d=tag[i][:5]
        day_tags[d].add(tag[i])
        day_dates[d].add(r["Date"].replace("מרץ","03").replace("מאי","05"))
        stamp[i]=D(r["TsTo"]).quantize(D(".0000001"))
        n=int(r["nClicks"])
        v=[D(r.get(f"ICI{j}") or 0).quantize(D(".0000001")) for j in range(1,n)]
        span[i]=v if 3<=n<=41 and min(v)>0 else []
        end[i]=stamp[i]+sum(v)
        role[i]=0
        if r["Focal"]=="1.0" and r["Whale"]=="1" and int(r["IDN"])>0:
            if n==5 and span[i]:
                claims[d].append(i)
            if int(r["IDN"])!=9999:
                role[i]=1
        if r["Focal"]=="0.0" and r["Whale"]=="2" and not int(r["IDN"]):
            role[i]=2
        if "_" in r["REC"]:
            rec[tag[i],r["REC"]].append(i)
            eligible[tag[i]]+=int(bool(span[i]) and role[i]==1)
    assert all(len(v)==1 for v in day_dates.values())
    assert len(set.union(*day_dates.values()))==len(day_dates)
    first={d:min(t,key=lambda u:(-eligible[u],u)) for d,t in day_tags.items()}
    for (wearer,_),seq in rec.items():
        d=wearer[:5]
        ordered=sorted(seq,key=stamp.get)
        counts=Counter(stamp[i] for i in seq)
        other=[i for i in ordered if role[i]==2 and span[i] and counts[stamp[i]]==1]
        for j,b in enumerate(ordered[1:]):
            a=ordered[j]
            if role[a]!=1 or len(span[a])!=4 or b not in other or counts[stamp[a]]!=1:
                continue
            if not D(".05")<=stamp[b]-end[a]<=10:
                continue
            earlier=[i for i in other if D(".05")<=stamp[a]-end[i]<=60]
            if not earlier:
                continue
            p=max(earlier,key=end.get)
            k=raw[a-2]["codaNUM2018"]
            if k not in human or k not in auto:
                continue
            if any(r["focal"]!="True" or r["whale"].lower().strip()!=raw[a-2]["Name"].lower().strip()
                   for r in (human[k],auto[k])):
                continue
            s=auto[k]["autovpkcodastr"]
            if len(s)!=5 or not set(s)<={"a","i"} or abs(D(human[k]["Duration"])-sum(span[a]))>D(".001"):
                continue
            if any(tag[i]!=wearer and all(abs(x-y)<=D(".002") for x,y in zip(span[i],span[a]))
                   for i in claims[d]):
                continue
            count=sum(role[i]==2 and 0<stamp[a]-stamp[i]<=60 for i in seq)
            u,v,w=[np.array(span[i],float) for i in (p,a,b)]
            manual=human[k]["handv"]
            x=[log(u[0]),log(u[1]),log(u[-1]),log(len(u)+1),log(sum(u)),abs(log(u[1]/u[0])),
               log(stamp[a]-end[p]),*np.log(v),log(sum(v)),s.count("a"),int(s.count("a")>2),
               int(manual=="a"),int(manual=="i"),np.ptp(np.log(u)),u[0]/(u[0]+u[1]),
               int(len(u)==2),log(1+count),abs(log(sum(v))-log(sum(u)))]
            y=[log(stamp[b]-end[a]),log(w[1]/w[0])-log(u[1]/u[0]),len(w)==2,
               w[0]/(w[0]+w[1])-u[0]/(u[0]+u[1]),(w[:2]>u[:2]).all(),
               log(sum(w)/sum(u)),np.ptp(np.log(w))-np.ptp(np.log(u))]
            yield d,wearer,stamp[a],(p,a,b),wearer==first[d],x,y,s,manual,v


def cue(k,row,s):
    manual,v=row[-2:]
    lead=max("ai",key=s.count)
    rare=[i for i,ch in enumerate(s) if ch!=lead]
    changes=[j for j in range(1,5) if s[j]!=s[j-1]]
    time=np.cumsum(np.r_[0,v])/sum(v)
    if k==0:
        return int(manual!=lead) if manual in ("a","i") else None
    if k==1:
        return int(s[1:4] in ("iai","aia"))
    if k==2:
        return sum(int(j>2)-int(j<=2) for j in changes)
    if not changes:
        return None
    if k==3:
        return np.mean(time[rare])
    if k==4:
        return int(rare[0]+1==rare[1]) if len(rare)==2 else None
    return time[min(changes)] if k==5 else 1-time[max(changes)]


def panel(data,k,mode):
    used=set()
    cohort=[]
    for r in data:
        if mode=="original" and not r[4] or mode=="alternate" and r[4]:
            continue
        if mode=="disjoint" and used.intersection(r[3]):
            continue
        value=cue(k,r,r[7])
        if value is not None:
            cohort.append((r,value))
            used.update(r[3])
    dates=Counter(r[0] for r,v in cohort)
    return [(r,v) for r,v in cohort if dates[r[0]]>=2]


def fit(x,y):
    design=np.c_[np.ones(len(y)),x]
    sd=x.std(axis=0)
    penalty=np.diag(np.r_[0,np.sqrt(10)*np.where(sd<1e-12,1.,sd)])
    return np.linalg.lstsq(np.vstack((design,penalty)),np.r_[y,np.zeros(len(penalty))],rcond=None)[0]


def check(data,k,mode):
    rows=panel(data,k,mode)
    if not rows:
        return
    pool=panel(data,k,"original") if mode=="alternate" else rows
    scored=[]
    for d in sorted({r[0] for r,v in rows}):
        held=[r for r,v in rows if r[0]==d]
        training=[(r,v) for r,v in pool if r[0]!=d]
        x=np.array([r[5]+[v] for r,v in training])
        y=np.array([r[6][k] for r,v in training],float)
        w=fit(x,y)
        baseline=fit(x[:,:-1],y)
        daily=[]
        for r in held:
            def loss(pred):
                if k in (2,4):
                    return (np.clip(pred,0,1)-float(r[6][k]))**2
                return abs(pred-r[6][k])
            def brier_or_absolute(s):
                return loss(w@np.r_[1,r[5],cue(k,r,s)])
            values=[brier_or_absolute(r[7]),loss(baseline@np.r_[1,r[5]]),
                    loss(y.mean() if k in (2,4) else np.median(y))]
            if mode!="alternate":
                values.append(np.mean([brier_or_absolute(u[7]) for u in held if u is not r]))
            daily.append(values)
        scored.append(np.mean(daily,axis=0))
    print(mode,k+1,len(rows),len(scored),*np.round(np.mean(scored,axis=0),9))


if __name__=="__main__":
    data=sorted(sample(Path(sys.argv[1])),key=lambda r:(r[:3],r[3][1]))
    print(len(data),sum(r[4] for r in data),len({i for r in data for i in r[3]}))
    for k in range(7):
        for mode in ("main","disjoint","alternate"):
            check(data,k,mode)
