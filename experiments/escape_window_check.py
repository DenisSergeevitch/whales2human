"""Separate CSV reader, integer boundary events and unscaled QR."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import lcm, log
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import escape_window as main


def read(path,key,mode,excluded):
    assert sha256(path.read_bytes()).hexdigest()==main.FILES[key][1]
    raw=[]
    with path.open(encoding="utf-8-sig",newline="") as f:
        table=csv.reader(f)
        next(table)
        for i,r in enumerate(table,2):
            try:
                if key=="S01":
                    d=date(*reversed(list(map(int,r[1].replace("-","/").split("/")))))
                    n,v=int(r[2]),r[4:13]
                elif key=="S02":
                    d=date.fromisoformat(r[6])
                    n,v=int(r[10]),r[12:42]
                elif key=="S782M":
                    d=date(*map(int,r[15:18]))
                    n,v=int(r[4]),r[6:15]
                else:
                    d=date(int(r[12][:4]),int(r[12][4:6]),int(r[12][6:]))
                    v=r[13:38]
                    n=1
                    for s in v:
                        if not s.strip():
                            break
                        n+=1
                    if mode=="five" and any(x.strip() for x in v[4:]):
                        continue
                if key in ("S01","S02"):
                    excluded.add(d)
                elif d in excluded:
                    continue
                if n<5 or (mode=="five" and n!=5):
                    continue
                g=[Fraction(s) for s in v[:min(n-1,7) if mode=="tail" else 4]]
                if all(t>0 for t in g):
                    raw.append((d,i,g))
            except (ValueError,ZeroDivisionError):
                continue
    counts=Counter(d for d,_,_ in raw)
    return tuple(map(np.asarray,zip(*((d.isoformat(),i,*encode(g)) for d,i,g in raw if counts[d]>=2))))


def encode(g):
    tick=lcm(*(x.denominator for x in g))
    a,b,c,*tail=[int(tick*x) for x in g]
    total=a+b+c
    lo,mid,hi=sorted((a,b,c))
    base=[log(x/tick) for x in (a,b,c,total)]+[x/total for x in (lo,mid,hi)]
    signs=[0 if x==0 else (1 if x>0 else -1) for x in (a-b,b-c,c-a)]
    x=[1.,*base,*(v**2 for v in base),*signs]
    cue=[c>a and c>b,lo==mid or mid==hi,(abs(c-b)-abs(a-b))/total,-abs(log(a/c))]
    count=0
    for v in tail:
        if lo<v<hi:
            count+=1
        else:
            break
    targets=[any(v>=hi+1 for v in tail),bool({a,b,c}.intersection(tail)),
             (len(tail)-sum(lo<=v<=hi for v in tail))/len(tail),count]
    return x,list(map(float,cue)),list(map(float,targets)),[lo,mid,hi].index(c)


def fit(x,y):
    sd=x.std(0)
    sd[sd<1e-12]=1.
    sd[0]=0.
    q,r=np.linalg.qr(np.vstack([x,np.sqrt(10.)*np.diag(sd)]))
    return np.linalg.solve(r,q[:len(y)].T@y)


def verify(train,test,j):
    _,_,x,u,t,r=train
    dates,_,z,v,y,k=test
    a,b,t=u[:,j],v[:,j],t[:,j]
    basic=fit(x[:,:8],t)
    small=fit(np.c_[x[:,:8],a],t)
    history=fit(x,t)
    added=fit(np.c_[x,a],t)
    moved=np.empty(len(b))
    bydate=defaultdict(list)
    for i,d in enumerate(dates):
        bydate[d].append(i)
    for ids in bydate.values():
        for pos,i in enumerate(ids):
            moved[i]=b[ids[(pos+len(ids)//2)%len(ids)]]
    ref=sum(t)/len(t) if j<2 else median(t)
    preds=np.c_[z[:,:8]@basic,np.c_[z[:,:8],b]@small,z@history,np.c_[z,b]@added,
                np.full(len(b),ref),np.c_[z,moved]@added]
    if j==0:
        cells=defaultdict(list)
        for i,outcome in zip(r,t):
            cells[i].append(outcome)
        rank={i:sum(cases)/len(cases) for i,cases in cells.items()}
        preds=np.c_[preds,[rank.get(i,ref) for i in k]]
    return (preds.clip(0,1) if j<2 else preds),added[-1]*a.std()


if __name__=="__main__":
    files=list(map(Path,sys.argv[1:]))
    previous=None
    total=0
    errors=[]
    for mode,src,dst,train,test,j in main.tests(files):
        if mode!=previous:
            excluded=set()
            data={k:read(path,k,mode,excluded) for k,path in zip(main.FILES,files)}
            previous=mode
        for panel,key in ((train,src),(test,dst)):
            check=data[key]
            for i in (0,1,4,5):
                np.testing.assert_array_equal(check[i],panel[i])
            np.testing.assert_allclose(check[2][:,1:],panel[2],atol=1e-11,rtol=0)
            np.testing.assert_allclose(check[3],panel[3],atol=1e-11,rtol=0)
        target=data[dst][4][:,j]
        np.testing.assert_allclose(target,test[4][:,j],atol=1e-14,rtol=0)
        preds,slope,_,_=main.predictions(train,test,j)
        other,b=verify(data[src],data[dst],j)
        np.testing.assert_allclose(other,preds,atol=1e-9,rtol=0)
        assert abs(slope-b)<1e-9
        errors.append(np.max(abs(other-preds)))
        total+=len(other)
        print("checked",mode,main.QUESTIONS[j],src,dst,len(other),errors[-1])
    print("comparisons",total,"transfers",len(errors),"maximum error",max(errors))
