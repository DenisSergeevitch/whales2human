"""T-916. Compare the gap ratio with prior motion and separate first gaps."""
from math import log, sin, cos
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from step_windows import cases, SEC


def geometry(acc):
    steps=np.linalg.norm(np.diff(acc,axis=0),axis=1)
    path=steps.sum()
    maximum=np.linalg.norm(acc[1:]-acc[0],axis=1).max()
    return maximum/path if path else 0.,np.log1p(path),np.log1p(steps.max())


def design(p,a,raw,acc,prior):
    # Relative to tick j at or immediately before A's fourth mark.
    # Main controls j-60:j, target j+1:j+61. Prior controls j-120:j-60,
    # target j-60:j. Both prior windows include their common endpoint.
    t=0 if prior else 60
    start=60 if prior else 121
    moved=raw.copy()
    moved[1:]=np.degrees(np.unwrap(moved[1:],axis=1))
    base=[log((a.start-p.start)/SEC),log(sum(p.gaps[:3])/SEC),log(sum(a.gaps[:3])/SEC)]
    for i,z in enumerate(moved[:,t:t+61]):
        angle=np.radians(z[-1])
        level=[sin(angle),cos(angle)] if i==3 else [
            raw[i,t+60] if i==0 else np.degrees(raw[i,t+60])]
        base.extend(level+[z[-1]-z[0],abs(np.diff(z)).sum()])
    previous,path,peak=geometry(acc[t:t+61])
    base.extend([path,peak,previous])
    extra=[log(p.gaps[0]/SEC),log(sum(a.gaps[1:3])/SEC)]
    ratio=log(a.gaps[0]/p.gaps[0])
    absolute=log(a.gaps[0]/SEC)
    return base+extra+[ratio,absolute],geometry(acc[start:start+61])[0]


def fit(x,y,train,test,penalty=10):
    mu,sd=x[train].mean(0),x[train].std(0)
    sd[sd<1e-12]=1
    z=(x-mu)/sd
    d=z[train]
    m=y[train].mean()
    if penalty:
        w=np.linalg.solve(d.T@d+penalty*np.eye(len(sd)),d.T@(y[train]-m))
    else:
        w=np.linalg.lstsq(d,y[train]-m,rcond=None)[0]
    return m+z[test]@w,w[-1]


def evaluate(rows,prior):
    dates=np.array([row[0] for row in rows])
    x,y=map(np.array,zip(*(design(*row[1:],prior) for row in rows)))
    day_scores=[]
    mode="prior" if prior else "future"
    misses=[]
    for day in sorted(set(dates)):
        test=dates==day
        train=~test
        base=x[:,:-2]
        ratio=x[:,:-1]
        absolute=np.c_[base,x[:,-1]]
        estimates=[fit(x[:,:-4],y,train,test)[0],
                   fit(np.c_[x[:,:-4],x[:,-2]],y,train,test)[0],
                   fit(base,y,train,test)[0]]
        added,slope=fit(ratio,y,train,test)
        estimates.extend([added,fit(absolute,y,train,test)[0]])
        u,v=(fit(z,y,train,test,0)[0] for z in (ratio,absolute))
        np.testing.assert_allclose(u,v,rtol=1e-9,atol=1e-10)
        loss=abs(np.column_stack(estimates)-y[test,None])
        day_scores.append([*loss.mean(0),slope])
        print(mode,day,sum(test),*np.round(day_scores[-1],10),
              "max OLS difference",abs(u-v).max())
        for j,i in enumerate(np.flatnonzero(test)):
            _,p,a,_,_=rows[i]
            misses.append((loss[j,3]-loss[j,2],day,p.row,a.row,y[i],
                           estimates[2][j],added[j],estimates[4][j]))
    print("worst vs strong",mode,*max(misses))
    print("summary",mode,len(rows),len(day_scores),*np.round(np.mean(day_scores,0),10))
    return np.asarray(day_scores)


def uncertainty(future,prior):
    d=future[:,2]-future[:,3]
    previous=prior[:,2]-prior[:,3]
    changes=np.column_stack((d,previous,d-previous,future[:,4]-future[:,3]))
    omit=(changes.sum(0)-changes)/(len(changes)-1)
    draws=np.random.default_rng(4012).integers(len(d),size=(9999,len(d)))
    low,high=np.quantile(changes[draws].mean(1),[.025,.975],axis=0)
    for j,label in enumerate(("future","prior","future-prior","absolute-ratio")):
        print("gain",label,*np.round([changes[:,j].mean(),low[j],high[j],
              omit[:,j].min(),omit[:,j].max()],10),int((changes[:,j]>0).sum()))
    print("percent gain",100*d.mean()/future[:,2].mean())


if __name__=="__main__":
    rows=list(cases(Path(sys.argv[1])))
    print("distinct P and A rows",len({r[1].row for r in rows}),len({r[2].row for r in rows}))
    print("MAE order: original base, original ratio, strong base, ratio, absolute A, ratio slope")
    uncertainty(evaluate(rows,False),evaluate(rows,True))
