"""Close-delay stratum with full-snapshot reciprocal degrees."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from runpy import run_path
from statistics import mean
import numpy as np

close = run_path(str(Path(__file__).with_name('close.py')))
parent = close['P']


def outcome(matrix,i,dual):
    def choose(cols):
        if len(cols)==1 and (not dual or matrix[:,cols[0]].sum()==1):
            return cols[0]
    full = choose(np.flatnonzero(matrix[i]))
    other = np.flatnonzero(matrix[i])
    rivals = other[other!=i]
    hidden = choose(rivals) is not None
    # Only one additional accepting row can be cleared by a single deletion.
    blockers = int(matrix[:,rivals[0]].sum())-1 if len(rivals)==1 else None
    uniform = Fraction(int(hidden))
    if dual and blockers==1:
        uniform = Fraction(1,len(matrix)-1)
    return int(full==i),int(full is not None and full!=i),int(full is None),int(hidden),uniform,int(uniform>0)


def panels():
    records = defaultdict(list)
    for r in parent['table']('s09-3of4-pace-clicks.tsv'):
        if r['is_3of4']=='0' and all(r['tau_'+k+'_ms'] for k in 'ABCD'):
            records[close['key'](r)].append(r)
    results = defaultdict(list)
    for snap in parent['table']('s09-3of4-pace-buoys.tsv'):
        day = results[snap['date']]
        order,b,ms = parent['geometry'](snap)
        pool = close['select'](records[close['key'](snap)],snap,order)
        if len(pool)<2:
            continue
        for h in range(1,4):
            keep = [i for i,(_,_,x) in enumerate(pool)
                    if any(i!=j and abs(x[h]-y[h])<=30 for j,(_,_,y) in enumerate(pool))]
            if not keep:
                continue
            offers = np.array([d[h] for _,d,_ in pool])
            matrix = []
            for _,d,_ in pool:
                _,pred = parent['surface'](b,d,h,ms,True)
                matrix.append((abs(pred-offers[:,None])<=2.5).any(axis=1))
            matrix = np.stack(matrix)
            for i in keep:
                day.append([outcome(matrix,i,dual) for dual in (False,True)])
    return results


if __name__ == '__main__':
    data = panels()
    print('date rule queries correct wrong withheld hidden uniform_hidden worst_hidden')
    for rule in (0,1):
        rates = []
        for date,rows in [*sorted(data.items()),('pool',sum(data.values(),[]))]:
            counts = [sum(col) for col in zip(*(row[rule] for row in rows))]
            print(date,('row','dual')[rule],len(rows),*counts)
            if rows and date!='pool':
                rates.append([Fraction(c,len(rows)) for c in counts])
        print('equal-date rates',*(f'{float(mean(v)):.9f}' for v in zip(*rates)))
