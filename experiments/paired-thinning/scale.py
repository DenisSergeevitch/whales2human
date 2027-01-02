"""Transfer of conditional means to other windows of unrelated series."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import screen


def means(code, y, train):
    sizes = np.bincount(code[train], minlength=32)
    totals = np.bincount(code[train], weights=y[train], minlength=32)
    return totals[code]/np.maximum(1,sizes[code]), sizes[code]==0


def compare(h,x,y,split=None):
    ss0 = ss1 = 0.
    n = absent_h = absent_hx = 0
    for arm in ([None] if split is None else [0,1]):
        if arm is None:
            train = test = np.ones(len(h),dtype=bool)
        else:
            train,test = split==1-arm,split==arm
        if not (train.any() and test.any()):
            raise ValueError('Missing split')
        base, unseen_h = means(h,y,train)
        extra, unseen_hx = means(2*h+x,y,train)
        base[unseen_h] = np.mean(y[train])
        extra[unseen_hx] = base[unseen_hx]
        absent_h += (test & unseen_h).sum()
        absent_hx += (test & unseen_hx).sum()
        ss0 += np.sum((base[test]-y[test])**2)
        ss1 += np.sum((extra[test]-y[test])**2)
        n += test.sum()
    return ss0/n,ss1/n,n,absent_h,absent_hx


def main():
    left, right, _ = screen.inputs()
    results = defaultdict(list)
    for i,j in product(range(len(left)),repeat=2):
        if i==j:
            continue
        hh,yy,xx,accepted = screen.design(left[i], right[j])
        assert accepted.shape == (64,64)
        b,a = np.nonzero(accepted)
        x,y = xx[a],yy[b]
        for name,state in [('four bits',hh),('constant',0*hh)]:
            h = state[b]
            exact = compare(h,x,y)
            direct = screen.evaluate(state,yy,xx,accepted)['g']
            assert abs(exact[0]-exact[1]-direct)<1e-12
            results[name+' full'].append(exact)
            for kind,f in [('time',lambda t:t//32),('parity',lambda t:t%2)]:
                parts = f(b)
                for whom in ('B','both'):
                    matched = parts==f(a) if whom=='both' else np.ones(len(parts),dtype=bool)
                    result = compare(h[matched],x[matched],y[matched],parts[matched])
                    results[name+' '+kind+' '+whom].append(result)
    print('H and split | cases absent H absent H,X | base extra gain relative% | min% max% helped')
    for name, rows in results.items():
        base, extra, n, miss, miss2 = np.array(rows).T
        assert np.all(base>0)
        difference = base-extra
        rel = 100*difference/base
        print(name,'|',int(n.sum()),int(miss.sum()),int(miss2.sum()),'|',
              *(format(v,'.10g') for v in (base.mean(),extra.mean(),difference.mean(),
                                          100*difference.mean()/base.mean())),
              '|', format(rel.min(),'.8g'),format(rel.max(),'.8g'),int((difference>0).sum()))


if __name__ == '__main__':
    main()
