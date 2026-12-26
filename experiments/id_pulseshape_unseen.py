"""Both candidate identities and both dates excluded from fitting."""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_pulseshape_score as base


def evaluate(features):
    for ids in combinations(np.unique(y),2):
        jointly = sorted(set(days[y==ids[0]]) & set(days[y==ids[1]]))
        for a,b in combinations(jointly,2):
            candidates = np.isin(y,ids)
            train = ~candidates & (days!=a) & (days!=b)
            gallery = np.flatnonzero(candidates & (days==a))
            test = np.flatnonzero(candidates & (days==b))
            scores = base.verify(features,train,test,gallery)
            if scores is None:
                print('unsupported',*ids,a,b)
                continue
            sizes = [sum(y[group]==k) for group in (gallery,test) for k in ids]
            results = []
            for j,label in enumerate(ids):
                true,false = scores[y[test]==label][:,[j,1-j]].T
                results.append([(true>false).mean()+.5*(true==false).mean(),
                                (true>=.8).mean(),(false>=.8).mean()])
            yield ids,a,b,min(sizes),np.mean(results,axis=0),sizes


def report(name,x):
    rows = list(evaluate(x))
    for ids,a,b,n,values,sizes in rows:
        print('fold',name,*ids,a,b,*sizes,*np.round(values,6))
    for limit in [1,2]:
        selected = [r for r in rows if r[3]>=limit]
        names = sorted({r[0] for r in selected})
        dates = sorted({d for r in selected for d in r[1:3]})
        for exclude in [None]+names+dates:
            parts = []
            num = 0
            for ids in names:
                values = [v for k,a,b,n,v,s in selected if k==ids and exclude not in (k,a,b)]
                if values:
                    mean = np.mean(values,axis=0)
                    if exclude is None:
                        print('pair',limit,name,*ids,len(values),*np.round(mean,6))
                    parts.append(mean)
                    num += len(values)
            if parts:
                key = 'all' if exclude is None else '-'+('x'.join(exclude) if isinstance(exclude,tuple) else exclude)
                print('summary',limit,name,key,len(parts),num,*np.round(np.mean(parts,axis=0),6))


if __name__ == '__main__':
    with np.load(sys.argv[1]) as z:
        pairs = z['pairs']
        base.y = y = z['labels']
        base.days = days = z['days']
    print('Last three fields are two-choice accuracy, true .80 acceptance and false .80 acceptance')
    report('rhythm',pairs[:,:,:9])
    report('original',pairs[:,:,:40])
    for name,i in [('wave',40),('magnitude',43),('early',46)]:
        report(name,np.concatenate([pairs[:,:,:40],pairs[:,:,i:i+3]],axis=2))
