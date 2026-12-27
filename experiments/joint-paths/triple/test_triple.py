"""Exhaustive tiny matchings, including ties, crossings and signed weights."""
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
import runpy


here = Path(__file__).resolve().parent
primary = runpy.run_path(str(here/'triple.py'))
second = runpy.run_path(str(here/'audit.py'))
S, C, T = (primary[k] for k in ('S','C','T'))
limit = 2000*S*30
edges = [-10**6, -30, 0, 30, 10**6]


def instances():
    # Exact cutoff, ties, reversed marks, near-equal times, and long separations.
    yield [0,0,1*S], [C-2*S,C,C+S,C+S]
    yield [0,T*S,T*S], [C,C+(T+29)*S,C+(T+31)*S]
    yield [0,T*S,T*S+1], [C,C+(T-31)*S,C+(T-29)*S]
    rng = Random(3349)
    for _ in range(197):
        n, m = rng.randrange(1,5), rng.randrange(1,5)
        start = rng.randrange(10**20)
        def mark():
            return rng.choice((0, 0, T*S, 2*T*S))+rng.randrange(-10,11)*(S//10)
        a = sorted(start+mark() for _ in range(n))
        d = rng.choice((-35,-30,0,0,0,30,35))*S
        b = sorted(start+C+d+mark() for _ in range(m))
        yield a,b


def trial(a,b,rng):
    windows = {c:(lo,hi) for c,lo,hi in primary['windows'](a,b)}
    prices = [rng.randrange(-5,10) for _ in a+b]
    n,m = len(a),len(b)
    near = {c for c,(lo,hi) in windows.items() if lo <= limit and hi >= -limit}
    far = {c for c,(lo,hi) in windows.items() if lo <= -limit or hi >= limit}
    strips = [{c for c,(lo,hi) in windows.items() if lo <= y*2000*S and hi >= x*2000*S}
              for x,y in zip(edges,edges[1:])]
    pools = [set(windows),near,far,*strips]

    def ok(c,d):
        i,j = c
        p,q = d
        da, db = a[i]-a[p], b[j]-b[q]
        return 1000*abs(db-da) <= 3*abs(da+db)+2000*S

    def weight(c):
        i,j = c
        return prices[i]+prices[n+j]

    # Enumerate all positive increasing subsequences requiring only adjacent tests.
    maxima = [0]*len(pools)
    for length in range(1,min(n,m)+1):
        for aa in combinations(range(n),length):
            for bb in combinations(range(m),length):
                path = list(zip(aa,bb))
                if any(weight(c)<=0 for c in path):
                    continue
                if all(ok(c,d) for c,d in zip(path,path[1:])):
                    for k,pool in enumerate(pools):
                        if all(c in pool for c in path):
                            maxima[k] = max(maxima[k],sum(map(weight,path)))
    for pool, ref in zip(pools,maxima):
        assert primary['weighted_path'](a,b,pool,prices[:n],prices[n:]) == ref
        assert second['maximum'](a,b,prices,lambda i,j: (i,j) in pool) == ref

    visited = valid = crossings = 0
    memo = {}
    def characterize(path):
        nonlocal crossings
        if path in memo:
            return memo[path]
        fits = all(ok(c,d) for c,d in combinations(path,2))
        assert fits == second['feasible'](a,b,path)
        if not fits:
            memo[path] = None
            return None
        sorted_path = tuple(zip(sorted(i for i,_ in path),sorted(j for _,j in path)))
        if path != sorted_path:
            crossings += 1
        assert all(ok(c,d) for c,d in combinations(sorted_path,2))
        lower = max((windows[c][0] for c in path),default=0)
        upper = min((windows[c][1] for c in path),default=0)
        assert lower <= upper
        # Sorting must preserve each common feasible reference ordinate.
        assert all(windows[c][0] <= lower <= upper <= windows[c][1] for c in sorted_path)
        near_possible = lower <= limit and upper >= -limit
        branch = next(k for k,(x,y) in enumerate(zip(edges,edges[1:]))
                      if lower <= y*2000*S and upper >= x*2000*S)
        tally = sum(map(weight,path))
        assert tally <= maxima[0] and tally <= maxima[3+branch]
        assert tally <= maxima[1 if near_possible else 2]
        memo[path] = near_possible, branch, tally
        return memo[path]

    # Enumerate every matching and every labeling by three paths.
    for count in range(min(n,m)+1):
        minimum = sum(prices)-(n-count)*max(0,max(prices[:n]))-(m-count)*max(0,max(prices[n:]))
        for aa in combinations(range(n),count):
            for bb in permutations(range(m),count):
                for colors in product(range(3),repeat=count):
                    visited += 1
                    groups = [characterize(tuple((i,j) for i,j,h in zip(aa,bb,colors) if h==t))
                              for t in range(3)]
                    if None in groups:
                        continue
                    valid += 1
                    total = sum(v for _,_,v in groups)
                    assert minimum <= total
                    if sum(z for z,_,_ in groups) < 2:
                        assert total <= maxima[0]+2*maxima[2]
                    else:
                        third = next((q for z,q,_ in groups if not z),groups[-1][1])
                        assert total <= maxima[3+third]+2*maxima[1]
    return visited, valid, crossings


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    rand = Random(741)
    records = [trial(a,b,rand) for a,b in instances()]
    total,valid,crossings = map(sum,zip(*records))
    print('instances',len(records),'assignments',total,'admissible',valid,'crossing paths',crossings)
    assert crossings > 0
