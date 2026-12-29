"""What is lost by fitting an average covariance?

Usage: python -I pooling.py RETAGGED PAIRS
"""
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import compare
import confirm
import repeat


def mean(values, weights):
    return sum(z*n for z,n in zip(values,weights))/sum(weights)


def endpoints(cov):
    low, high = compare.limits(cov)
    return max(low), min(high)


def pack(triples):
    return [{(0,0):u,(1,1):v,(0,1):-r} for u,v,r in triples]


def intervals(covs, weights):
    active = [s for s,n in zip(covs,weights) if n]
    ok = all(a<=b for a,b in map(endpoints,active))
    bounds = [mean(values,weights) for values in zip(*map(endpoints,covs))]
    reduced = endpoints(compare.average(covs,weights))
    if ok:
        assert reduced[0] <= bounds[0] <= bounds[1] <= reduced[1]
    return ok, bounds, reduced


def crosscheck(selections):
    # Rebuild means and all deletion cases from pair differences.
    for key,rows in zip(('primary','intersection','screened'),selections):
        moments = [repeat.pair_cov(t) for t in rows]
        print('selection',key)
        for group,weights in compare.GROUPS.items():
            ok, bounds, reduced = intervals(pack([m[0] for m in moments]), weights)
            print(group,'all dates fit',ok,'separate then pooled',
                  compare.show(bounds+list(reduced)))
        if key == 'primary':
            removed(moments)


def removed(moments):
    lower, upper, valid = [], [], []
    for variants in moments:
        a,b = list(zip(*map(endpoints, pack(variants))))
        feasible = [u<=v for u,v in zip(a,b)]
        lower.append([max(0,u) for u,fit in zip(a,feasible) if fit])
        upper.append([v for v,fit in zip(b,feasible) if fit])
        valid.append(sum(feasible)==len(feasible))
        print('local deletions',len(variants),'compatible',sum(feasible))
    for group,weights in compare.GROUPS.items():
        low = mean([min(values) for values in lower],weights)
        high = mean([max(values) for values in upper],weights)
        ok = all(fit for fit,w in zip(valid,weights) if w)
        print(group, 'all dates always fit',ok,'compatible min and max',
              compare.show([low,high]))
    # Independent exhaustive enumeration with the integer ray inequalities.
    factor = lcm(*(x.denominator for variants in moments for row in variants for x in row))
    grid = []
    for variants in moments:
        rows = []
        for u,w,r in variants:
            a = max(0,10*r-3*u-3*w)*factor
            b = min(4*r,6*u-2*r,6*w-2*r)*factor
            assert int(a)==a and int(b)==b
            rows.append((int(a),int(b)))
        grid.append(rows)
    for name,weights in compare.GROUPS.items():
        total, possible, smallest, largest = 0,0,None,None
        for cases in product(*(v if n else [(0,0)] for v,n in zip(grid,weights))):
            total += 1
            if any(a>b for a,b in cases):
                continue
            possible += 1
            l = sum(a*n for (a,b),n in zip(cases,weights))
            h = sum(b*n for (a,b),n in zip(cases,weights))
            smallest = min(smallest,l) if smallest is not None else l
            largest = max(largest,h) if largest is not None else h
        assert Q(smallest,36*factor*sum(weights)) == mean([min(z) for z in lower],weights)
        assert Q(largest,36*factor*sum(weights)) == mean([max(z) for z in upper],weights)
        print(name,'jointly compatible / total',possible,total)


def caps(tables):
    source = Path(__file__).with_name('certify.txt').read_text(encoding='utf-8-sig')
    for key,rows in zip(('primary','intersection'),tables):
        covs = repeat.panel(rows)
        limits = {}
        for raw in source.splitlines():
            p = raw.split(',')
            if p[0] == key:
                idx = int(p[1])-1
                confirm.validate(covs[idx],list(map(int,p[2:])))
                limits[idx] = tuple(Q(int(v),10**8) for v in p[2:4])
        for group,weights in compare.GROUPS.items():
            bounds = [max(col) for col in zip(*(limits[i] for i,w in enumerate(weights) if w))]
            print(key,group,'same cap for every date',compare.show(bounds))


if __name__ == '__main__':
    samples = repeat.arrays(*map(Path,sys.argv[1:]))
    crosscheck(samples)
    caps(samples)
