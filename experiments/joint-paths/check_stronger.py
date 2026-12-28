"""Test all binary matchings on 120 small random inputs, including ties."""
from itertools import combinations, permutations
from random import Random
from joint import problem
from stronger import alternatives


def check(a, b, rate, err):
    pool = [(i,j) for i in range(len(a)) for j in range(len(b))]
    cells, base = problem(a,b,rate,err,3,pool)
    rows = base + alternatives(cells,base,a,b,100)
    checks = 0
    for size in range(1+min(len(a),len(b))):
        for ii in combinations(range(len(a)),size):
            for jj in permutations(range(len(b)),size):
                chosen = set(zip(ii,jj))
                x = [int(c in chosen) for c in cells]
                h = []
                for z,(i,j) in enumerate(cells):
                    # Compute incoming heights without using the cover graph.
                    h.append(max((h[t]+x[t] for t,(p,q) in enumerate(cells[:z])
                                  if 2000*((b[j]-a[i])-(b[q]-a[p])) >
                                  8000*err+rate*abs(a[i]+b[j]-a[p]-b[q])), default=0))
                if any(t+r > 3 for t,r in zip(h,x)):
                    continue
                values = x+h
                assert all(sum(values[t] for t in pos)-sum(values[t] for t in neg) <= rhs
                           for rhs,pos,neg in rows)
                checks += 1
    return checks


if __name__ == '__main__':
    rng = Random(3349)
    total = 0
    for _ in range(120):
        a,b = (sorted(rng.randrange(12) for _ in range(rng.randrange(1,5))) for _ in range(2))
        total += check(a,b,rng.choice((0,6,500,1999)),rng.randrange(4))
    print('feasible matchings checked',total)
