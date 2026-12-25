"""Independent T-897 check. Integer pulse steps and raw-scale ridge with intercept."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np

K = 10_000_000


def units(s):
    return round(Decimal(s or "0")*K)


def sample(path):
    if sha256(path.read_bytes()).hexdigest()!="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError(path)
    tags = defaultdict(list)
    day_check = defaultdict(set)
    records = defaultdict(list)
    t, gaps, ipi, wear, ids, groups = {},{},{},{},{},{}
    with path.open(encoding="utf-8-sig") as stream:
        for i,r in enumerate(csv.DictReader(stream),2):
            tag = r["Tag"]
            tags[tag].append(i)
            day_check[tag[:5]].add(r["Date"].replace("מרץ","03").replace("מאי","05"))
            n = int(r["nClicks"])
            v = tuple(units(r.get(f"ICI{k}")) for k in range(1,n))
            gaps[i] = v if 3<=n<=41 and min(v)>0 else ()
            ipi[i] = tuple(units(r[f"IPI{k}"]) for k in range(1,5))
            t[i] = units(r["TsTo"])
            ids[i] = int(r["IDN"])
            group = groups[i] = r["REC"]
            if "_" in group:
                records[tag,group].append(i)
            if r["Focal"]=="1.0" and r["Whale"]=="1" and ids[i]>0:
                wear[i]=1
            elif r["Focal"]=="0.0" and r["Whale"]=="2" and ids[i]==0:
                wear[i]=2
            else:
                wear[i]=0
    assert all(len(u)==1 for u in day_check.values())
    assert len(set.union(*day_check.values()))==len(day_check)
    for day in sorted(day_check):
        stamp = "-".join(next(iter(day_check[day])).split("-")[::-1])
        names = [k for k in tags if k[:5]==day]
        def rank(tag):
            valid = [i for i in tags[tag] if wear[i]==1 and ids[i]!=9999 and gaps[i]
                     and "_" in groups[i]]
            return (-len(valid),tag)
        first = min(names,key=rank)
        for tag in sorted(names):
            reject = set()
            for alt in set(names)-{tag}:
                for i in tags[tag]:
                    if wear[i]!=1 or not gaps[i]:
                        continue
                    for j in tags[alt]:
                        if wear[j]!=1 or len(gaps[i])!=len(gaps[j]):
                            continue
                        if max(abs(x-y) for x,y in zip(gaps[i],gaps[j]))<20_000:
                            reject.add(i)
                            break
            trials = []
            for (name,rec),seq in records.items():
                if name!=tag:
                    continue
                ordered = sorted(seq,key=t.get)
                freq = Counter(t[i] for i in seq)
                for k in range(2,len(ordered)):
                    three = ordered[k-2:k+1]
                    p,a,b = three
                    if [wear[i] for i in three]!=[1,2,1] or ids[p]!=ids[b] or ids[p]==9999:
                        continue
                    if reject.intersection(three):
                        continue
                    if any(len(gaps[i])<3 or min(gaps[i][:3])<100_000 or freq[t[i]]!=1
                           or min(ipi[i])<K or max(ipi[i])>10*K for i in three):
                        continue
                    lag1 = t[a]-t[p]
                    lag2 = t[b]-t[a]
                    if max(lag1,lag2)>30*K or lag1<=sum(gaps[p]) or lag2-sum(gaps[a])<500_000:
                        continue
                    timing = [log(v/K) for v in (*gaps[p][:3],*gaps[b][:2])]
                    timing.extend(log(v) for v in (sum(gaps[p])/K,len(gaps[p])+1,
                        sum(gaps[a])/K,len(gaps[a])+1,lag1/K,(lag2-sum(gaps[a]))/K))
                    trials.append(((t[b],rec,b),tuple(three),timing,ipi[p],ipi[a],ipi[b]))
            if len(trials)>=2:
                for _,rows,x,u,v,w in sorted(trials):
                    yield stamp,tag,tag==first,rows,x,u,v,w


def steps(v):
    return np.abs(np.diff(v))


def design(r,replace=None):
    _,_,_,_,times,p,a,b = r
    if replace is not None:
        a = replace
    before = steps(b[:3])
    delta = steps(a)
    s = sum(delta)
    features = [*p,*b[:3],*before,max(before),max(steps(p)),
                np.median(a),s,abs(np.median(a)-np.median(p))]
    return times + [q/K for q in features] + [max(delta)/s if s else 0.]


def estimate(train,labels):
    x=np.asarray(train,float)
    sd=np.std(x,axis=0)
    penalty=np.diag(np.r_[0,np.sqrt(10)*np.where(sd<1e-12,1.,sd)])
    matrix=np.vstack((np.c_[np.ones(len(x)),x],penalty))
    w=np.linalg.lstsq(matrix,np.r_[labels,np.zeros(len(penalty))],rcond=None)[0]
    return lambda v: np.clip(w[0]+np.dot(v,w[1:]),0,1)


def label(r):
    u,v,w = steps(r[-1])
    return int(w>u and w>v)


def check(rows,training,mode):
    data=[]
    for day in sorted(set(r[0] for r in rows)):
        train = [r for r in training if (r[0]<day if mode=="forward" else r[0]!=day)]
        test = [r for r in rows if r[0]==day]
        if mode=="forward" and (len(train)<30 or len(set(r[0] for r in train))<5):
            continue
        x=[design(r) for r in train]
        y=np.array(list(map(label,train)),float)
        control=estimate([v[:-1] for v in x],y)
        model=estimate(x,y)
        errors=[]
        for r in test:
            q=design(r)
            threshold=max(steps(r[-1][:3]))
            nearest=sorted(train,key=lambda s:(abs(max(steps(s[-1][:3]))-threshold),s[3][2]))[:15]
            forecasts=[model(q),control(q[:-1]),np.mean(y),np.mean(list(map(label,nearest)))]
            donors=[model(design(r,s[-2])) for s in test if s[1]==r[1] and s[3][1]!=r[3][1]]
            errors.append([*((np.asarray(forecasts)-label(r))**2),np.mean((np.array(donors)-label(r))**2)])
        data.append((len(test),sum(map(label,test)),np.mean(errors,axis=0)))
    if data:
        print(mode,sum(r[0] for r in data),len(data),sum(r[1] for r in data),
              *np.round(np.mean([r[2] for r in data],axis=0),9))


def main(path):
    trials = list(sample(path))
    ref = [r for r in trials if r[2]]
    others = [r for r in trials if not r[2]]
    seen=set()
    apart=[]
    for q in ref:
        if seen.isdisjoint(q[3]):
            seen.update(q[3])
            apart.append(q)
    small=[r for r in ref if max(max(steps(v)) for v in (r[5],r[6],r[7][:3]))<=K//2]
    check(ref,ref,"main")
    for mode,s in (("disjoint",apart),("small",small)):
        counts=Counter(r[0] for r in s)
        kept=[r for r in s if counts[r[0]]>1]
        check(kept,kept,mode)
    check(others,ref,"alternate")
    check(ref,ref,"forward")


if __name__=="__main__":
    main(Path(sys.argv[1]))
