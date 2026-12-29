"""Independent finite tests for fixed-quota hull minima."""
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import hull_gain as g


def trials():
    rng = Random(4410)
    hulls = assignments = 0
    for _ in range(120):
        n = rng.randrange(3,8)
        xy = tuple((rng.randint(-10,10),rng.randint(-10,10)) for _ in range(n))
        k = rng.randint(1,n)
        actual = set(g.subset(xy,k))
        points = [tuple(map(sum,zip(*s))) for s in combinations(xy,k)]
        for a,b in product(range(-3,4),repeat=2):
            assert max(a*x+b*y for x,y in points)==max(a*x+b*y for x,y in actual)
        hulls += 1
        buckets = [1,1,n-2] if rng.choice((True,False)) else [n-k,k] if k<n else [n]
        options = [(size, [tuple(rng.randint(-9,9) for _ in range(n))
                           for _ in range(rng.randint(1,3))]) for size in buckets]
        names = [j for j,size in enumerate(buckets) for _ in range(size)]
        exact = min(sum(min(sum(cost[i] for i,value in enumerate(order) if value==j)
                            for cost in variants)
                        for j,(_,variants) in enumerate(options))
                    for order in set(permutations(names)))
        assert exact==g.assign(options)
        assignments += 1
    print("Hull supports, held profile assignments",hulls,assignments)


if __name__=="__main__":
    trials()
