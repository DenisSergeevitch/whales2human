"""Search disjoint pairs with a changing delay. Second follow-up, see plan.md."""
from collections import defaultdict
import importlib.util
from itertools import product
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location('timing', Path(__file__).with_name('run.py'))
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)


def fit(times, budget=1, rate=.0125):
    """Pick unmatched indices or pair the first remaining index to a later one.

    Every edge gives an intercept interval at a given slope. Intervals on a
    line intersect iff every pair intersects. Preserve exactly the permitted
    slope range by intersecting incremental pair constraints. Times are us.
    """
    t = tuple(int(x-times[0]) for x in times)
    n = len(t)
    if n < 6:
        return None
    cap = min(budget, n-6)

    def rec(ids, skip, terms, low, high):
        if len(ids) <= skip:
            return (low, high), ()
        i, rest = ids[0], ids[1:]
        x = t[i]
        if skip:
            out = rec(rest, skip-1, terms, low, high)
            if out is not None:
                return out
        for k,j in enumerate(rest):
            lag = t[j]-x
            if lag < 18000-rate*x:
                continue
            if lag > 152000+rate*x:
                break
            lo, hi = low, high
            # At each earlier time u, the fitted lag must be in [a,b].
            for u,a,b in terms:
                if x == u:
                    if lag+2000 < a or lag-2000 > b:
                        lo, hi = 1., -1.
                        break
                else:
                    lo = max(lo,(lag-2000-b)/(x-u))
                    hi = min(hi,(lag+2000-a)/(x-u))
                if lo > hi:
                    break
            if lo <= hi:
                out = rec(rest[:k]+rest[k+1:], skip, terms+((x,lag-2000,lag+2000),), lo, hi)
                if out is not None:
                    return out[0], ((i,j),)+out[1]
        return None

    return rec(tuple(range(n)), cap, ((0,20000,150000),), -rate, rate)


def flags(t):
    fixed = run.union_veto(t)
    affine = fit(t) is not None
    assert fixed == (fit(t, rate=0) is not None)
    assert not fixed or affine
    return fixed, affine, affine or fit(t, budget=2) is not None


def real(pairs, name):
    hits = []
    for a,b,t,h,mark,reason in run.attempts(pairs):
        if reason and reason != 'long':
            print('skip',name,a.line,b.line,reason)
            continue
        f = flags(t)
        hits.append(f)
        if any(f):
            interval, edges = fit(t,1 if f[1] else 2)
            print('compatible',a.tag,a.line,b.line,len(t),*f, run.ave(interval),edges)
    print(name,'pairs, fixed, affine1, affine2',len(hits),*np.sum(hits,axis=0))


def artificial(old):
    anchors = [(d,k,t) for d,t,k,noisy in old if len(t)==5 and not noisy]
    sorted_rows = sorted(anchors)
    n = len(sorted_rows)
    partners = {k: sorted_rows[(i+n//2)%n] for i,(_,k,_) in enumerate(sorted_rows)}
    clashes = [k for d,k,_ in anchors if partners[k][0]==d]
    print('anchors, distinct dates, clashes',n,len(set(r[0] for r in anchors)),clashes)
    rng = np.random.default_rng(2895)
    results = defaultdict(list)

    def trial(arm,dy,key,t,donor,z,scale,ms,lost,jitter):
        a, b = t, [ms*1000 + round(v*scale/10000) for j,v in enumerate(z,1) if j!=lost]
        if jitter:
            a = [int(x+y) for x,y in zip(a,rng.integers(-500,501,5))]
            b = [int(x+y) for x,y in zip(b,rng.integers(-500,501,4))]
        if any(abs(x-y) < 20000 for x in a for y in b):
            return
        q = tuple(sorted((*a,*b)))
        assert len(set(q)) == len(q)
        results[arm,scale].append((dy,key,donor,*flags(q)))

    for i, (dy,key,t) in enumerate(anchors):
        j = (i+1)%n
        while anchors[j][0] == dy:
            j = (j+1)%n
        for arm,(d,k,z) in (('same',anchors[i]),('next',anchors[j]),('balanced',partners[key])):
            if arm != 'same' and d == dy:
                continue
            for scale,ms,lost in product((10000,10100),(37,83,121),(3,5)):
                trial(arm,dy,key,t,k,z,scale,ms,lost,False)
        for scale,ms,lost in product((9935,10037),(37,83,121),(3,5)):
            trial('jitterSelf',dy,key,t,key,t,scale,ms,lost,True)
            d,k,z = partners[key]
            if d != dy:
                trial('jitterCross',dy,key,t,k,z,scale,ms,lost,True)
    print('condition multiplier/10000 anchors donors eligible fixed affine1 affine2 dateMeans')
    for (arm,scale), rows in sorted(results.items()):
        groups = defaultdict(list)
        for d,_,_,*f in rows:
            groups[d].append(f)
        means = np.mean([np.mean(g,axis=0) for g in groups.values()],axis=0)
        print(arm,scale,len(set(r[1] for r in rows)),len(set(r[2] for r in rows)),len(rows),
              *np.sum([r[3:] for r in rows],axis=0),run.ave(means))


if __name__ == '__main__':
    files = run.inputs(Path(sys.argv[1]))
    real(run.near(run.s19(files[run.CSV])[0])[2], 'S19A')
    real(run.near(run.may(files))[2], 'May')
    artificial(list(run.historical(files['S01/DominicaCodas.csv'])))
