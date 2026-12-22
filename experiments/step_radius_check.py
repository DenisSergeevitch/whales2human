"""T-916. Share only the screened raw windows, recompute via distances and QR."""
from collections import defaultdict
from itertools import pairwise
from math import cos, degrees, dist, fsum, log, log1p, remainder, sin, tau
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from step_windows import cases, SEC


def check_geometry(vectors):
    lengths=[dist(a,b) for a,b in pairwise(vectors)]
    total=fsum(lengths)
    radius=max(dist(vectors[0],x) for x in vectors)
    return log1p(total),log1p(max(lengths)),radius/total if total else 0.


def features(p,a,motion,vectors,endpoint):
    x=[1.,log((a.start-p.start)/SEC)]
    for c in (p,a):
        x.append(log(sum(c.gaps[:3])/SEC))
    before=slice(endpoint-60,endpoint+1)
    for j,seq in enumerate(motion[:,before]):
        steps=[v-u for u,v in pairwise(seq)]
        if j:
            steps=[degrees(remainder(delta,tau)) for delta in steps]
        end=seq[-1]
        if j==3:
            x.extend([sin(end),cos(end)])
        else:
            x.append(degrees(end) if j else end)
        x.extend((fsum(steps),fsum(map(abs,steps))))
    x.extend(check_geometry(vectors[before]))
    x.extend([log(p.gaps[0]/SEC),log((a.gaps[1]+a.gaps[2])/SEC)])
    x.extend([log(a.gaps[0])-log(p.gaps[0]),log(a.gaps[0]/SEC)])
    y=check_geometry(vectors[-61:] if endpoint==120 else vectors[60:121])[2]
    return x,y


def predict(matrix,truth,holdout,penalize):
    x=matrix[~holdout]
    y=truth[~holdout]
    if penalize:
        scale=x.std(axis=0)
        scale[scale<1e-12]=1
        scale[0]=0.
        x=np.vstack((x,np.diag(np.sqrt(10)*scale)))
        y=np.r_[y,np.zeros(len(scale))]
    q,r=np.linalg.qr(x)
    coef=np.linalg.solve(r,q.T@y)
    return matrix[holdout]@coef


def check(observations,endpoint):
    by_day=defaultdict(list)
    for d,p,a,motion,vectors in observations:
        by_day[d].append(features(p,a,motion,vectors,endpoint))
    pairs=[entry for d in sorted(by_day) for entry in by_day[d]]
    days=np.array([d for d in sorted(by_day) for entry in by_day[d]])
    x,y=map(np.array,zip(*pairs))
    ratio=x[:,:-1]
    separate=np.delete(x,-2,axis=1)
    designs=[x[:,:-4],np.delete(x,[-4,-3,-1],axis=1),x[:,:-2],ratio,separate]
    daily=[]
    mode="future" if endpoint==120 else "prior"
    for day in sorted(by_day):
        hold=days==day
        losses=[np.mean(abs(predict(z,y,hold,True)-y[hold])) for z in designs]
        r,s=(predict(z,y,hold,False) for z in (ratio,separate))
        np.testing.assert_allclose(r,s,rtol=1e-9,atol=1e-10)
        print(mode,day,len(by_day[day]),*np.round(losses,10))
        daily.append(losses)
    print("summary",mode,len(y),len(daily),*np.round(np.mean(daily,axis=0),10))
    return np.array([base-extra for _,_,base,extra,_ in daily])


if __name__=="__main__":
    observations=list(cases(Path(sys.argv[1])))
    future,prior=(check(observations,end) for end in (120,60))
    rng=np.random.default_rng(4012)
    ix=rng.choice(len(future),size=(9999,len(future)),replace=True)
    for name,change in (("future",future),("prior",prior),("future-prior",future-prior)):
        interval=np.percentile(change[ix].mean(1),[2.5,97.5])
        omitted=[np.delete(change,k).mean() for k in range(len(change))]
        print("gain",name,*np.round([change.mean(),*interval,min(omitted),max(omitted)],10),
              int((change>0).sum()))
