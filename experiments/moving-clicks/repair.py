"""An unreliable pulse and all common recalibrations. Post hoc, see repair-plan.md."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit
import inputs
from score import EPS, STATES, cuts, describe, status, threshold, verdict
import numpy as np


ANGLE = np.pi*fit.FREQUENCY*2.5e-6
BITS = (0,1)


def path_options(spectra):
    data = spectra.reshape(3,2,len(ANGLE),2)
    pairs = {}
    for i,j in ((0,1),(1,2),(0,2)):
        for a,b in product(BITS,repeat=2):
            pairs[i,j,a,b] = fit.edge(data[i,a],data[j,b],(j-i)*ANGLE)
    triples = np.zeros((2,2,2,2))
    skip = np.zeros((2,2,2,3,2))
    for i,j,k in product(BITS,repeat=3):
        triples[i,j,k] = fit.fit([data[0,i],data[1,j],data[2,k]],ANGLE)
        skip[i,j,k] = (pairs[1,2,j,k],pairs[0,2,i,k],pairs[0,1,i,j])
    return triples,skip


def budgets(full,skip):
    # For each path: keep all, ignore one, or keep just one.
    best = np.minimum(full,skip.min(axis=3))
    options = (full,best,np.zeros_like(full))
    cost = np.ones((5,2,2))
    for a,b in product(range(3),repeat=2):
        paths = np.maximum(options[a][0],options[b][1,::-1,::-1]).min(axis=1)
        cost[a+b:] = np.minimum(cost[a+b:],paths)
    return cost


def exhaustive(full,skip):
    # Erase actual slots in every possible mask. Starts, seconds and thirds
    # are in presentation order, no reordering before erasures.
    cost = np.ones((5,2,2))
    for mask in product(BITS,repeat=6):
        count = sum(mask)
        if count>4:
            continue
        for s,t in product(BITS,repeat=2):
            case = []
            for side in BITS:
                label = side,s^side,t^side
                missing = [k for k,z in enumerate(label) if mask[2*k+z]]
                if not missing:
                    case.append(full[label])
                elif len(missing)==1:
                    case.append(skip[label][missing[0]])
                else:
                    case.append(np.zeros(2))
            cost[count,s] = np.minimum(cost[count,s],np.maximum(*case))
    return np.minimum.accumulate(cost,axis=0)


def fits(table,limit):
    return tuple(status(v,limit) for v in table)


def minimal(table,limit):
    return (next(k for k,t in enumerate(table) if any(v is not False for v in fits(t,limit))),
            next(k for k,t in enumerate(table) if any(v is True for v in fits(t,limit))))


def evaluate(cases,training):
    groups = sorted({g for g,v in training})
    examples = []
    observed = [Counter() for _ in range(2)]
    pivotal = None
    least = Counter()
    for block,data,truth,special in cases:
        full,skip = path_options(data)
        cost = budgets(full,skip)
        assert np.array_equal(cost,exhaustive(full,skip))
        q = threshold(block,None,training)
        assert q is not None and q[0] > 0
        assert fits(cost[0],q) == verdict(full,q)
        least[minimal(cost,q)] += 1
        for k in BITS:
            observed[k][describe(fits(cost[k],q),truth)] += 1
        canonical = cost[:,[truth,1-truth]]
        examples.append((canonical,[q]))
        if special:
            limits = [q]+[threshold(block,g,training) for g in groups if g != block]
            assert all(t is not None and t[0]>0 for t in limits)
            pivotal = canonical,limits
    print('minimum wildcards for any fit, lower and upper',sorted(least.items()))
    for k in BITS:
        print('budget',k,*(observed[k][name] for name in STATES))
    return examples,pivotal


def band(case,budget,side,possible):
    """Open interval of scale factors for a possible or guaranteed unique choice."""
    table,quantiles = case
    yes,no = table[budget,side],table[budget,1-side]
    i = int(possible)
    a = max((Q(yes[1-i])+Q(EPS))/Q(q[i]) for q in quantiles)
    b = min((Q(no[i])-Q(EPS))/Q(q[1-i]) for q in quantiles)
    return a,b


def direct(case,budget,side,possible,multiplier):
    table,quantiles = case
    i = int(possible)
    for q in quantiles:
        limit = [Q(t)*multiplier for t in q]
        if Q(table[budget,side,1-i])+Q(EPS) >= limit[i]:
            return False
        if Q(table[budget,1-side,i]) <= limit[1-i]+Q(EPS):
            return False
    return True


def sweep(controls,pivot,budget,optimistic):
    """Best count with <=1 wrong, then also demand a stable pivot decision."""
    good = [band(x,budget,0,optimistic) for x in controls]
    wrong = [band(x,budget,1,not optimistic) for x in controls]
    target = [band(pivot,budget,i,optimistic) for i in BITS]
    events = sorted({v for pair in good+wrong+target for v in pair if v>=0}|{Q(0)})
    tests = events+[sum(p)/2 for p in zip(events,events[1:])]+[events[-1]+1]
    result = [-1]*3
    for scale in tests:
        count = sum(a<scale<b for a,b in good)
        misses = sum(a<scale<b for a,b in wrong)
        available = [True]+[a<scale<b for a,b in target]
        assert count == sum(direct(x,budget,0,optimistic,scale) for x in controls)
        assert misses == sum(direct(x,budget,1,not optimistic,scale) for x in controls)
        assert available[1:] == [direct(pivot,budget,i,optimistic,scale) for i in BITS]
        if misses<=1:
            for j,ok in enumerate(available):
                if ok:
                    result[j] = max(result[j],count)
    return result


def main():
    references,controls,actual,pivot = inputs.prepare(inputs.arguments())
    training = [(r.group,fit.fit(cuts(r),ANGLE)) for r in references]
    print('order',*STATES)
    print('controls')
    pseudo,_ = evaluate([(a.group,np.stack((cuts(a),cuts(b)),axis=1),0,False)
                         for a,b in controls],training)
    print('openings')
    _,special = evaluate([(x.group,cuts(x),x.truth,x.lines == pivot) for x in actual],training)
    table,limits = special
    for side in BITS:
        needed = [next(k for k in range(5) if status(table[k,side],q))
                  for q in limits]
        print('pivot',STATES[side],'wildcards sufficient',needed[0],
              'omissions',sorted(Counter(needed[1:]).items()))
    for k in BITS:
        states = [describe(fits(table[k],q),0) for q in limits]
        print('pivot budget',k,states[0],'omissions',sorted(Counter(states[1:]).items()))
    print('max uniquely correct with <=1 wrong, unrestricted then stable pivot listed, exchanged')
    print('-1 means no eligible scale')
    for budget in BITS:
        low = sweep(pseudo,special,budget,False)
        high = sweep(pseudo,special,budget,True)
        assert all(a<=b for a,b in zip(low,high))
        print('budget',budget,'lower',*low,'upper',*high)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
