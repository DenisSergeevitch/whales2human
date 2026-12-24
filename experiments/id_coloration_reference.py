"""Cross fit and reference ablations on the Feb 18 stability test."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
influence = '--influence' in sys.argv
with redirect_stdout(io.StringIO()):
    import id_coloration_open as base
from id_verifier import pair_fit

y,days = base.y,base.day.astype(str)
before = days<'2005-02-18'
held = days=='2005-02-18'
jan = days=='2005-01-26'
target = y=='5703'
assert (jan&target).sum()==1
subsets = dict(full=before,drop_day=before&~jan,drop_one=before&~(jan&target),
               drop_others=before&~(jan&~target))


def classify(prob,ref,weight):
    values = []
    names = sorted(set(y[ref]))
    for name in names:
        own = ref&(y==name)
        if weight=='clip':
            values.append(prob[:,own].mean(1))
        else:
            values.append(np.mean([prob[:,own&(days==d)].mean(1) for d in sorted(set(days[own]))],axis=0))
    return np.array([names[v.argmax()] if v.max()>=.80 and sum(v==v.max())==1 else None
                     for v in np.stack(values,axis=1)],dtype=object).reshape(3,-1)



if influence:
    print('clip date label positive_support_lost right wrong withheld')
    fits = {i:before&(np.array(base.idx)!=i) for i in np.array(base.idx)[before]}
    assert len(fits)==202
else:
    fits = subsets
    print('fit gallery weighting train5703dates gallery5703clips right wrong withheld')
for fit,train in fits.items():
    matrices = []
    for k in (0,1):
        z = [np.c_[base.x[:,:9],base.bank[:,m,k],base.peaks[:,m]] for m in (0,2,3)]
        model,mu,sd,_ = pair_fit(z[0][train],y[train],base.day[train])
        queries = np.vstack([v[held] for v in z])
        distances = abs(queries[:,None]-z[0]).reshape(-1,len(mu))
        matrices.append(model.predict_proba((distances-mu)/sd)[:,1].reshape(len(queries),len(y)))
    for label,ref in subsets.items():
        if influence and label!="full":
            continue
        assert not (ref&held).any()
        for w in (['date','clip'] if label==fit=='full' else ['date']):
            decisions = np.vstack([classify(prob,ref,w) for prob in matrices])
            out = np.where((decisions==decisions[:1]).all(0),decisions[0],None)
            good = sum(out==y[held])
            reject = sum(out==None)
            if influence:
                i = list(base.idx).index(fit)
                same = y==y[i]
                lost = len(set(days[before&same]))>=2 and len(set(days[train&same]))<2
                print(fit,days[i],y[i],int(lost),good,len(out)-good-reject,reject,flush=True)
                continue
            print(fit,label,w,len(set(days[train&target])),(ref&target).sum(),good,len(out)-good-reject,reject)
