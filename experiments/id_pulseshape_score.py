"""Balanced across-date verification and two transfer checks."""
from collections import Counter
import sys
import warnings
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression


def verify(features,train,test,gallery=None):
    tr = np.flatnonzero(train)
    i,j = np.triu_indices(len(tr),1)
    i,j = tr[i],tr[j]
    cross = days[i]!=days[j]
    i,j = i[cross],j[cross]
    same = y[i]==y[j]
    if len(set(same)) < 2:
        return None
    cells = [tuple(sorted(pair)) for pair in zip(y[i],y[j])]
    sizes = Counter(cells)
    groups = Counter(a==b for a,b in sizes)
    w = np.array([len(tr)/(2*groups[s]*sizes[k]) for k,s in zip(cells,same)])
    x = features[i,j]
    mu = np.average(x,axis=0,weights=w)
    sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=w))
    sd[np.ptp(x,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        model.fit((x-mu)/sd,same,sample_weight=w)
    if gallery is not None:
        tr = gallery
    d = features[np.ix_(test,tr)].reshape(-1,len(mu))
    p = model.predict_proba((d-mu)/sd)[:,1].reshape(-1,len(tr))
    names = np.unique(y[tr])
    scores = []
    for name in names:
        select = y[tr]==name
        per = [p[:,select&(days[tr]==t)].mean(1) for t in np.unique(days[tr][select])]
        scores.append(np.mean(per,axis=0))
    if gallery is not None:
        return np.array(scores).T
    return np.array([names[r.argmax()] if r.max()>=.8 and sum(r==r.max())==1 else '-'
                     for r in np.array(scores).T])


def counts(rows):
    day,truth,missing,pred = np.array(rows,dtype=object).T
    return (missing.sum(),((pred!='-')&missing).sum(),(~missing.astype(bool)).sum(),
            (truth==pred).sum(),((truth!=pred)&(pred!='-')&~missing.astype(bool)).sum())


def evaluate(name,x):
    rows = []
    for d in dates:
        test = np.flatnonzero((days==d)&keep)
        for hidden in sorted(set(y[test])):
            issued = verify(x,(days!=d)&(y!=hidden),test)
            rows.extend((d,a,a==hidden,b) for a,b in zip(y[test],issued))
    print('all',name,*counts(rows))
    for d in dates:
        print('date',name,d,*counts([r for r in rows if r[0]==d]))
        print('drop',name,d,*counts([r for r in rows if r[0]!=d]))
    for k in sorted(set(r[1] for r in rows)):
        print('label',name,k,*counts([r for r in rows if r[1]==k]))
    earlier = []
    for d in np.unique(days):
        test = np.flatnonzero(days==d)
        issued = verify(x,days<d,test)
        if issued is not None:
            earlier.extend((d,a,a not in y[days<d],b) for a,b in zip(y[test],issued))
    print('prior',name,*counts(earlier))
    out = verify(x,np.ones(len(y),bool),np.arange(len(y),len(x)))
    for c,v in enumerate(np.split(out,2),1):
        print('year',name,c,sum(v!='-'),[(int(k),str(a)) for k,a in zip(idx,v) if a!='-'])


if __name__ == '__main__':
    with np.load(sys.argv[1]) as z:
        pairs,days,y,keep,idx,dates = (z[k] for k in ('pairs','days','labels','keep','idx','dates'))
    print('group method [key] missing false known correct wrong')
    evaluate('original',pairs[:,:,:40])
    for k,start in [('wave',40),('magnitude',43),('early',46)]:
        evaluate(k,np.concatenate([pairs[:,:,:40],pairs[:,:,start:start+3]],axis=2))
