"""Synthetic tests of independent full enumeration and path pruning."""
from itertools import combinations, permutations, product
from random import Random
from joint import covers, depth, validate, prefix
from find_joint import optimize


def exhaustive(a,b,rate,err,k):
    def ok(path):
        return all(2000*abs((b[j]-b[q])-(a[i]-a[p])) <= 8000*err+rate*abs(a[i]+b[j]-a[p]-b[q])
                   for (i,j),(p,q) in combinations(path,2))
    for m in reversed(range(min(len(a),len(b))+1)):
        for ii in combinations(range(len(a)),m):
            for jj in permutations(range(len(b)),m):
                for codes in product(range(k),repeat=m):
                    if all(ok([(i,j) for i,j,c in zip(ii,jj,codes) if c==z]) for z in range(k)):
                        return m


def check(a,b,rate,err,k):
    dp = prefix(a,b,rate,err)
    for i,j in product(range(len(a)),range(len(b))):
        assert dp[i][j] == 1+max((dp[p][q] for p in range(i) for q in range(j)
            if 2000*abs((a[i]-a[p])-(b[j]-b[q])) <= 8000*err+rate*(a[i]-a[p]+b[j]-b[q])), default=0)
    depths = depth(a,b,rate,err)
    best = exhaustive(a,b,rate,err,k)
    one = exhaustive(a,b,rate,err,1)
    for pool in (list(depths), [c for c,z in depths.items() if z >= best-(k-1)*one]):
        groups, upper, dual = optimize(a,b,rate,err,k,pool)
        assert validate(a,b,rate,err,groups) == best <= upper
    return best == upper


if __name__=='__main__':
    rng = Random(3345)
    tight = 0
    for _ in range(150):
        a,b = (sorted(rng.randrange(25) for i in range(rng.randrange(1,6))) for _ in range(2))
        tight += check(a,b,rng.choice((0,6,500,1999)),rng.randrange(3),rng.randrange(1,4))
    print('checked',150,'tight',tight)
