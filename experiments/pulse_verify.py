"""T-911. Separate selection adapted from T-897. Integer pulse steps and raw-scale ridge with intercept."""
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
        for tag in (first,):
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


def value(row,rule):
    i,j,k,l=row[-1]
    if rule==0:
        return int((l-j)*(l-k)<=0)
    if rule==1:
        return -abs((l-k)-(k-j))/K
    return (3*abs(l-sorted([i,j,k])[1])-abs(3*l-i-j-k))/(3*K)


def design(row,rule,substitute=None):
    _,_,_,_,times,p,a,b=row
    if substitute is not None:
        a=substitute[-2]
    i,j,k=b[:3]
    delta=np.diff(p)
    levels=np.array([*p,i,j,k,abs(j-i),abs(k-j),abs((k-j)-(j-i)),
                     abs(i+j+k-3*sorted([i,j,k])[1])/3,sum(abs(delta)),
                     np.median(a),abs(np.median(a)-np.median(p))])/K
    cues=[int((a[3]-a[1])*(a[3]-a[2])<=0),
          -sum(abs(np.diff(a)))/K,(sum(a)-4*np.median(a))/(4*K)]
    return times+list(levels)+[cues[rule]]


def fit(x,y):
    x=np.array(x)
    sd=x.std(0)
    penalty=np.diag(np.r_[0,np.sqrt(10)*np.where(sd<1e-12,1.,sd)])
    a=np.vstack((np.c_[np.ones(len(x)),x],penalty))
    z=np.linalg.lstsq(a,np.r_[y,np.zeros(len(penalty))],rcond=None)[0]
    return lambda v: np.dot(z[1:],v)+z[0]


def replay(rows,mode,rule):
    daily=[]
    count=events=0
    width=lambda r:abs(r[-1][2]-r[-1][1])
    for day in sorted(set(r[0] for r in rows)):
        bank=[r for r in rows if (r[0]<day if mode=="forward" else r[0]!=day)]
        if mode=="forward" and (len(bank)<30 or len(set(r[0] for r in bank))<5):
            continue
        test=[r for r in rows if r[0]==day]
        x=[design(r,rule) for r in bank]
        y=[value(r,rule) for r in bank]
        base=fit([v[:-1] for v in x],y)
        full=fit(x,y)
        losses=[]
        for r in test:
            truth=value(r,rule)
            count+=1
            if rule==0:
                events+=truth
                neighbors=sorted(bank,key=lambda s:(abs(width(r)-width(s)),s[3][2]))[:15]
                rival=sum(value(s,rule) for s in neighbors)/15
            else:
                rival=0 if rule==2 else -width(r)/K
            def error(v):
                return abs(truth-v) if rule else (truth-min(1,max(0,v)))**2
            z=design(r,rule)
            estimates=[full(z),base(z[:-1]),np.mean(y) if not rule else np.median(y),rival]
            subs=[error(full(design(r,rule,s))) for s in test if s[3][1]!=r[3][1]]
            losses.append([*map(error,estimates),np.mean(subs)])
        daily.append(np.mean(losses,0))
        print("date",("sandwich","precision","center")[rule],mode,day,len(test),
              *np.round(daily[-1],9),file=sys.stderr)
    print("summary",("sandwich","precision","center")[rule],mode,count,len(daily),
          events if not rule else "-",*np.round(np.mean(daily,axis=0),9))


if __name__=="__main__":
    main=[r for r in sample(Path(sys.argv[1])) if r[2]]
    seen=set()
    apart=[]
    for r in main:
        if seen.isdisjoint(r[3]):
            seen.update(r[3])
            apart.append(r)
    counts=Counter(r[0] for r in apart)
    apart=[r for r in apart if counts[r[0]]>1]
    for rule in range(3):
        for mode,rows in (("main",main),("disjoint",apart),("forward",main)):
            replay(rows,mode,rule)
