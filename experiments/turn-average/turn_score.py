"""Use the required radius as a scalar input to the frozen gap-order test."""
import itertools
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import turn_inputs as data
import numpy as np
from turn_geometry import spreads, dot

SHIFTS=np.array([0.,-17.,17.])
LABELS=['joint','separate','difference','earlier M','later M','original A']


def signals(view):
    a,m=view.a,view.m
    r,d,small,large=spreads(a,m)
    if view.reflected:
        # Blaming the other sensor flips both first axes, a joint reflection.
        flip=np.array([-1.,1.,1.])
        for offset in (-1,0,1):
            u=np.roll(m,-offset,axis=0)
            assert np.array_equal(dot(a,u),dot(a*flip,u*flip),equal_nan=True)
    # No scored time comes close to a wrapped sample.
    before=spreads(a,np.roll(m,1,axis=0))[0]
    after=spreads(a,np.roll(m,-1,axis=0))[0]
    idx=np.floor(view.rate*view.late).astype(int).ravel()
    marks=[x[idx] for x in (r,d,r-d,small,large,before,after)]
    assert np.isfinite(marks).all() and (marks[2]>=-1e-6).all()
    return np.median(marks,axis=1),[r,d,r-d,before,after,a]


def blocks(values,t,rate,center):
    """Five second differences per event, per-event normalization."""
    z=np.diff(values.reshape(len(values),-1),n=2,axis=0)
    x=(t[:,None,:]+SHIFTS[None,:,None])*rate-center
    i=np.floor(x).astype(int)
    frac=(x-i)[...,None,None]
    where=i[...,None]+np.arange(-3,2)
    assert where.min()>=0 and where.max()+1<len(z)
    values=z[where]*(1-frac)+z[where+1]*frac
    assert np.all(np.isfinite(values))
    values=values.reshape(*x.shape,-1)
    norms=np.linalg.norm(values,axis=-1,keepdims=True)
    return (values/np.where(norms>0.,norms,1.)).mean(axis=2)


def score(view,values):
    center=0.5 if values.ndim==1 else 0.
    def vector(t):
        return blocks(values,t,view.rate,center)
    examples=vector(view.early)
    x=examples[:,0]-examples[:,1:].mean(axis=1)
    cov=np.cov(x.T,bias=True)
    cov+=np.eye(len(cov))*(.1*cov.trace()/len(cov))
    w=np.linalg.solve(cov,x.mean(axis=0))
    if w@cov@w<=0:
        raise ValueError('inconclusive, no calibration')
    t=view.late
    reverse=t.copy()
    reverse[:,1:-1]=t[:,0,None]+t[:,-1,None]-t[:,-2:0:-1]
    gaps=vector(t)@w-vector(reverse)@w
    return .5+.5*np.sign(gaps)


def by_date(labels,values):
    days=sorted(set(labels))
    return np.array([values[np.array(labels)==day].mean(axis=0) for day in days])


def numbers(*row):
    return ' '.join(f'{v:.6f}' for v in row)


def extremes(label,rows):
    values=np.asarray(rows)
    print(label,'minimum',numbers(*values.min(axis=0)))
    print(label,'maximum',numbers(*values.max(axis=0)))


def summarize(dates,raw):
    means=by_date(dates,np.array([b.mean(axis=0) for b in raw]))
    whole=np.vstack(raw)
    print('pooled n, credits, backward, forward',len(whole),*whole.sum(0))
    print('pooled losses',*(whole==0.).sum(0))
    print('pooled ties',*(whole==.5).sum(0))
    extremes('dates, original backward forward',means)
    def rates(a):
        m=a.mean(axis=0)
        return np.array([m[0],m[1:].mean(),m[0]-m[1:].mean()])
    base=rates(means)
    removed=np.array([rates(np.delete(means,k,axis=0)) for k in range(len(means))])
    delta=means[:,0]-means[:,1:].mean(axis=1)
    flips=sum(sum((1-s)*v for s,v in zip(sign,delta))<=0
              for sign in itertools.product((-1,1),repeat=len(delta)))
    passes=(base[0]>=.55 and base[2]>=.05 and removed[:,0].min()>=.55 and
            removed[:,2].min()>=.05 and (delta>0).sum()>=7)
    print('equal dates, displaced, difference',numbers(*base))
    print('positive dates',int(sum(delta>0)),'sign flips at least as large',flips,'of 512')
    print('omissions',len(removed),'passing both numerical thresholds',
          int(np.sum((removed[:,0]>=.55)&(removed[:,2]>=.05))))
    extremes('omissions, score difference',removed[:,[0,2]])
    merged=np.vstack((means[:-2],means[-2:].mean(axis=0)))
    merged_result=rates(merged)
    print('adjacent dates merged, both numerical thresholds',
          bool(merged_result[0]>=.55 and merged_result[2]>=.05))
    print('criteria',('passed' if passes else 'missed'))


def main(args):
    dates=[]
    sizes=[]
    all_votes=[]
    for view in data.views(args):
        med,z=signals(view)
        sizes.append(med)
        dates.append(view.date)
        all_votes.append([score(view,x) for x in z])
    print('median, joint separate difference noise-0.1% noise-0.5% earlier-M later-M')
    extremes('across views',sizes)
    print('equal dates',numbers(*by_date(dates,np.array(sizes)).mean(axis=0)))
    assert sum(group[-1][:,0].sum() for group in all_votes)==1610
    for label,series in zip(LABELS,zip(*all_votes)):
        print('gap order',label)
        summarize(dates,series)


if __name__=='__main__':
    main(data.parse())
