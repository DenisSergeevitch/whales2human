"""Soft pulse penalty with training-date scales and deletion cutoffs."""
from fractions import Fraction
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import prefix
import trace


def process(data):
    for group in sorted({a[:-1] for a,*_ in data}):
        training = [(j,p) for a,b,i,j,p in data if a[:-1]!=group]
        held = [(j,p) for a,b,i,j,p in data if a[:-1]==group]
        t,u = [median(Fraction(pool[j][c]) for j,pool in training) for c in (0,1)]
        time_cut = prefix.thresholds(data,group)[0]

        def fused(pool):
            if t and u:
                return sorted((Fraction(x)/t+Fraction(y)/u,k) for k,(x,y) in pool.items())
            return []

        minima = sorted(fused(prefix.without(p,j))[0][0] for j,p in training) if t and u else []
        cut = minima[(len(minima)-1)//20] if minima else 0

        def choices(pool):
            timing,_,agree = prefix.decide(pool,(time_cut,None))
            ranked = fused(pool)
            chosen = None
            if ranked and (len(ranked)==1 or ranked[0][0]<ranked[1][0]):
                chosen = ranked[0][1]
            return dict(timing=timing,agree=agree,soft=chosen,
                        guarded=chosen if chosen is not None and ranked[0][0]<cut else None)

        records = [(j,choices(p),choices(prefix.without(p,j))) for j,p in held]
        for rule in records[0][1]:
            right = sum(v[rule]==j for j,v,_ in records)
            hold = sum(v[rule] is None for j,v,_ in records)
            yield dict(group=group,rule=rule,n=len(held),right=right,
                       wrong=len(held)-right-hold,hold=hold,
                       substitutes=sum(w[rule] is not None for j,_,w in records),
                       time_scale=t,pulse_scale=u,soft_cut=cut)


if __name__ == '__main__':
    data = [r for r in prefix.rosters(Path(sys.argv[1])) if len(r[-1])>=2]
    rows = list(process(data))
    trace.write('fusion.csv',rows)
    for skip in ['none']+sorted({r['group'] for r in rows}):
        for method in ['timing','guarded']:
            sample = [r for r in rows if r['rule']==method and r['group']!=skip]
            print(skip,method,*[sum(r[k] for r in sample) for k in ('right','wrong','substitutes')])
