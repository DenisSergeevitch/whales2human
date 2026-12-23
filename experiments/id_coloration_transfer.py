"""Chronological and later-absence replay. One vote requires six matching outputs."""
from collections import Counter
import io
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import sys
import numpy as np
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
root = sys.argv[1]
with redirect_stdout(io.StringIO()):
    import id_coloration_open as base
    sys.argv = ['outsiders',root]
    o = runpy.run_path(str(here/'id_outsiders.py'))
from id_verifier_transfer import external

p,g = base.p,base.p['g']
y,day = base.y,base.day
modes = [0,2,3]
gallery = [np.c_[base.x[:,:9],base.bank[:,0,k],base.peaks[:,0]] for k in (0,1)]


def assess(train,query):
    calls = []
    for k in range(2):
        test = np.vstack([np.c_[r,b[:,m,k],z[:,m]] for m in modes for r,b,z in [query]])
        pred,_ = base.verify(gallery[k][train],y[train],day[train],test)
        calls.append(np.array(pred,dtype=object).reshape(3,-1))
    together = np.where(calls[0]==calls[1],calls[0],None)
    return together[0],np.where((together==together[:1]).all(0),together[0],None)


totals = [Counter(),Counter()]
for d in sorted(set(day)):
    train,test = day<d,day==d
    i,j = np.triu_indices(len(y),1)
    use = train[i]&train[j]&(day[i]!=day[j])
    if len(set(y[i[use]]==y[j[use]]))<2:
        continue
    for k,pred in enumerate(assess(train,(base.x[test,:9],base.bank[test],base.peaks[test]))):
        counts = Counter()
        for a,b in zip(y[test],pred):
            if a in set(y[train]):
                status = 'right' if a==b else 'withheld' if b is None else 'wrong'
            else:
                status = 'rejected' if b is None else 'false'
            counts[status]+=1
        print(d,k,sorted(counts.items()))
        totals[k].update(counts)
for k,out in enumerate(totals):
    print('earlier',k,sorted(out.items()))
assert totals[0]==Counter(right=30,wrong=1,withheld=101,rejected=12)

ids,original = external(o,dict(features=base.features))
for channel in (0,1):
    for i in ids:
        g['links'][i] = o['linked'][i],o['times'][i,channel]
        g['audio'][i] = o['resample_poly'](o['audio'][i,channel].astype(float),147,320)
    b = np.array([list(base.study.features(p,i)) for i in ids]).reshape(13,5,2,30)
    z = np.array([[base.lag(v) for v in base.study.filtered(p,i)] for i in ids])
    x = original[13*channel:13*(channel+1)]
    assert np.allclose(x[:,9:],np.c_[b[:,0,0],z[:,0]])
    for k,pred in enumerate(assess(np.ones(len(y),bool),(x[:,:9],b,z))):
        print('2007 channel',channel+1,k,[(i,str(a)) for i,a in zip(ids,pred) if a is not None])
