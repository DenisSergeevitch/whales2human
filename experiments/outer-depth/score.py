"""Locked forecasts. All reported rows are aggregates."""
from itertools import groupby
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from episodes import inputs,episodes,features


def complete(row):
    return all(np.isfinite(row.after))


def matrices(rows):
    x,y=map(np.asarray,zip(*(features(r) for r in rows)))
    groups=np.array([r.group for r in rows])
    weights=np.array([1/np.sum(groups==g) for g in groups],float)
    return x,y,weights/weights.sum(),groups


def fit(rows):
    x,y,w,g=matrices(rows)
    mean=w@x
    cent=w@y
    sd=np.sqrt(w@((x-mean)**2))
    constant=np.ptp(x,axis=0)==0
    sd[constant]=1
    def transform(xx):
        out=(xx-mean)/sd
        out[:,constant]=0
        return out
    z=transform(x)
    a=(z*w[:,None]).T
    beta=np.linalg.solve(a@z+0.25*np.eye(z.shape[1]),a@(y-cent))
    def predict(xx,z):
        yhat=cent+transform(xx)@beta
        delta=5*np.clip((z-yhat[:,2])/np.log(1.2),-1,1)
        return yhat[:,:2],delta
    return predict,mean[:3].mean()


def mse(err,weights):
    return weights@np.column_stack((err,err.sum(axis=1)))**2


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def score(rows,predict,current,short=False):
    used=[r for r in rows if complete(r)]
    if not used:
        print("no complete test episode")
        return
    x,y,w,g=matrices(used)
    p,add=predict(x,y[:,2])
    err=y[:,:2]-p
    orig=mse(err,w)
    new=mse(err-add[:,None],w)
    gains=orig-new
    print('episodes, runs, gain (shallow, deep, closure) m2, closure %',
          len(used),len(set(g)),fmt(gains),fmt([100*gains[2]/orig[2]]))
    if short:
        return
    print('MSE shallow deep closure')
    for key,baseline in [('fixed',0),('continue',x[:,[6,8]]*[1,-1]),
                         ('half return',(current-x[:,[0,2]])*[0.5,-0.5]),('ridge',p),
                         ('pace',p+add[:,None])]:
        print(key,fmt(mse(y[:,:2]-baseline,w)))
    q=2*add
    improvement=q*(2*err.sum(axis=1)-q)
    runs=np.array([np.mean(improvement[g==k]) for k in sorted(set(g))])
    assert np.isclose(runs.mean(),gains[2])
    if len(runs)>1:
        leave=(runs.sum()-runs)/(len(runs)-1)
        print('positive runs and leave-one range',int(np.sum(runs>0)),fmt([min(leave),max(leave)]))
    b=np.random.default_rng(442008).choice(runs,(10000,len(runs)),replace=True).mean(axis=1)
    print('bootstrap closure gain 2.5%,97.5%',fmt(np.percentile(b,[2.5,97.5])))
    print('clipped, mean absolute proposed closure m',int(np.sum(abs(q)==10)),fmt([w@abs(q)]))
    k_slope=2*(w@(q*q))
    if k_slope>0:
        print('gain after 1x,2x and neutral k',fmt([gains[2]+k_slope,gains[2]+2*k_slope,-gains[2]/k_slope]))
        print('endpoint perturbation threshold m',fmt([abs(gains[2])/(4*(w@abs(q)))]))
        for k in (1,2):
            check=mse(err+k*add[:,None],w)-mse(err+(k-1)*add[:,None],w)
            assert np.isclose(check[-1],gains[2]+k*k_slope)


def missing(test,predict):
    x,y,w,g=matrices(test)
    p,add=predict(x,y[:,2])
    endpoints=np.array([r.after for r in test])
    scores=[]
    for endpoint in (0,1500):
        a=np.where(np.isfinite(endpoints),endpoints,[endpoint,1500-endpoint])
        actual=(a[:,0]-a[:,1])+x[:,11]
        d=actual-p.sum(axis=1)
        scores.append(4*add*(d-add))
    print('issued-test sharp lower, upper m2',fmt([w@np.min(scores,axis=0),w@np.max(scores,axis=0)]))


def run(data,step):
    print('forward' if step==1 else 'reverse')
    cases=episodes(data,step)
    for phase in ('train','test'):
        sub=[r for r in cases if r.phase==phase]
        print(phase,'runs with issue, with complete outcome',
              len({r.group for r in sub}),len({r.group for r in sub if complete(r)}))
    train=[r for r in cases if r.phase=='train' and complete(r)]
    test=[r for r in cases if r.phase=='test']
    if not train or not test:
        print('cannot fit or issue')
        return
    predict,current=fit(train)
    score(test,predict,current)
    missing(test,predict)
    if step==1:
        print('known days')
        score([r for r in test if r.kind],predict,current,True)
        print('first issue in each run')
        score([next(s) for _,s in groupby(test,key=lambda r:r.group)],predict,current,True)


if __name__=='__main__':
    data=inputs(sys.argv[1])
    for step in (1,-1):
        run(data,step)
