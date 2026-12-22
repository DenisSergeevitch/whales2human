"""Rebuild the date scores with integer template distances and fractional means."""
from collections import Counter,defaultdict
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations
from math import lcm
from pathlib import Path
import sys


def rebuild(path,pin,med):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError("Unrecognized data")
    rows = []
    past = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k = int(r["nclicks"])
            t = r["codatype"] if med else r["coda_type"]
            if k not in [5,6] or "NOISE" in t:
                continue
            if any(x in ("","NA","UNK","#N/A","unclassified") for x in (t,r["loc"])):
                continue
            try:
                if med:
                    m,d,y = map(int,r["date"].split("/"))
                    day = date(y,m,d)
                else:
                    day = date.fromisoformat(r["date"])
            except ValueError:
                continue
            if str(day.year)!=r["year"]:
                continue
            x = [round(Decimal(r[f"ICI{i}"])*10**9) for i in range(1,k)]
            if min(x)<1:
                continue
            seen = past[k,day]
            distinct = all(max(abs(a-b) for a,b in zip(v,x))>=2000000 for v in seen)
            if distinct:
                seen.append(x)
            rows.append((day,t,x,distinct))
    days = sorted({d for d,_,_,_ in rows})
    return [(int(d>=days[len(days)//4])+int(d>=days[len(days)//2]),d,t,g,ok)
            for d,t,g,ok in rows]


def score(catalogue,n,split,include):
    tr = defaultdict(list)
    dates = defaultdict(set)
    test = []
    for phase,d,t,v,ok in catalogue:
        if len(v)!=n-1 or not (ok or include):
            continue
        if phase<split:
            tr[t].append(v)
            dates[t].add(d)
        elif phase==split:
            test.append((d,t,v))
    labels = sorted(t for t in tr if len(dates[t])>=2 and len(tr[t])>=5)
    scale = lcm(*(len(tr[t]) for t in labels))
    prototypes = {t:[sum(x)*scale//len(tr[t]) for x in zip(*tr[t])] for t in labels}
    overall = [row for part in tr.values() for row in part]
    variance = [len(overall)*sum(v*v for v in col)-sum(col)**2 for col in zip(*overall)]
    spread = tuple(sorted(sorted(range(n-1),key=lambda j:-variance[j])[:2]))
    whole = tuple(range(n-1))
    pairs = list(combinations(whole,2))
    singles = [(j,) for j in whole]
    known = Counter()
    counts = Counter(d for d,t,x in test)
    votes = {k:Counter() for k in pairs+singles+[whole]}
    for d,t,x in test:
        if t not in labels:
            continue
        known[d]+=1
        loss = {l:[(u*scale-v)**2 for u,v in zip(x,b)] for l,b in prototypes.items()}
        for cols,h in votes.items():
            chosen = min(labels,key=lambda lab:sum(loss[lab][j] for j in cols))
            h[d]+=int(chosen==t)
    if split==2 and not include:
        majority = max(labels,key=lambda t:len(tr[t]))
        majority_counts = Counter(d for d,t,x in test if t==majority)
        print('majority',n,majority,
              f"{sum(majority_counts[d]/c for d,c in known.items())/len(known):.8f}")
    if split==1:
        def acc(p):
            return sum(Fraction(votes[p][d],count) for d,count in known.items())
        return max(pairs,key=acc),max(singles,key=acc)
    days = sorted(counts)
    details = len(overall),len(labels),len(test),sum(known.values()),len(known)
    return (*details,details[1]>=2 and details[3]>=20 and details[4]>=3),days,counts,known,spread,votes,pairs


def show(z):
    return ' '.join(f'{float(x):.8f}' for x in z)


def idx(p):
    return ''.join(str(j+1) for j in p)


a = rebuild(Path(sys.argv[1]),'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',False)
b = rebuild(Path(sys.argv[2]),'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',True)
for mode,include in [('main',False),('copies',True)]:
    for donor,target,key in [(a,b,'MED'),(b,a,'PAC')]:
        for n in [5,6]:
            p,q = score(donor,n,1,include)
            size,days,counts,known,r,hits,pairs = score(target,n,2,include)
            print('case',mode,key,n,idx(p),idx(q),idx(r),*size)
            daily = []
            for d in days:
                null = Fraction(sum(hits[k][d] for k in pairs), len(pairs))
                values = [hits[k][d] for k in (p,(0,n-2),r,q,tuple(range(n-1)))]
                values.insert(3,null)
                print('day',mode,key,n,d,counts[d],known[d],show(values))
                if known[d]:
                    daily.append([Fraction(x,known[d]) for x in values])
            print('summary',mode,key,n,show(sum(s)/len(daily) for s in zip(*daily)))
