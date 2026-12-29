"""Reproduce the gap-order calculation using matrix whitening and interpolation."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import turn_inputs as data
import turn_score as primary
import numpy as np


def direct(a,m):
    pair=np.stack((a,m),axis=-1)
    H=pair.transpose(0,2,1)@pair
    wa=np.linalg.inv(np.linalg.cholesky(H[:-1]))
    d=np.linalg.eigvalsh(wa@H[1:]@wa.transpose(0,2,1))
    radius=np.rad2deg(np.arccos(np.sqrt(np.minimum(d[:,0],1/d[:,1]).clip(0,1))))
    scale=np.linalg.norm(pair,axis=1)
    marginal=np.rad2deg(np.arccos(np.exp(-abs(np.diff(np.log(scale),axis=0))))).max(1)
    return radius,marginal


def vectors(times,z,rate):
    a=z.reshape(len(z),-1)
    change=a[2:]+a[:-2]-2*a[1:-1]
    middle=np.arange(1,len(a)-1)+(.5 if z.ndim==1 else 0.)
    x=times[:,:,None]*rate+np.arange(-2,3)
    inputs=np.stack([np.interp(x,middle,w) for w in change.T],axis=-1)
    values=inputs.reshape(len(times),48,-1)
    norms=np.sqrt((values*values).sum(-1))
    return (values/np.where(norms>0,norms,1.)[:,:,None]).mean(axis=1)


def evaluate(view,z):
    def at(t):
        return vectors(t,z,view.rate)
    t=view.early
    a=at(t)-(at(t-17)+at(t+17))*.5
    mean=np.mean(a,axis=0)
    C=(a-mean).T@(a-mean)/len(a)
    w=np.linalg.inv(C+np.eye(len(C))*.1*C.diagonal().mean())@mean
    times=view.late
    rev=np.column_stack((times[:,0],times[:,0,None]+
                         np.cumsum(np.diff(times,axis=1)[:,::-1],axis=1)))
    rev[:,-1]=times[:,-1]
    return np.column_stack([.5+.5*np.sign((at(times+lag)-at(rev+lag))@w)
                            for lag in (0,-17,17)])


def main(args):
    scores=[]
    counts=0
    errors=[]
    for v in data.views(args,False):
        _,z=primary.signals(v)
        r,d=direct(v.a,v.m)
        early,_=direct(v.a,np.roll(v.m,1,axis=0))
        late,_=direct(v.a,np.roll(v.m,-1,axis=0))
        check=[r,d,r-d,early,late,v.a]
        credits=[]
        for observed,other in zip(z,check):
            errors.append(np.max(abs(observed-other)))
            original=primary.score(v,observed)
            new=evaluate(v,other)
            assert np.array_equal(new,original)
            credits.append(new.mean(0))
            counts+=new.size
        scores.append((v.date,np.stack(credits)))
    groups=sorted({day for day,_ in scores})
    assert len(groups)==9
    days=np.stack([np.mean([s for day,s in scores if day==k],axis=0)
                   for k in groups])
    print('compared block decisions',counts)
    print('largest radius difference, degrees',f'{max(errors):.3g}')
    print('date-balanced original, mean shifted')
    for name,row in zip(primary.LABELS,days.mean(0)):
        print(name,f'{row[0]:.6f}',f'{row[1:].mean():.6f}')


if __name__=='__main__':
    main(data.parse())
