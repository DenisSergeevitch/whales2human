"""Independent normal-equation replay, residual-sum oracle, and exhaustive toy checks."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import fsum,sqrt
from pathlib import Path
import numpy as np
from buzz_issue_gates import collect
from buzz_rdx import read_table
from buzz_label_budget import curve as primary_curve

def prefix(values):
    out=[0.]
    for x in values:out.append(out[-1]+x)
    return out

def independent_curve(r,z,positive):
    """Enumerate both extremes, using uncentered within-group SSE fits."""
    n=len(z);ones=[x for x,b in zip(r,z) if b];zeros=[x for x,b in zip(r,z) if not b]
    a,b=len(ones),len(zeros);total=fsum(r);s=fsum(ones);mean=total/n
    one=sorted(ones);zero=sorted(zeros)
    lo1,hi1=prefix(one),prefix(list(reversed(one)))
    lo0,hi0=prefix(zero),prefix(list(reversed(zero)))
    exact=[0.]*(n+1)
    for u in range(b+1):
        for v in range(a+1):
            m=a+u-v
            if not 0<m<n:continue
            for news in (s+hi0[u]-lo1[v],s+lo0[u]-hi1[v]):
                mean1=news/m;mean0=(total-news)/(n-m)
                if positive and mean1<mean0:continue
                improvement=(m*(mean1-mean)**2+(n-m)*(mean0-mean)**2)/n
                exact[u+v]=max(exact[u+v],improvement)
    return np.maximum.accumulate(exact)

def brute(r,z,positive):
    n=len(z);best=[0.]*(n+1)
    for k in range(n+1):
        for inds in combinations(range(n),k):
            q=z.copy();q[list(inds)]=1-q[list(inds)]
            if len(set(q))!=2:continue
            mu0,mu1=[np.mean(r[q==j]) for j in (0,1)]
            if positive and mu1<mu0:continue
            gain=np.var(r)-np.mean((r-np.where(q==1,mu1,mu0))**2)
            best[k]=max(gain,best[k])
    return np.maximum.accumulate(best)

def replay(data,details):
    source,_=collect(read_table(data));scored=[e for e in source if e["y"] is not None]
    lookup={int(r["Brow"]):r for r in details}
    assert len(lookup)==len(scored)==1766
    maxdiff=0.
    for pair in {e["pair"] for e in scored}:
        tr=[e for e in scored if e["pair"]!=pair];te=[e for e in scored if e["pair"]==pair]
        x=np.array([e["joint"] for e in tr]);y=np.array([e["y"] for e in tr])
        mu=x.mean(axis=0);sd=x.std(axis=0);sd[sd==0]=1
        z=(x-mu)/sd
        mat=np.vstack([z,np.eye(z.shape[1])])
        beta=np.linalg.lstsq(mat,np.r_[y-y.mean(),np.zeros(z.shape[1])],rcond=None)[0]
        for e in te:
            r=lookup[e["Brow"]];assert int(r["Prow"])==e["Prow"]
            assert float(r["y"])==e["y"] and int(r["flag"])==e["past"]
            assert int(r["pair"])==pair and r["recipient"]==e["recipient"]
            p=float(y.mean()+((e["joint"]-mu)/sd)@beta)
            maxdiff=max(maxdiff,abs(p-float(r["joint"])))
    assert maxdiff<1e-8
    print("independent parent replay",len(scored),"max joint prediction difference",maxdiff)

def audit(details):
    g=defaultdict(list)
    for r in details:g[r["pair"],r["recipient"]].append(r)
    info={}
    for key,rows in g.items():
        r=np.array([float(e["y"])-float(e["joint"]) for e in rows])
        z=np.array([int(e["flag"]) for e in rows])
        f=np.array([int(e["flipped_at_min_pos"]) for e in rows])
        c=np.array([float(e["correction"]) for e in rows])
        # Do not rely on the primary scorer's formula for the witness check.
        means=[np.mean(r[f==j]) for j in (0,1)]
        assert means[1]>=means[0]
        np.testing.assert_allclose(c,np.where(f==1,means[1],means[0]),atol=1e-9,rtol=0)
        pos,anysign=independent_curve(r,z,True),independent_curve(r,z,False)
        np.testing.assert_allclose(pos,primary_curve(r,z,True)[0],rtol=0,atol=1e-8)
        np.testing.assert_allclose(anysign,primary_curve(r,z,False)[0],rtol=0,atol=1e-8)
        info[key]=(len(r),np.var(r),pos,anysign,int(np.sum(f!=z)),np.mean((r-c)**2))
    def score(q,j):
        bypair=defaultdict(list)
        for (p,rec),(n,bias,pos,anysign,_,__) in info.items():
            k=q.numerator*n//q.denominator
            bypair[p].append([bias,bias-(pos if j==2 else anysign)[k]])
        a,b=np.mean([np.mean(v,axis=0) for v in bypair.values()],axis=0)
        return sqrt(a),sqrt(b),1-sqrt(b/a)
    points=sorted({Fraction(k,v[0]) for v in info.values() for k in range(v[0]+1)})
    for j in (2,3):
        q=next(q for q in points if score(q,j)[2]>=.05)
        prev=points[points.index(q)-1]
        print("independent minimum","positive" if j==2 else "anysign",q,score(q,j),"previous",prev,score(prev,j))
        if j==2:
            for n,b,p,_,k,mse in info.values():
                budget=q.numerator*n//q.denominator
                assert k<=budget
                assert abs(mse-(b-p[budget]))<1e-8
            print("verified positive witness flips",sum(v[4] for v in info.values()))
        for p in (0,1,2,5,10,12,20):print("independent",j,p,score(Fraction(p,100),j))
    rng=np.random.default_rng(1337)
    for n in range(2,10):
        for _ in range(12):
            r=rng.integers(-10,11,n).astype(float);z=rng.integers(0,2,n)
            for positive in (True,False):
                exact=brute(r,z,positive)
                np.testing.assert_allclose(independent_curve(r,z,positive),exact,rtol=0,atol=1e-10)
                np.testing.assert_allclose(primary_curve(r,z,positive)[0],exact,rtol=0,atol=1e-10)
    print("All actual group curves agree; 192 exact subset-enumeration toy checks passed for both solvers")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path);p.add_argument("details",type=Path)
    a=p.parse_args()
    with a.details.open(newline="") as f:details=list(csv.DictReader(f))
    replay(a.data,details);audit(details)
if __name__=="__main__":main()
