"""Independent S01 audit for #62. Pass the original dialogue CSV."""
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace as Row

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit

DAYS = "106a 114b 119b 061b 078a 085a 090a".split()
S = 10**9
QUICK = 180*10**6
EPS = 2*10**6
PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def build(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN
    def ns(x):
        return round(D(x)*S)
    recs, focal = defaultdict(list), defaultdict(list)
    with path.open(newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec = row['REC']
            tag = rec[2:6]
            if tag[:3] not in {d[:3] for d in DAYS}:
                continue
            t = ns(row['TsTo'])
            gaps = [ns(row[f'ICI{j}']) for j in range(1, int(row['nClicks']))]
            r = Row(rec=rec, tag=tag, i=i, wearer=int(row['Whale'])==1,
                    t=t, gap=gaps[0] if gaps else 0, gaps=gaps,
                    times=np.cumsum([t, *gaps]), disputed=False)
            if r.wearer and len(gaps) >= 3:
                focal[tag[:3], len(gaps)].append(r)
            if tag in DAYS:
                recs[rec].append(r)
    for group in focal.values():
        for x,y in combinations(group,2):
            if x.tag != y.tag and max(abs(a-b) for a,b in zip(x.gaps,y.gaps)) <= EPS:
                x.disputed=y.disputed=True

    result={}
    for rec,calls in recs.items():
        calls.sort(key=lambda c: (c.t,c.i))
        # Precompute earliest competing arrival for both opening marks.
        marks = np.array([(t,c.i) for c in calls for t in c.times])
        for c in calls:
            others=marks[marks[:,1]!=c.i,0]
            c.conflict=min((int(q) for t in c.times[:2] for q in others[abs(others-t)<=EPS]),default=np.inf)
        for a,b in zip(calls,calls[1:]):
            if a.wearer or not b.wearer or b.disputed:
                continue
            if not QUICK <= b.t-a.t <= 1500*10**6:
                continue
            if not min(a.gap,b.gap)>0 or min(a.conflict,b.conflict)<np.inf:
                continue
            # Quantities known at A onset, ties sorted from highest row downward.
            x=[(b.t-a.t)/S]
            flags=[]
            labels=[]
            repeat=.5
            for role in (True,False):
                window=[c for c in reversed(calls) if c.wearer==role and a.t-16*S<=c.t<a.t]
                x.append(len([c for c in window if c.t>=a.t-10*S]))
                x.append(16 if not window else (a.t-window[0].t)/S)
                quick=[]
                for c in window:
                    complete=(c.gap>0 and c.t+max(QUICK,c.gap)<=a.t and not c.disputed and c.conflict>a.t)
                    quick.append(int(c.gap<=QUICK) if complete else -1)
                for k in (quick+[-1,-1])[:2]:
                    flags.extend([k==1,k<0])
                vals=[k for k in quick if k>=0]
                if role and vals:
                    repeat=(1+2*vals[0])/4
                labels+=vals
            x.append((1+sum(labels))/(2+len(labels)))
            result[(a.i,b.i)]=Row(tag=b.tag,rec=b.rec,stamp=b.t,features=x,flags=flags,
                                   signal=a.gap<=QUICK, y=b.gap<=QUICK,repeat=repeat)
    return result


def solve(x,y):
    # Solve the score equations with Levenberg–Marquardt and numerical Jacobian.
    penalty=np.repeat(5.,x.shape[1])
    penalty[0]=0
    def score(w):
        return x.T@(expit(x@w)-y) + w*penalty
    solved=least_squares(score,np.zeros(x.shape[1]),method="lm",ftol=1e-13,xtol=1e-13,gtol=1e-13)
    res=max(abs(score(solved.x)))
    if not (solved.success and res<1e-9):
        raise ValueError(res)
    return solved.x


def replay(data):
    keys=sorted(data)
    tag=np.array([data[k].tag for k in keys])
    numeric=np.array([data[k].features for k in keys])
    flags=np.array([data[k].flags for k in keys])
    cue=np.array([data[k].signal for k in keys])
    y=np.array([data[k].y for k in keys],float)
    out=np.zeros((2,len(keys)))
    full=np.zeros_like(out)
    for d in [*DAYS,None]:
        if d:
            te=tag==d
            tr=~te
            if not te.any():
                print(d,"empty")
                continue
            pred=out
        else:
            te=tr=np.ones(len(keys),bool)
            pred=full
        z=numeric-numeric[tr].mean(0)
        std=np.sqrt(np.mean(z[tr]**2,axis=0))
        z/=np.where(std>0,std,1)
        x=np.column_stack([np.ones(len(keys)),z,flags,cue])
        for j,m in enumerate([x[:,:-1],x]):
            coef=solve(m[tr],y[tr])
            pred[j,te]=expit(m[te]@coef)
        if not d:
            print("full fitted cue slope",coef[-1])
            continue
        gain=((pred[0]-y)**2-(pred[1]-y)**2)[te]
        print(d,te.sum(),cue[te].sum(),int(y[te].sum()),gain.mean(),gain.std(ddof=1) if len(gain)>1 else None)
    dates=sorted(set(tag))
    wt=np.array([1/(len(dates)*np.sum(tag==d)) for d in tag])
    print("OOF loss, gain",((out-y)**2)@wt, wt@((out[0]-y)**2-(out[1]-y)**2))
    print("yield CV",np.sqrt((np.var([(tag==d).sum() for d in DAYS],ddof=1)-len(keys)/7)/(len(keys)/7)**2))
    b,a = full
    d = a-b
    for name,w in [("equal",wt), ("pooled",np.full(len(a),1/len(a)))]:
        print(name, "max, correct update, largest movement",
              w@(d*(2*(d>0)-a-b)), w@(d*d), max(abs(d)))
    return keys, y, tag, cue, full, out


if __name__ == "__main__":
    import sys
    keys, y, tag, cue, full, out = replay(build(Path(sys.argv[1])))
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow(["a","b","tag","cue","y","b_full","a_full","b_oof","a_oof"])
            for k,d,u,v,*p in zip(keys,tag,cue,y,*full,*out,strict=True):
                w.writerow([*k,d,int(u),int(v),*p])
