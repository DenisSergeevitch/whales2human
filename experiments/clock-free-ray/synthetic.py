"""Blind exhaustive comparison on small clocks, including rival paths."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
import runpy

dp = runpy.run_path(str(Path(__file__).with_name('align.py')))
minimum = dp['minimum']


def brute(a,b,w,V,free):
    """All ordered index subsets, no DP, no envelope or floating point.
    Boxes are disjoint on both axes. Check the ratio inequalities inline.
    """
    n = len(a)
    assert n == len(b)
    for t in (a,b):
        assert all(y-x>w for x,y in zip(t,t[1:]))
    M,N = (1500+V)**4,(1500-V)**4
    R,S = (1500+V)**2,(1500-V)**2

    def good(u,v):
        p,r,q,s = 0,1,0,1
        for j in range(1,len(u)):
            for i in range(j-1,-1,-1):
                x,y = a[u[j]]-a[u[i]],b[v[j]]-b[v[i]]
                if (x-w)*r > p*(y+w):
                    p,r = x-w,y+w
                if (y-w)*s > q*(x+w):
                    q,s = y-w,x+w
                if free:
                    if N*p*q > M*r*s:
                        return False
                elif S*p>R*r or S*q>R*s:
                    return False
        return True

    for k in range(n):
        subset = list(combinations(range(n),n-k))
        if any(good(u,v) for u in subset for v in subset):
            return k
    raise AssertionError('A single pair must be possible')


def plant(rng,n,V,free,missing):
    # Opposing source/receiver velocities, varying over each interval.
    # E = m*(1500-v)*(1500+v)*p, q maps B local to A physical.
    p,r = rng.choice([(9,10),(11,10),(1,1)]) if free else (1,1)
    a,b = [0],[987654321]
    for _ in range(n-1+missing):
        m,v = rng.randrange(1,7),rng.randint(-V,V)
        a.append(a[-1]+m*(1500-v)**2*p)
        b.append(b[-1]+m*(1500+v)**2*r)
    if missing:
        i,j = rng.sample(range(n+1),2)
        a.pop(i)
        b.pop(j)
    mu = rng.choice([0,1,10000,90000])
    for t in (a,b):
        for i in range(n):
            t[i] += rng.randint(-mu,mu)
    return a,b,2*mu


def boundaries():
    for V in (0,5,10):
        # Equality first, then exceed it by one tick.
        R,S = (1500+V)**2,(1500-V)**2
        for w in (0,2,100):
            for extra in (0,1):
                a,b = [0,R+w+extra],[0,S-w]
                for x,y in [(a,b),(b,a)]:
                    assert minimum(x,y,w,V,False)[0]==extra
                # The two adjacent increments need opposite extreme slopes.
                c,d = [0,a[1],a[1]+b[1]],[0,b[1],a[1]+b[1]]
                assert minimum(c,d,w,V,True)[0]==extra
    for n in (5,9):
        a = [x*700+400 for x in range(n)]
        b = [x*300-40 for x in range(n)]
        assert minimum(a,b,0,0,True)[:2]==(0,F(7,3))
        assert minimum(b,a,0,0,True)[:2]==(0,F(3,7))
        # At a fixed rate each common step consumes 3 A gaps and 7 B gaps.
        assert minimum(a,b,0,0,False)[0]==n-1-(n-1)//7
    # If the two boxes meet only at identical corrected times,
    # a closed inequality alone must not certify two emissions.
    assert not dp['geometry']([0,0],[0,0],0,F(1),F(1))
    # The lower envelope touches both equal boxes in the same corner.
    # This is unresolved even if another graph could achieve strictness.
    assert not dp['geometry']([0,0],[0,0],2,F(1),F(1))
    try:
        minimum([0,0],[0,0],2,0,False)
        raise AssertionError('A tie must be flagged as unresolved')
    except ValueError as exc:
        assert 'unresolved contact tie' in str(exc)


def run():
    boundaries()
    print('boundaries, hand clocks, strict ties passed')
    rng = Random(34351)
    counts = Counter()
    planted = 0
    for case in range(400):
        n = rng.randint(4,9)
        V = rng.choice([5,10])
        free = bool(rng.getrandbits(1))
        kind = case%4
        if kind<2:
            a,b,w = plant(rng,n,V,free,kind)
        else:
            a,b = [0],[37]
            w = rng.choice([0,2,6])
            for j in range(1,n):
                a.append(a[-1]+rng.randint(100,300))
                if kind==2:
                    b.append(b[-1]+rng.randint(100,300))
                else:
                    b.append(a[-1]+rng.choice([0,37])+rng.randint(-w//2,w//2))
        target = brute(a,b,w,V,free)
        cost,q,pairs,_ = minimum(a,b,w,V,free)
        assert cost==target,(case,a,b,w,V,free,cost,target)
        if kind<2:
            assert cost<=kind
            planted += 1
        assert minimum(b,a,w,V,free)[0]==cost
        assert minimum([x-10**20 for x in a],[x+43 for x in b],w,V,free)[0]==cost
        A,B = [a[i] for i,j in pairs],[b[j] for i,j in pairs]
        K = F(1500+V,1500-V)**2
        assert dp['geometry'](B,A,w,K,1/q)
        counts[kind,cost] += 1
    for k,s in enumerate(['planted','asymmetric omissions','independent','two offsets']):
        print(s,'omission histogram',sorted((i,c) for (j,i),c in counts.items() if j==k))
    print('exhaustive, reversal, reciprocal clock and origin checks',sum(counts.values()))
    print('planted within budget',planted)


if __name__=='__main__':
    run()
