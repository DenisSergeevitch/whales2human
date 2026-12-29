"""Reweight frozen scene curves after omitting a scored date."""
from collections import Counter
import csv
from math import inf
from pathlib import Path
import runpy
import sys


def curves(raw):
    values = list(map(float, raw))
    n = len(values).bit_length()-1
    assert len(values)==1<<n
    swaps, locks = [-inf]*(n+1), [inf]*(n+1)
    for free, v in enumerate(values):
        k = free.bit_count()
        swaps[k] = max(swaps[k],v)
        worst = values[0]
        subset = free
        while subset:
            worst = max(worst,values[subset])
            subset = (subset-1)&free
        locks[n-k] = min(locks[n-k],worst)
    assert swaps[0]==locks[-1] and max(swaps)==locks[0]
    return swaps,locks


def combine(total, curve, weight, choose):
    return [choose(total[k-j]+weight*curve[j]
                   for j in range(max(0,k+1-len(total)), min(k+1,len(curve))))
            for k in range(len(total)+len(curve)-1)]


def boundary(curve, sign):
    for k,v in enumerate(curve):
        if sign*v>1e-10:
            return [k, f'{curve[k-1]:.10f}' if k else '', f'{v:.10f}']
    return ['none','','']


def main(path, helper):
    by_day = Counter()
    scenes = []
    for day,n,raw in runpy.run_path(str(helper))['load'](path):
        by_day[day] += n
        scenes.append((day,*curves(raw)))
    assert sum(by_day.values())==1209 and sum(len(s)-1 for _,s,l in scenes)==65
    dates = sorted(d for d in by_day if by_day[d])
    assert len(dates)==8
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('omitted targets pairs unchanged positive maximum swaps before_swap at_swap '
                      'locks before_lock at_lock').split())
        for omit in [None]+dates:
            retained = [d for d in dates if d!=omit]
            swaps, locks = [0.], [0.]
            for day,s,l in scenes:
                if day in retained:
                    w = 1/(len(retained)*by_day[day])
                    swaps = combine(swaps,s,w,max)
                    locks = combine(locks,l,w,min)
            assert abs(max(swaps)-locks[0])<1e-12 and abs(swaps[0]-locks[-1])<1e-12
            assert all(x>=y-1e-12 for x,y in zip(locks,locks[1:]))
            out.writerow([omit or 'none',sum(by_day[d] for d in retained),len(swaps)-1,
                          f'{swaps[0]:.10f}',int(swaps[0]>1e-10),f'{max(swaps):.10f}',
                          *boundary(swaps,1),*boundary(locks,-1)])


if __name__ == '__main__':
    source = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('maps.py')
    main(Path(sys.argv[1]),source)
