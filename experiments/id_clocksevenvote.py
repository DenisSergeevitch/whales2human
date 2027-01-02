"""Synthetic vote differential test. The oracle enumerates minute subsets."""
from collections import Counter
from itertools import combinations
from math import floor, nextafter, inf
from pathlib import Path
from random import Random
import runpy
import sys
import numpy as np


def oracle(pairs):
    hits = {(float(x-y), floor(x/60)) for x,y in pairs}
    if not hits:
        return 0,None,False
    scores = {}
    for d,_ in hits:
        minutes = {m for lag,m in hits if 0 <= lag-d <= 2}
        scores[d] = max(k for k in range(len(minutes)+1)
                        if any(all(abs(a-b)>=2 for a,b in combinations(group,2))
                               for group in combinations(minutes,k)))
    best = max(scores.values())
    edge = min(d for d,n in scores.items() if n==best)
    good = [d for d,n in scores.items() if n>=3]
    veto = any(abs(a-b)>2 for a,b in combinations(good,2))
    return best,edge,veto


def examples():
    yield []
    yield [(0.,1.)]
    yield [(60.*m,60.*m) for m in range(7)]
    yield [(x,x) for x in (0.,nextafter(60.,0.),60.,120.,nextafter(180.,inf),240.)]
    yield [(0.,1.),(0.,2.),(0.,1.),(120.,1.),(240.,1.)]
    for n in (2,3,4):
        yield [(120.*m,120.*m-d) for d,k in [(-8.,4), (7.,n)] for m in range(1,k+1)]
    for delta in (-2**-38,0.,2**-38):
        # Distinguish the interval inclusion boundary from the veto boundary.
        gap = 2+delta
        yield [(0.,0.), (120.,120.), (240.,240.-gap)]
        yield [(t,t-d) for d in (0.,gap) for t in (10.,130.,250.)]
    yield [(t,t-d) for d in (-4.,-2.,0.) for t in (10.,130.,250.)]


def generated():
    rng = Random(3641)
    for _ in range(2048):
        pairs = []
        for _ in range(rng.randrange(13)):
            t = rng.randrange(13)*60 + rng.choice((10.,10.,15.,59.75))
            d = rng.choice((-8.,-2.,0.,0.,2.,4.,8.,rng.uniform(-9.,9.)))
            pairs.append((t,t-d))
        yield pairs


def check(vote, cases):
    counts = Counter()
    for i,pairs in enumerate(cases):
        expected = oracle(pairs)
        x,y = [np.array(sorted({p[k] for p in pairs}),float) for k in (0,1)]
        ids = [(x.searchsorted(a),y.searchsorted(b)) for a,b in pairs]
        for hits in (set(ids),ids,list(reversed(ids))+ids):
            actual = vote(hits,x,y)
            if actual != expected:
                raise AssertionError((i,pairs,expected,actual))
        counts['cases'] += 1
        counts['qualifying'] += int(expected[0]>=3)
        counts['vetoed'] += int(expected[2])
    return dict(counts)


if __name__ == '__main__':
    driver = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('id_clockseven.py')
    vote = runpy.run_path(str(driver))['vote']
    print('fixed',check(vote,examples()))
    print('generated',check(vote,generated()))
