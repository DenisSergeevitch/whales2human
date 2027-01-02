"""Remote list availability outside the central flank span."""
from fractions import Fraction
from pathlib import Path
import csv
import runpy

HERE = Path(__file__).resolve().parent
main = runpy.run_path(str(HERE/'main.py'))
p = main['p']


def visibility(row,line,ordinal,sign):
    _,loc,channels,delay = next(t for t in row['trains'] if t[0]==line)
    anchor = loc[0]
    r = row['receiver']
    remote, = channels[r]
    tau = p['parse'](delay[r])
    total = hit = 0
    for v in anchor:
        if not 500000<=sign*(v-anchor[ordinal-1])<=1500000:
            continue
        x = v+tau
        if not 15000<=x<=5985000:
            continue
        assert all(abs(q.time-x)>=65000 for q in row['projections'])
        total += 1
        found = [z for z in remote if abs(z-x)<=15000]
        if len(found)==1 and sum(abs(u+tau-found[0])<=15000 for u in anchor)==1:
            hit += 1
    return Fraction(hit,total) if total>=3 else None


def choose(row,sign):
    a,b,i,j = row['event']
    x,y = visibility(row,a,i,sign),visibility(row,b,j,sign)
    return None if x is None or y is None or x==y else x>y


def report(rows):
    for arm in 'CW':
        pool = [r for r in rows if r['arm']==arm]
        nights = sorted({r['night'] for r in pool})
        for method in ('past','future'):
            subsets = [('all',pool)]
            for d in nights:
                subsets.extend([(d,[r for r in pool if r['night']==d]),
                                ('omit_'+d,[r for r in pool if r['night']!=d])])
            for name,subset in subsets:
                taken = [r for r in subset if r[method] is not None]
                for pred in (method,'remote','level'):
                    yield [arm,method,name,pred,len(subset),*main['scores'](taken,pred)[1:]]


if __name__ == '__main__':
    rows = [r for r in main['records'](True) if r['n']==1]
    for row in rows:
        row.update(past=choose(row,-1),future=choose(row,1))
    with (HERE/'history.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('arm selection scope method eligible decided correct events nights equal_night_accuracy'.split())
        out.writerows(report(rows))
