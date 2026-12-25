"""Locate masked residual-model calls by file and remaining candidates."""
from pathlib import Path
import sys
import numpy as np


def audit(x,y,names,split,masked,ok,local):
    train = split == 'transfer'
    z = np.dstack([x[:,:,:3],np.load(receiver)[:,:,0]])
    p = model.fit(z,ok,y,train)
    confidence = p.max(1)
    pick = p.argmax(1)
    print('file remaining trials quota_calls fixed_calls quota_no_lag quota_no_hit quota_hit')
    cutoff = np.quantile(confidence[train&~masked],.70)
    for f in sorted(set(names[~train])):
        real = (names==f)&~masked
        n = real.sum()*3//10
        limit = np.sort(confidence[real])[-n] if n else np.inf
        m = (names==f)&masked
        for size in sorted(set(ok[m].sum(1))):
            group = m & (ok.sum(1)==size)
            calls = np.flatnonzero(group&(confidence>=limit))
            available = z[calls,pick[calls],1].sum()
            hit = z[calls,pick[calls],2].sum()
            print(f.split('.')[1],size,group.sum(),len(calls),(confidence[group]>=cutoff).sum(),
                  int(len(calls)-available),int(available-hit),int(hit))


if __name__ == '__main__':
    source,cache,receiver = map(Path,sys.argv[1:])
    sys.path.insert(0,str(source.resolve()))
    import id_longgap as model
    with np.load(cache) as data:
        audit(**data)
