"""Specificity diagnostic for real marks on additional dates."""
from pathlib import Path
import sys
import numpy as np


def blocks(names,y,ok):
    for f in np.unique(names):
        rows = np.flatnonzero(names==f)
        with np.load(root/'twoarrays-interior'/(Path(f).stem+'.npz')) as z:
            times,labels = z['times'],z['labels']
        pos = 0
        for w in range(9):
            t = times-20*w
            keys = [k for k in np.unique(labels) if ((labels==k)&(t>=2)&(t<7)).sum()>=5]
            if len(keys)<2:
                continue
            marks = labels[(t>=12.02)&(t<16)]
            idx = rows[pos:pos+len(marks)]
            pos += len(marks)
            assert np.all(ok[idx].sum(1)==len(keys))
            assert list(y[idx]) == [keys.index(k) if k in keys else -1 for k in marks]
            if len(idx):
                yield idx
        assert pos == len(rows)


def run(x,y,split,ok,masked,names,local):
    train = split == 'transfer'
    use = ~train & ~masked
    files,target = names[use],y[use]
    parts = [np.flatnonzero(files==f) for f in np.unique(files)]
    def score(p):
        c = p.max(1)
        chosen = np.concatenate([g[np.argsort(-c[g],kind='stable')[:3*len(g)//10]] for g in parts])
        return int((p[chosen].argmax(1)==target[chosen]).sum())
    available = model.fit(x[:,:,:2],ok,y,train)[use]
    full = model.fit(x[:,:,:3],ok,y,train)[use]
    print('full',score(full),'available',score(available))
    # Evaluate both settings on test slots only. Training is unchanged.
    odds = []
    for value in (0,1):
        v = x[:,:,:3].copy()
        v[use,:,2] = value
        p = model.fit(v,ok,y,train)[use]
        odds.append(p/(1-p.sum(1,keepdims=True)))
    def restore(flags):
        o = np.where(flags,odds[1],odds[0])
        return o/(1+o.sum(1,keepdims=True))
    flags = x[use,:,2].astype(bool)
    assert np.allclose(full,restore(flags))
    groups = list(blocks(files,target,ok[use]))
    movable = [g for g in groups if np.any(flags[g] != flags[g[0]])]
    print('blocks',len(groups),'queries',len(files),'varying blocks',len(movable),
          'queries therein',sum(map(len,movable)))
    rng = np.random.default_rng(1648)
    result = []
    for _ in range(999):
        shuffled = flags.copy()
        for g in movable:
            shuffled[g] = np.roll(flags[g],rng.integers(1,len(g)),axis=0)
        result.append(score(restore(shuffled)))
    print('min median max',min(result),np.median(result),max(result),
          'at_least_observed',sum(h>=score(full) for h in result))


if __name__ == '__main__':
    source,root,cache = map(Path,sys.argv[1:])
    sys.path.insert(0,str(source.resolve()))
    import id_longgap as model
    with np.load(cache) as data:
        run(**data)
