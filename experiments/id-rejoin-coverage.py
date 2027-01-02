"""Equal coverage on the original intact 1 ms queries only."""
import csv
from pathlib import Path
import runpy
import numpy as np

here = Path(__file__)
api = runpy.run_path(str(here.with_name('id-centre-rejoin.py')))


def trials():
    for run, _, arrivals in api['scenes']():
        pre, post = api['fragments'](arrivals)
        keys = sorted(pre, key=lambda k: tuple(pre[k].flat))
        ticks = [np.rint(pre[k]*1000).astype(np.int64) for k in keys]
        for target, fragment in post.items():
            y = np.rint(fragment*1000).astype(np.int64)
            last, linear = np.array([api['costs'](x/1000, y/1000) for x in ticks]).T
            delta = np.array([x[-1] for x in ticks])-y[0]
            integer = ((delta[:, 1:]-delta[:, :1])**2).sum(axis=1)
            decisions = {}
            for name, cost in [('float',last),('integer',integer),('linear',linear)]:
                i,j = np.argsort(cost)[:2]
                if cost[i] != cost[j]:
                    decisions[name] = (cost[j]**2-cost[i]**2 if name!='integer'
                                       else cost[j]-cost[i],keys[i]!=target)
            yield run, tuple(fragment.flat), decisions


def select(rows, name, quota):
    ranked = sorted((-d[name][0],x,int(d[name][1])) for x,d in rows.items() if name in d)
    k = len(ranked) if quota is None else quota
    assert 0 < k <= len(ranked)
    edge = ranked[k-1][0]
    fixed = [w for v,_,w in ranked if v < edge]
    tied = sorted(w for v,_,w in ranked if v == edge)
    slots = k-len(fixed)
    chosen = dict((x,w) for _,x,w in ranked[:k])
    low = sum(fixed)+sum(tied[:slots])
    high = sum(fixed)+sum(tied[-slots:])
    assert low <= sum(chosen.values()) <= high
    return chosen, low, high


def report():
    data = list(trials())
    for panel in ['all',0,1,2,3]:
        rows = {x:d for r,x,d in data if panel in ('all',r)}
        assert len(rows)==(620 if panel=='all' else 155)
        for endpoint in ['float','integer']:
            common = {x:d for x,d in rows.items() if endpoint in d and 'linear' in d}
            assert all('linear' in d for d in rows.values())
            for mode,k in [('raw',None),('80pct',4*len(rows)//5),('max',len(common)),('same',None)]:
                frame = common if mode=='same' else rows
                a,lo,hi = select(frame,endpoint,k)
                b,ll,hh = select(frame,'linear',k)
                both = a.keys() & b.keys()
                yield dict(panel=panel,endpoint=endpoint,mode=mode,n=len(rows),
                           last_calls=len(a),last_wrong=sum(a.values()),last_low=lo,last_high=hi,
                           linear_calls=len(b),linear_wrong=sum(b.values()),linear_low=ll,linear_high=hh,
                           shared=len(both),both_wrong=sum(a[x]*b[x] for x in both),
                           last_only_wrong=sum(a[x]*(1-b[x]) for x in both),
                           linear_only_wrong=sum(b[x]*(1-a[x]) for x in both),
                           neither_correct=sum(a.get(x,1)*b.get(x,1) for x in rows))


if __name__=='__main__':
    out = list(report())
    with here.with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
