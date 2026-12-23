"""Recount using the checked T-973 rows and independent CDF integrals."""
import sys
from collections import Counter
from math import log
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coda_ensemble as m


def features(v):
    a,b,c = v
    t = sum(v)
    x,y,z = v/t
    sizes = sorted(v)
    s,h = sorted([abs(y-x),abs(z-y)])
    return [*map(log,[t,a,b,c,*sizes]),x,y,z,(sizes[2]-sizes[0])/t,
            log(c)-log(a),2*log(b)-log(a)-log(c),s+h,
            sum(j*log(1/j) for j in (x,y,z)),s,h]


def choices(train,test):
    def prepare(t):
        # Use these same binary64 log coordinates to resolve exact ties.
        a,b,c = np.log(t).T
        x,y,z = np.sort(np.log(t),axis=1).T
        return [(a,b,c),(x,y,z),(np.log(t[:,0]+t[:,1]+t[:,2]),)]
    archive = prepare(train[2])
    queries = prepare(test[2])
    days = np.asarray(train[0])
    for group,values in zip(archive,queries):
        result = np.empty((len(test[0]),len(set(days))),dtype=int)
        for j,day in enumerate(sorted(set(days))):
            idx = np.where(days==day)[0]
            distances = np.full(len(test[0]),np.inf)
            for i in idx:
                q = sum((col-a[i])**2 for col,a in zip(values,group))
                better = q<distances
                result[better,j] = i
                distances[better] = q[better]
        yield result


def cdf(selected,truth):
    # Integral from the least to greatest forecast. Extend if y lies outside.
    x = np.sort(selected,axis=1)
    lo,hi = x[:,:-1],x[:,1:]
    p = np.arange(1,x.shape[1])[None,:,None]/x.shape[1]
    y = truth[:,None,:]
    middle = np.clip(y,lo,hi)
    integral = ((middle-lo)*p*p+(hi-middle)*(1-p)**2).sum(1)
    return integral+np.maximum(0,x[:,0]-truth)+np.maximum(0,truth-x[:,-1])


def weighted(u,y,days):
    weights = Counter(days)
    w = np.asarray([1/(weights[d]*len(weights)) for d in days])
    values = []
    for col,target in zip(u.T,y.T):
        order = np.argsort(col)
        x = col[order]
        p = np.cumsum(w[order])[:-1]
        left = np.r_[0,np.cumsum(np.diff(x)*p**2)]
        right = np.r_[np.cumsum((np.diff(x)*(1-p)**2)[::-1])[::-1],0]
        j = np.searchsorted(x,target)
        lower = np.maximum(0,j-1)
        upper = np.minimum(len(x)-1,j)
        at = np.r_[0,p,1][j]
        loss = left[lower]+right[upper]+(target-x[lower])*at**2+(x[upper]-target)*(1-at)**2
        values.append(loss)
    return np.asarray(values).T


def verify(train,test):
    truth = np.array([features(v) for v in test[3]])
    starts = np.array([features(v) for v in test[2]])
    endings = np.array([features(v) for v in train[3]])
    out = []
    for idx,original in zip(choices(train,test),m.choices(train,test),strict=True):
        np.testing.assert_array_equal(idx,original)
        out.append(np.vstack([cdf(endings[idx[i:i+64]],truth[i:i+64])
                              for i in range(0,len(test[0]),64)]))
    out.append(weighted(endings,truth,train[0]))
    out.append(cdf(starts[:,None,:],truth))
    scores = np.stack(out,axis=2)
    expected = m.losses(train,test)
    np.testing.assert_allclose(scores,expected,atol=1e-10,rtol=0)
    counts = Counter(test[0])
    w = np.array([1/counts[d] for d in test[0]])
    means = np.average(scores,axis=0,weights=w)
    return means,np.max(abs(expected-scores)),scores.size


if __name__=='__main__':
    data = m.panels(m.arguments().paths)
    total = 0
    for src in ('S01','S02','noGAL'):
        for dst in ('S782M','S03','S28V'):
            means,error,n = verify(data[src],data[dst])
            for key,v in zip(m.TARGETS,means):
                print('checked',src,dst,key,*np.round(v,9))
            print('verified',src,dst,n,'max difference at most',10**np.ceil(np.log10(error)))
            total += n
    print('checked scores',total)
