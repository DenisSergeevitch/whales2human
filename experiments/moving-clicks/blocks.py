"""Check reliability positions and calibration choices without the test block."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit
import inputs
from repair import ANGLE, BITS, band, budgets, direct, path_options
from score import EPS, cuts, describe, status, threshold
import numpy as np


def omitted_slots(full,skip,truth,limit):
    choices = [set(),set()]
    for slot in range(6):
        outcomes = np.ones((2,2))
        for s,t in product(BITS,repeat=2):
            masks = []
            for side in BITS:
                label = side,s^side,t^side
                phase = slot//2
                if label[phase] == slot%2:
                    masks.append(skip[label][phase])
                else:
                    masks.append(full[label])
            outcomes[s] = np.minimum(outcomes[s],np.maximum(*masks))
        for i,z in enumerate(outcomes):
            assert status(z,limit) is not None
            if status(z,limit):
                choices[i^truth].add(slot)
    listed,exchanged = choices
    return len(listed),len(exchanged),len(listed & exchanged)


def decision(x,k):
    table,limits = x
    q, = limits
    lower,upper = (k*Q(v) for v in q)
    choice = []
    for a,b in table[1]:
        choice.append(True if Q(b)+Q(EPS)<lower else False if Q(a)>upper+Q(EPS) else None)
    return describe(choice,0)


def optimize(train,test,target):
    # All endpoints and all constant pieces, including those of the test
    # comparisons. Only training counts enter the optimization.
    possible = train+test+([target] if target is not None else [])
    limits = {Q(0)}
    for table,(q,) in possible:
        for a,b in table[1]:
            limits.add((Q(b)+Q(EPS))/Q(q[0]))
            limits.add((Q(a)-Q(EPS))/Q(q[1]))
    for item in possible:
        for side,loose in product(BITS,repeat=2):
            limits.update(band(item,1,side,loose))
    limits = sorted(t for t in limits if t >= 0)
    grid = limits+[(a+b)/2 for a,b in zip(limits,limits[1:])]+[limits[-1]+1]
    good = [band(x,1,0,False) for x in train]
    risky = [band(x,1,1,True) for x in train]
    scores = []
    for k in grid:
        if not any(a<k<b for a,b in risky):
            scores.append((sum(a<k<b for a,b in good),k))
    best = max(c for c,k in scores)
    selection = [k for c,k in scores if c == best]
    held = []
    pivot = set()
    for k in selection:
        assert not any(direct(x,1,1,True,k) for x in train)
        assert sum(decision(x,k)=='listed' for x in train) == best
        if target is not None:
            pivot.add(decision(target,k))
        if test:
            counts = Counter(decision(x,k) for x in test)
            held.append((counts['listed'],counts['exchanged']))
    interval = [(min(counts),max(counts)) for counts in zip(*held)]
    return interval,tuple(sorted(pivot))


def main():
    references,controls,actual,pivotal = inputs.prepare(inputs.arguments())
    calibration = [(r.group,fit.fit(cuts(r),ANGLE)) for r in references]
    groups = sorted({g for g,v in calibration})
    pseudo = []
    for a,b in controls:
        full,skip = path_options(np.stack((cuts(a),cuts(b)),axis=1))
        pseudo.append((a.group,budgets(full,skip)))
    opening, = [x for x in actual if x.lines == pivotal]
    full,skip = path_options(cuts(opening))
    costs = budgets(full,skip)[:,[opening.truth,1-opening.truth]]
    block = opening.group
    sizes = [omitted_slots(full,skip,opening.truth,threshold(block,other,calibration))
             for other in [None]+[g for g in groups if g != block]]
    print('admissible omission counts, listed exchanged shared',sizes[0],
          'calibration deletions',sorted(Counter(sizes[1:]).items()))

    def fold(held,omitted=None):
        banned = {held,omitted}
        source = [(g,t) for g,t in calibration if g not in banned]
        test_limit = threshold(held,None,source)
        if test_limit is None:
            return None
        train = []
        test = []
        for g,table in pseudo:
            if g == held:
                test.append((table,[test_limit]))
            elif g not in banned:
                q = threshold(g,None,source)
                if q is None:
                    return None
                train.append((table,[q]))
        pivot = (costs,[test_limit]) if held == block else None
        return optimize(train,test,pivot)

    scores = [fold(g) for g in groups]
    print('available folds',sum(s is not None for s in scores))
    if None not in scores:
        totals = np.sum([s[0] for s in scores],axis=0)
        print('held-out correct range',*totals[0],'wrong range',*totals[1])
        print('pivot across maximizing scales',scores[groups.index(block)][1])
    dropped = [fold(block,g) for g in groups if g != block]
    print('pivot with additional deletion',sorted(Counter(
        s[1] if s is not None else ('no training',) for s in dropped).items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
