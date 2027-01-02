from collections import defaultdict
from functools import lru_cache
from fractions import Fraction as F
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("turn-exit/output.txt",
    "94faf3400904f340df8136b22e68dce69c96a5b8c0bd766784b3431f3d60a398")

days=defaultdict(list)
for row in rows:
    a=row.split()
    if len(a)>=12 and len(a[0])==10 and a[0].startswith("20"):
        day,tag,key,fast=a[:4]
        v,m0,m10=[int(F(x)*100) for x in a[9:12]]
        days[day].append((int(fast),v,m10-m0-10*v,tag,key))
assert sum(map(len,days.values()))==45


def bounds(rows,cap):
    fast=[x for x in rows if x[0]]
    slow=[x for x in rows if not x[0]]
    fit=lambda a,b: abs(a[1]-b[1])<=cap

    @lru_cache(None)
    def search(i,used):
        if i==len(fast):
            return 0,0,0
        choices=[search(i+1,used)]
        for j,s in enumerate(slow):
            if used & 1<<j or not fit(fast[i],s):
                continue
            n,lo,hi=search(i+1,used|1<<j)
            d=fast[i][2]-s[2]
            choices.append((n+1,lo+d,hi+d))
        best=max(x[0] for x in choices)
        return (best,min(l for n,l,h in choices if n==best),
                max(h for n,l,h in choices if n==best))

    ans=search(0,0)
    # Exhaust all fast-to-slow injections, allowing unmatched rows.
    def paths(left,right):
        if not left:
            yield 0,0
            return
        yield from paths(left[1:],right)
        for j,s in enumerate(right):
            if fit(left[0],s):
                for n,g in paths(left[1:],right[:j]+right[j+1:]):
                    yield n+1,g+left[0][2]-s[2]
    results=list(paths(fast,slow))
    m=max(n for n,x in results)
    g=[x for n,x in results if n==m]
    assert ans==(m,min(g),max(g))
    return ans


for mode in ("screened","all"):
    table={d:[x for x in g if mode=="all" or x[3]!="sw106a"] for d,g in days.items()}
    minimum=[]
    for g in table.values():
        gaps=[abs(a[1]-b[1]) for a in g for b in g if a[0]>b[0]]
        if gaps:
            minimum.append(min(gaps))
    print(mode,"minimum tolerance to include three dates",sorted(minimum)[2]/100)
    for cap in (25,10**6):
        print("speed cap",cap/100 if cap==25 else "none")
        total=pairs=0
        vals=[]
        for d,g in sorted(table.items()):
            k,lo,hi=bounds(g,cap)
            total+=len(g)
            pairs+=k
            print(d,"trips, pairs, limits m",len(g),k,
                  (round(lo/(100*k),5),round(hi/(100*k),5)) if k else '-')
            if k:
                vals.append((lo/(100*k),hi/(100*k)))
        print("trips, pairs, unmatched, dates",total,pairs,total-2*pairs,len(vals))
        if vals:
            print("date means",*[round(mean(v),6) for v in zip(*vals)])
        if len(vals)>1:
            deletions=[list(map(mean,zip(*(vals[:i]+vals[i+1:])))
                       ) for i in range(len(vals))]
            print("omission envelope",min(x[0] for x in deletions),
                  max(x[1] for x in deletions))
