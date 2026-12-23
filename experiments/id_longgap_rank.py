"""Exploratory ranking checks at fixed, externally chosen budgets."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np


def rank(x,ok,y,split,name,multi,masked):
    cap = Counter()
    for part,group,day,stamp,i,c in one.run(src,root):
        if part == 'transfer' and group == 'multi':
            cap[stamp] += c['sparse_both']['calls']
    assert sum(cap.values()) == 160
    train = split == 'SAV'
    use = (split == 'transfer') & multi & ~masked
    scores = {'full':model.fit(x,ok,y,train),
              'unmasked':model.fit(x,ok,y,train & ~masked),
              'level':model.fit(x[:,:,6:],ok,y,train),
              'spec':model.fit(x[:,:,[0,1,2,3,4,5,12]],ok,y,train)}
    cand = {k:(v.argmax(1),v.max(1)) for k,v in scores.items()}
    distance = np.where(ok,x[:,:,0],np.inf)
    pick = distance.argmin(1)
    sorted_d = np.sort(distance,axis=1)
    cand['radius'] = pick,-x[np.arange(len(y)),pick,2]
    cand['gap'] = pick,sorted_d[:,1]-sorted_d[:,0]
    print('budget file method calls correct outsider_calls')
    for budget in ('two_arrays','fraction','all'):
        rows = []
        for f in np.unique(name[use]):
            loc = np.flatnonzero(use & (name == f))
            stamp = f.split('.')[1]
            n = {'two_arrays':cap[stamp],'fraction':3*len(loc)//10,'all':len(loc)}[budget]
            for method,(choice,conf) in cand.items():
                idx = loc[np.argsort(-conf[loc],kind='stable')[:n]]
                rows.append((stamp,method,n,(choice[idx]==y[idx]).sum(),(y[idx]<0).sum()))
        for method in cand:
            counts = np.sum([r[2:] for r in rows if r[1] == method],axis=0)
            print(budget,'all',method,*counts)
        for row in rows:
            print(budget,*row)


if __name__ == '__main__':
    cache,anchor,replay,lag,mono,src,root = map(Path,sys.argv[1:])
    sys.path[:0] = [str(p.resolve()) for p in (Path(__file__).parent,anchor,replay,lag,mono,src)]
    import id_longgap as model
    import id_oneanchor as one
    import id_relink
    import id_lagtag
    import id_lagtag_gate
    import id_crossmono_repeat
    one.replay,one.tag,one.gate,one.repeat = id_relink,id_lagtag,id_lagtag_gate,id_crossmono_repeat
    one.gate.folder = root
    with np.load(cache) as data:
        rank(**data)
