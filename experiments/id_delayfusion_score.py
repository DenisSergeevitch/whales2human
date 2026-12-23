"""Fit recalibrations and compare identical review budgets."""
from pathlib import Path
import sys
import numpy as np


def score(x,ok,y,masked,names,split,local,extra=None,receiver=False):
    day = np.array([s.split('.')[1][:8] for s in names])
    original = split == 'transfer'
    print('set rule day method represented outside calls correct outsider_calls masked_calls')
    for sample in ['interior','transfer']:
        use = split == sample
        days = sorted(set(day[use]))
        methods = [('full',[0,1,2]), ('local',[0]), ('shift',[0,1,3]), ('sav',[])]
        if extra is not None:
            methods = [(m+'_'+n,c+list(range(j,j+5)))
                       for m,c in methods[:2]
                       for n,j in [('wave',4),('magnitude',9),('background',14)]]
            if receiver:
                methods = [('error',[0,1,2,4]),('wave',[0,1,2,5,6,7]),
                           ('both',[0,1,2,4,5,6,7]),('control',[0,1,2,4,8,9,10])]
            if x.shape[-1] == 4:
                x = np.concatenate([x,extra],axis=2)
        for method,columns in methods:
            prob = np.zeros_like(local)
            fixed = np.zeros(len(y),bool)
            for d in (days if sample == 'transfer' else [None]):
                train = original & (day != d) if d else original
                test = use & (day == d) if d else use
                p = model.fit(x[:,:,columns],ok,y,train) if columns else local
                prob[test] = p[test]
                cutoff = np.quantile(p[train&~masked].max(1),.70)
                fixed[test] = p[test].max(1) >= cutoff
            conf = prob.max(1)
            pred = prob.argmax(1)
            quota = np.zeros(len(y),bool)
            for f in sorted(set(names[use])):
                idx = np.flatnonzero(use&(names==f)&~masked)
                n = len(idx)*3//10
                if n:
                    keep = idx[np.argsort(-conf[idx],kind='stable')[:n]]
                    quota[keep] = True
                    quota[use&(names==f)&masked&(conf>=conf[keep].min())] = True
            for rule,issued in [('quota',quota),('fixed',fixed)]:
                for d in ['all'] + days + ['-'+k for k in days]:
                    sel = use.copy()
                    if d.startswith('-'):
                        sel &= day != d[1:]
                    elif d != 'all':
                        sel &= day == d
                    real = sel & ~masked
                    c = real & issued
                    print(sample,rule,d,method,(real&(y>=0)).sum(),(real&(y<0)).sum(),
                          c.sum(),(c&(pred==y)).sum(),(c&(y<0)).sum(),(sel&masked&issued).sum())


if __name__ == '__main__':
    sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
    import id_longgap as model
    with np.load(sys.argv[2]) as data:
        score(**data)
