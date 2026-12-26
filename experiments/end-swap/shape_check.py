"""Shape-transfer diagnostic after T-3372. Reads no movement samples.
Uses the roster already independently checked, plus the reported audit
fact that three invalid gaps were the only further exclusions.
"""
from decimal import Decimal as D
from collections import Counter
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
import csv
import sys
import numpy as np


def overlap(d,width=2):
    # Trapezoid sampled at 0.1 s. All pulse widths here are >=1.
    centers=np.arange(15,76)/10
    return np.clip((width+1)/2-np.abs(centers-(3+d)),0.,1.)


def cohort(root,keys):
    assert sha256(keys.read_bytes()).hexdigest()=="e959f52b593563e549fa7ab1237ea26aa5fe482d067be80f3a985e7a8231366c"
    f=root/"S19A"/"retag.csv"
    assert sha256(f.read_bytes()).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ids={int(line.split()[1]) for line in keys.read_text().splitlines()}
    with f.open() as source:
        for i,r in enumerate(csv.DictReader(source),2):
            if i not in ids:
                continue
            n=int(r["nClicks"])
            gaps=[D(r[f"ICI{j}"]) for j in range(1,n)]
            if min(gaps)<=0:
                continue
            assert n<=41 and sum(gaps)<=3
            yield (r["Tag"],r["Bout"],r["REC"],n,D(r["TsTo"]),
                   float(sum(gaps)),float(min(3,gaps[0]*(n-1))))


def run(root,keys):
    data=list(cohort(root,keys))
    assert len(data)==596
    edges=[(i,j) for i,j in combinations(range(len(data)),2)
           if data[i][0]==data[j][0] and data[i][3]==data[j][3]
           and abs(data[i][4]-data[j][4])>=10]
    assert len(edges)==14593
    counts=Counter(data[i][0][:5] for i,j in edges)
    W=np.zeros((len(data),61))
    H=np.stack([overlap(x[5]) for x in data])
    P=np.stack([overlap(x[6]) for x in data])
    energy=unfiltered=0.
    for i,j in edges:
        target=H[i]-H[j]
        base=np.stack([np.ones(61),np.arange(-30,31)/10,
                       overlap(0),P[i],P[j]],axis=1)
        resid=target-base@np.linalg.lstsq(base,target,rcond=1e-10)[0]
        if np.linalg.norm(resid)<1e-9:
            resid[:]=0
        den=counts[data[i][0][:5]]
        W[i]+=resid/den
        W[j]-=resid/den
        unfiltered+=target@target/den
        energy+=resid@resid/den
    W/=energy
    print(f"Energy {energy:.9f} / {unfiltered:.9f}")
    print("Exact transfer before clipping, unit input, no noise")
    for width in (1,2,3):
        Q=np.stack([overlap(x[5],width) for x in data])
        val=np.sum(Q*W)
        print("width",width,"seconds",f"{val:.9f}")
        if width==2:
            assert abs(val-1.)<1e-7


    # Arbitrary event strengths on exact intercepts, trends, onset and pace.
    rng=np.random.default_rng(3360)
    size=(len(data),1)
    Y=(rng.normal(size=size)+rng.normal(size=size)*np.arange(61)
       +rng.random(size=size)*overlap(0)+rng.random(size=size)*P)
    assert abs((W*Y).sum())<1e-7
    # Construct a trace attaining the most favorable onset-only coefficient.
    # Sample the same continuous class at its exact piecewise-linear knots.
    waveforms=[]
    for left,right in product(range(15,26),range(35,46)):
        waveforms.append(overlap((left+right)/20-3,(right-left)/10))
    templates=np.stack(waveforms)
    post=np.zeros_like(W)
    for tag in sorted({r[0] for r in data}):
        idx=np.array([r[0]==tag for r in data])
        score=W[idx]@templates.T
        best=np.maximum(score,0).sum(0).argmax()
        post[idx]=np.log(2)*(score[:,best]>0)[:,None]*templates[best]
    print(f"Attained onset-only ceiling {(W*post).sum():.9f}")


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
