"""Audit printed reference mark keys, retaining no row identifiers."""
from collections import Counter, defaultdict
from decimal import Decimal
from runpy import run_path
import numpy as np

P = run_path('experiments/bearing-neighbors/check.py')


def segment(r):
    return tuple(r[k] for k in ('wave','date','file','seg_start','ref'))


def selected():
    candidates = defaultdict(list)
    for r in P['table']('s09-3of4-pace-clicks.tsv'):
        if r['is_3of4']=='0' and all(r['tau_'+k+'_ms'] for k in 'ABCD'):
            candidates[segment(r)].append(r)
    for s in P['table']('s09-3of4-pace-buoys.tsv'):
        order,b,ms = P['geometry'](s)
        marks = {}
        for r in candidates[segment(s)]:
            x = float(r['t_abs_s'])
            rank = abs(x-float(s['t0_abs'])),x
            d = np.array([float(r['tau_'+k+'_ms']) for k in order])
            if rank[0]<=1 and np.isfinite(d).all():
                idx = r['tid']
                key = r['file'],r['ref'],Decimal(r['t_abs_s'])
                if idx not in marks or rank<marks[idx][0]:
                    marks[idx] = rank,key,d-d[0]
        yield s['date'],b,ms,[(key,d) for _,key,d in marks.values()]


def inspect(panel):
    counts = Counter(k for _,_,_,rows in panel for k,d in rows)
    snapshots = Counter(k for _,_,_,rows in panel for k in {key for key,d in rows})
    loose = {(file,t) for file,ref,t in counts}
    print('snapshots marks unique cross_snapshot_keys within_snapshot_excess unique_without_ref')
    print(len(panel),counts.total(),len(counts),sum(v>1 for v in snapshots.values()),
          counts.total()-snapshots.total(),len(loose))
    return counts


def replay(panel):
    results = defaultdict(list)
    for day,b,ms,rows in panel:
        for i,(_,query) in enumerate(rows):
            for h in range(1,4):
                _,pred = P['surface'](b,query,h,ms,True)
                admitted = {j for j,(_,d) in enumerate(rows) if np.any(abs(pred-d[h])<=2.5)}
                results[day].append((len(admitted)==1,admitted=={i},len(admitted-{i})==1))
    print('date queries issued correct absent_unique')
    for day,rows in sorted(results.items()):
        print(day,len(rows),*map(sum,zip(*rows)))
    all_rows = [v for group in results.values() for v in group]
    print('pool',len(all_rows),*map(sum,zip(*all_rows)))
    print('equal date rates',np.mean([np.mean(group,axis=0) for group in results.values()],axis=0))


if __name__ == '__main__':
    data = list(selected())
    counts = inspect(data)
    contest = [r for r in data if len(r[-1])>=2]
    assert counts.total()==308 and inspect(contest).total()==275
    retained = []
    for day,b,ms,rows in contest:
        clean = [(key,d) for key,d in rows if counts[key]==1]
        if len(clean)>=2:
            retained.append((day,b,ms,clean))
    remaining = inspect(retained)
    print('retained queries',3*remaining.total())
    if remaining.total()<275:
        replay(retained)
