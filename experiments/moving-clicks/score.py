"""Evaluate the planned triple test, with controls preceding disputed openings."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit
import inputs
import numpy as np


EPS = 1e-6
STATES = ('listed','exchanged','both','neither','unresolved')


def cuts(x):
    return np.array([fit.spectrum(c) for c in x.cuts])


def threshold(block, omitted, calibration):
    candidates = [(g,value) for g,value in calibration if g != block and g != omitted]
    if len(candidates)<12 or len({g for g,v in candidates})<2:
        return None
    rank = (9*len(candidates)+9)//10
    return np.sort([v for g,v in candidates],axis=0)[rank-1]


def path_costs(spectra,angle,compare):
    data = spectra.reshape(3,2,len(angle),2)
    costs = np.zeros((2,2,2,2))
    weaker = np.zeros_like(costs)
    if compare:
        pairs = {}
        for i,j in ((0,1),(0,2),(1,2)):
            for a,b in product(range(2),repeat=2):
                allowance = np.minimum((j-i)*angle,np.pi/2)
                pairs[i,j,a,b] = fit.edge(data[i,a],data[j,b],allowance)
    for i,j,k in product(range(2),repeat=3):
        costs[i,j,k] = fit.fit([data[0,i],data[1,j],data[2,k]],angle)
        if compare:
            weaker[i,j,k] = np.maximum.reduce(
                [pairs[0,1,i,j],pairs[0,2,i,k],pairs[1,2,j,k]])
            assert weaker[i,j,k,0] <= costs[i,j,k,1]
    return costs,weaker


def status(values,limit):
    if limit is None:
        return None
    if values[1] + EPS < limit[0]:
        return True
    if values[0] > limit[1] + EPS:
        return False
    return None


def verdict(table,limit):
    # The first start takes second j and third k, the other takes the complements.
    assigned = np.maximum(table[0],table[1,::-1,::-1])
    second = np.min(assigned,axis=1)
    return tuple(status(value,limit) for value in second)


def separate(table,limit):
    # Feasible assignments and those still possible under numerical uncertainty.
    if limit is None:
        return None,None
    possible, certain = set(),set()
    for seconds in ((0,1),(1,0)):
        for thirds in ((0,1),(1,0)):
            paths = [table[i,s,t] for i,(s,t) in enumerate(zip(seconds,thirds))]
            if all(p[0] <= limit[1]+EPS for p in paths):
                possible.add(seconds[0])
            if all(p[1]+EPS < limit[0] for p in paths):
                certain.add(seconds[0])
    return tuple(True if j in certain else None if j in possible else False for j in (0,1))


def checked(table,limit):
    choice = verdict(table,limit)
    assert choice == separate(table,limit)
    for a,b,c in product(range(2),repeat=3):
        transformed = table[::1-2*a,::1-2*b,::1-2*c]
        assert verdict(transformed,limit) == (choice[::-1] if a != b else choice)
    for j in range(2):
        same = verdict(table[:,[j,j]],limit)
        assert same[0] == same[1]
    return choice


def describe(decision,truth):
    if None in decision:
        return 'unresolved'
    if all(decision):
        return 'both'
    if not any(decision):
        return 'neither'
    return 'listed' if decision[truth] else 'exchanged'


def evaluate(cases,references,angle,compare):
    calibration = [(r.group,fit.fit(cuts(r),angle)) for r in references]
    groups = sorted({g for g,t in calibration})
    results,ablated = Counter(),Counter()
    changes = Counter()
    stable = Counter()
    extra_paths = extra_choices = 0
    limits = []
    sizes = [v[1]-v[0] for g,v in calibration]
    pivot = None
    omissions = []
    for group,spectra,truth,special in cases:
        full,edges = path_costs(spectra,angle,compare)
        sizes.extend((full[...,1]-full[...,0]).ravel())
        limit = threshold(group,None,calibration)
        if limit is not None:
            limits.append(limit)
        decisions = checked(full,limit)
        state = describe(decisions,truth)
        results[state] += 1
        if special:
            assert pivot is None
            pivot = state
        dropped = []
        for g in groups:
            if g != group:
                target = threshold(group,g,calibration)
                dropped.append(describe(checked(full,target),truth))
        if special:
            omissions = dropped
        if all(s == state for s in dropped):
            stable[state] += 1
        if compare:
            simple = checked(edges,limit)
            alt = describe(simple,truth)
            ablated[alt] += 1
            if state != alt:
                changes[alt,state] += 1
            extra_paths += sum(status(e,limit) is True and status(f,limit) is False
                               for f,e in zip(full.reshape(-1,2),edges.reshape(-1,2)))
            extra_choices += sum(e is True and f is False for e,f in zip(simple,decisions))
    print('training tolerance endpoints, rounded',f'{min(x[0] for x in limits):.5f}',
          f'{max(x[1] for x in limits):.5f}','joint fits',len(sizes),
          'width over 1e-6',sum(d>EPS for d in sizes),'over 1e-5',sum(d>1e-5 for d in sizes))
    print('joint',*(results[k] for k in STATES),'stable',*(stable[k] for k in STATES))
    if pivot is not None:
        print('pivot',pivot,'calibration omissions',sorted(Counter(omissions).items()))
    if compare:
        print('pairs',*(ablated[k] for k in STATES),'to_joint',sorted(changes.items()))
        print('extra path exclusions',extra_paths,'extra second exclusions',extra_choices)
    return results


def main():
    references,controls,actual,pivot = inputs.prepare(inputs.arguments())
    print('order',*STATES)
    for label in ('controls','openings'):
        if label == 'controls':
            cases = [(a.group,np.stack((cuts(a),cuts(b)),axis=1),0,False) for a,b in controls]
        else:
            cases = [(x.group,cuts(x),x.truth,x.lines == pivot) for x in actual]
        for h in (2.5,0,5):
            print(label,'microseconds',h,flush=True)
            angle = np.minimum(np.pi/2,np.pi*fit.FREQUENCY*h*1e-6)
            stats = evaluate(cases,references,angle,h == 2.5)
            if label == 'controls' and h == 2.5:
                gate = (len(cases)>=12 and len({g for g,*_ in cases})>=3 and
                        3*stats['listed'] >= 2*len(cases) and stats['exchanged']<=1)
                print('primary control gate',int(gate),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
