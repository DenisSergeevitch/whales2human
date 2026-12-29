"""Forward checks of every candidate, plus an independent direct posterior grid."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds as b
from bounds import I, HALF, add, sub, det, mul, inv, rows, chain

GRID = tuple(F(i,4) for i in range(5))


def spectral(q, x):
    """Alternate exact test via trace and determinant of C Q^-1.
    Compare radicals by signs and squares. No construction is used.
    """
    a, b = q[1], q[2]
    c00, c01, c10, c11 = [v*p for v, p in zip(q, x)]
    area = 1-a-b
    z = ((1-b)*c00-b*c01-a*c10+(1-a)*c11)/area
    w = (c00*c11-c01*c10)/area
    t, d = 2-z, 1-z+w
    delta = t*t-4*d
    if t < 0 or t >= 2 or delta < 0 or w <= 0:
        return False
    if d < 0:
        return (1-t)*max(x) <= w
    side = t-2*(1-max(x))
    return side <= 0 or side*side <= delta


def verify(q, x, made):
    """Use stationary true-state flux and solve next-report recursions."""
    f, d0, d1 = made
    p = add(add(f, d0), d1)
    assert rows(p) == (1, 1) and min(p[1:3]) > 0
    assert min(f+d0+d1) >= 0 and max(rows(f)) <= 1 and det(sub(I, f)) > 0
    pi = (p[2]/(p[1]+p[2]), p[1]/(p[1]+p[2]))
    emission = []
    for mark in (d0, d1):
        weights = [pi[0]*mark[j]+pi[1]*mark[j+2] for j in (0, 1)]
        assert sum(weights) > 0
        post = [v/sum(weights) for v in weights]
        for i in (0, 1):
            assert all(mark[2*i+j] == rows(mark)[i]*post[j] for j in (0, 1))
        emission.append((sum(weights), post))
    assert emission[0][0]*q[1] == emission[1][0]*q[2]
    for j, mark in enumerate((d0, d1)):
        a, b = rows(mark)
        v = (b+f[2]*a/(1-f[0]))/(1-f[3]-f[2]*f[1]/(1-f[0]))
        u = (a+f[1]*v)/(1-f[0])
        for i, (_, (m, n)) in enumerate(emission):
            assert m*u+n*v == q[2*i+j]
            assert m*a+n*b == x[2*i+j]*q[2*i+j]
    target = tuple(y*z for y, z in zip(q, x))
    observed = sub(I, mul(mul(target, inv(q)), sub(I, q)))
    assert det(p) == det(observed)
    return pi[0]*p[1]+pi[1]*p[2]


def direct(q,x,n=12):
    """Independent integer grid. Work with R00=u/n > R10=v/n.

    Solve K=inv(R)Q, B=inv(R)C, F=(K-B)inv(K) directly.
    Q and C have common input denominator 16 on the specified grid.
    """
    def solve(m,u,v):
        return ((n-v)*m[0]-(n-u)*m[2], (n-v)*m[1]-(n-u)*m[3],
                u*m[2]-v*m[0], u*m[3]-v*m[1])
    A = tuple(int(i*16) for i in q)
    C = tuple(int(i*j*16) for i,j in zip(q,x))
    assert all(a == 16*i and c == a*j for i,j,a,c in zip(q,x,A,C))
    for u in range(1,n+1):
        for v in range(u):
            B = solve(C,u,v)
            if min(B) < 0 or not det(B):
                continue
            K = solve(A,u,v)
            if min(K) < 0:
                continue
            h = det(K)
            a,c,d,e = sub(K,B)
            G = (a*K[3]-c*K[2], c*K[0]-a*K[1],
                 d*K[3]-e*K[2], e*K[0]-d*K[1])
            if any(z*h < 0 for z in G):
                continue
            den = n*16*(u-v)
            p = F(G[1],h)+F(B[0]*(n-u)+B[1]*(n-v),den)
            r = F(G[2],h)+F(B[2]*u+B[3]*v,den)
            assert 0 < p <= 1 and 0 < r <= 1
            calibrated = A[2]*u >= 3*A[1]*v and A[1]*(n-v) >= 3*A[2]*(n-u)
            yield 2*p*r/(p+r),calibrated


def measured(q,x,r,floors):
    f,d0,d1 = b.realize(q,x,r)
    rate = verify(q,x,(f,d0,d1))
    p = add(f,add(d0,d1))
    pi = b.stationary(p)
    # Independently compute the conditional accuracy from hidden-state flux.
    v = [[pi*j[k]+(1-pi)*j[2+k] for j in (d0,d1)] for k in (0,1)]
    z = tuple(v[k][k]/sum(v[k]) for k in (0,1))
    assert z == b.retained(q,r)
    if floors:
        assert all(a >= u for a,u in zip(z,floors))
    return rate


def check(q,x,floors,stats):
    stats["tested"] += 1
    ans = b.range_of_rates(q,x,floors)
    if not floors:
        assert (ans is not None) == spectral(q,x)
    if not ans:
        return None
    stats["pass"] += 1
    c,e,t,d = b.data(q,x)
    outer,low,high,top = b.directions(c,e,t,d)
    if floors:
        k,m = floors
        low = min(low,b.ray_of_mark(b.stationary(q),1-m))
        high = max(high,b.ray_of_mark(b.stationary(q),k))
    (small,r),(large,s) = ans
    assert 0 < small <= large <= 1
    stats["singular miss"] += d == 0
    stats["repeated root"] += t*t == 4*d
    stats["negative determinant"] += d < 0
    stats["nontrivial"] += small < large
    stats["irrational endpoints"] += any(isinstance(z,b.Quadratic) for z in (small,large))
    for a,y in b.candidates(e,d,(outer,low,high,top),b.stationary(add(e,c))):
        v = measured(q,x,b.posterior(a,y),floors)
        assert small <= v <= large
        stats["candidates"] += 1
    assert measured(q,x,r,floors) == small and measured(q,x,s,floors) == large
    if not floors:
        at_max = measured(q,x,b.posterior(top,outer),None)
        at_min = measured(q,x,b.posterior(high,low),None)
        stats["insufficient accuracy corners"] += (
            min(at_min,at_max) != small or max(at_min,at_max) != large)
    return small,large


def named():
    examples = [(chain(F(3,11),F(6,11)),(F(11,16),F(11,18),F(11,18),F(11,15))),
                (chain(F(3,5),F(3,5)),(HALF,F(1),HALF,F(1)))]
    q,x = examples[0]
    for post,want in ((I,F(1,3)),((1,0,F(1,4),F(3,4)),F(9,32))):
        assert measured(q,x,tuple(map(F,post)),None) == want
    for i,(q,x) in enumerate(examples,1):
        for k in (None, F(3,5), F(3,4), F(9,10), F(1)):
            floor = (k,k) if k else None
            span = check(q,x,floor,Counter())
            print("example",i,"floor",k, "range", *(map(str,span) if span else ["empty"]))
            if span and (k is None or k == F(3,4)):
                for score,r in b.range_of_rates(q,x,floor):
                    print("  R",*map(str,r),"rate",score,"accuracies",*map(str,b.retained(q,r)))


def run():
    stats = [Counter(),Counter()]
    for a,c in product(GRID[1:-1],repeat=2):
        if a+c == 1:
            continue
        q = chain(a,c)
        for x in product(GRID,repeat=4):
            raw = check(q,x,None,stats[0])
            floor = check(q,x,(F(3,4),)*2,stats[1])
            if floor:
                assert raw and raw[0] <= floor[0] <= floor[1] <= raw[1]
                stats[1]["narrower"] += raw != floor
            if raw and not floor:
                stats[1]["newly empty"] += 1
            found = [False,False]
            matches = [[False,False],[False,False]]
            for v,calibrated in direct(q,x):
                for i,(valid,answer) in enumerate(((True,raw),(calibrated,floor))):
                    if valid:
                        assert answer and answer[0] <= v <= answer[1]
                        found[i] = True
                        stats[i]["direct grid witnesses"] += 1
                        for j in (0,1):
                            matches[i][j] |= v == answer[j]
            for i in (0,1):
                stats[i]["direct grid tables"] += found[i]
                stats[i]["both endpoints on grid"] += all(matches[i])
    for floor,z in zip(("none","3/4"),stats):
        print("floor", floor)
        for i,j in sorted(z.items()):
            print(" ",i,j)
    assert stats[0]["tested"] == 3750 and stats[0]["pass"] == 920
    print("all comparisons exact")


if __name__ == "__main__":
    named()
    run()
