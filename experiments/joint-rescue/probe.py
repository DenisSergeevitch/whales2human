"""T-4992. Offline diagnostics on the synthetic training features only."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # set thread counts
import numpy as np
from sklearn.base import clone
from model import FEATURES, train
from dispatch import read, digest, decisions


def mask(fit, x):
    return fit.predict_proba(x)[:, 1] >= 0.5


def probe(work):
    a=read(work,'T')
    print("ordered training rows",len(a))
    y=np.arange(len(a))%2
    fitted=train(work)
    for k in ('S','X'):
        t=a[:,FEATURES[k]]
        raw=fitted[k][0]
        print(k,'raw input, train mask',digest(t.astype('<f8')),digest(mask(raw,t).astype('u1')))
        # Exploratory controls selected after a local comparison.
        # These are other fits, never a replacement for the reference run.
        for scale in (16,1):
            codes=np.rint(t*scale).astype('<i4')
            x=codes.astype(np.float64)/scale
            model=clone(raw).fit(x,y)
            print(k,'scale',scale,'codes, train mask',digest(codes),digest(mask(model,x).astype('u1')))
        # A common-input control independent of the simulator and of the platform RNG.
        # Replace the first feature by an integer score weakly linked to class.
        i=np.arange(len(t),dtype=np.int64)[:,None]
        j=np.arange(1,t.shape[1]+1,dtype=np.int64)[None,:]
        fixed=((i*i*(2*j+1)+91*i*j+13*j*j+47*i)%1009)//4
        fixed[:,0]+=19*y
        x=fixed.astype(np.float64)
        print(k,'integer control, train mask',digest(fixed.astype('<i4')),
              digest(mask(clone(raw).fit(x,y),x).astype('u1')))


def replay(work):
    a,b=[read(work/c,'T') for c in 'AB']
    f,g=[train(work/c) for c in 'AB']
    cols=FEATURES['S']
    # Post-plan drill-down for pinned scikit-learn 1.8.0 on Linux.
    def bins(model,table):
        return model._bin_mapper.transform(table[:,cols])
    for key in ('S','X'):
        x,y=a[:,FEATURES[key]],b[:,FEATURES[key]]
        left=f[key][0]._bin_mapper.transform(x)
        right=g[key][0]._bin_mapper.transform(y)
        print(key,'different bin assignments',int((left!=right).sum()))
        if key=='S':
            assert np.array_equal(np.argwhere(left!=right),[[4577,0],[26718,0]])
    panels=np.concatenate([read(work/'A',t) for t in 'NV'])
    base=decisions(f,panels)
    alt=decisions(g,panels)
    for i,neighbor in [(4576,4577),(26719,26718)]:
        assert a[i,3]==a[neighbor,3]==b[neighbor,3] and b[i,3]<a[i,3]
        print('row',i,'column 3, change',float(b[i,3]-a[i,3]),'neighbor',neighbor)
        for t,models in [(a,f),(b,g)]:
            # Independently assign bins using the split thresholds.
            m=models['S'][0]
            cut=m._bin_mapper.bin_thresholds_[0]
            assert np.array_equal(np.searchsorted(cut,t[:,3],side='left'),bins(m,t)[:,0])
    for source,dest,direction in [(a,b,'A to B'),(b,a,'B to A')]:
        for ids in ([4576],[26719],[4576,26719]):
            changed=source.copy()
            changed[ids,3]=dest[ids,3]
            assert np.count_nonzero(changed!=source)==len(ids)
            z=clone(f['S'][0]).fit(changed[:,cols],np.arange(len(a))%2)
            result=mask(z,panels[:,cols])
            union=result | base[1]
            print(direction,ids,'S and union flips vs AA',int((result!=base[0]).sum()),
                  int((union!=base[2]).sum()))
            expected=alt if ((26719 in ids)==(direction=='A to B')) else base
            assert np.array_equal(result,expected[0]) and np.array_equal(union,expected[2])
    for key in ('S','X'):
        for scale in (16,1):
            print(key,'scale',scale,'training code differences',
                  np.count_nonzero(np.rint(a[:,FEATURES[key]]*scale)!=np.rint(b[:,FEATURES[key]]*scale)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--cross',action='store_true')
    args=p.parse_args()
    if args.cross:
        replay(args.work)
    else:
        probe(args.work)
