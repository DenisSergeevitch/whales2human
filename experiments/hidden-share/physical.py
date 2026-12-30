"""Independent finite-law arithmetic for T-4399, physical two-state coordinates."""
from fractions import Fraction as F
from itertools import product
from math import lcm,prod
from functools import lru_cache

neg = F(-1,4)
b,t = F(1,2),F(1,24)


def interpolation(nodes, x):
    return [prod((x-v)/(u-v) for v in nodes if u!=v) for u in nodes]


@lru_cache(None)
def tables(x, level):
    # First mark starts with stationary retained probabilities 1/2 and 1/2.
    # Matrix for an uninspected mark is M or Q-M, the two complementary
    # answers use D and M-D. Entries in physical coordinates only.
    arrays = {}
    a = 1-b
    for bit in (0,1):
        m = [[F(1,4)+(1 if i==0 else -1)*(2*bit-1)*level*(i==j)
              for j in range(2)] for i in range(2)]
        for i,j in product(range(2),repeat=2):
            d = (a*(m[0][j]+m[1][j])+(1-x)*(m[i][j]-m[1-i][j]))/2
            assert 0<d<m[i][j]
            for state,entry in enumerate([m[i][j],d,m[i][j]-d]):
                arrays.setdefault((state,bit),[]).append(entry)
    base=lcm(*(x.denominator for v in arrays.values() for x in v))
    return base,{k:tuple(int(base*x) for x in group) for k,group in arrays.items()}


def probabilities(pop, n, k):
    assert sum(pop.values()) == 1 and min(pop.values()) >= 0
    systems = [(w, *tables(x,level)) for (x,level),w in pop.items()]
    den=lcm(*[2*base**n*w.denominator for w,base,_ in systems])
    vec={}
    for pattern in product(range(3),repeat=n-1):
        if sum(v!=0 for v in pattern)>k:
            continue
        total=0
        for marks in product(range(2),repeat=n):
            seq=tuple(zip((0,)+pattern,marks))
            ways=0
            for w,base,arr in systems:
                r=s=1
                for c in seq:
                    u,v,x,y=arr[c]
                    r,s=r*u+s*x,r*v+s*y
                ways += int(w*den/(2*base**n))*(r+s)
            vec[seq]=F(ways,den)
            total+=ways
        if not any(pattern): assert total==den
    return vec


def incidence(n):
    return [F(0),F(1,4),b] if n==2 else [F(0),F(1,8),F(3,8),b]


for k in (2,3):
    grid=incidence(k)
    w=interpolation(grid,neg)
    c=1/sum(z for z in w if z>0)
    assert c == {2:F(1,4),3:F(2,27)}[k]
    null={(u,t):c*v for u,v in zip(grid,w) if v>0}
    alt={(u,t):-c*v for u,v in zip(grid,w) if v<0}
    alt[neg,t]=c
    checked=0
    for n in range(1,6):
        a,bv=probabilities(null,n,k),probabilities(alt,n,k)
        assert a==bv
        checked+=len(a)
    a,bv=probabilities(null,k+2,k+1),probabilities(alt,k+2,k+1)
    dif=max(abs(a[u]-bv[u]) for u in a)
    assert dif==0
    print('weighted',k,c,'matched through five',checked,'adjacent proof attempt failed',dif)
    # First tried k+2 marks. Consecutive checked gaps cannot supply x powers
    # consecutively because M22 vanishes. Use every second gap instead.
    def stretched(pop):
        ans=0
        n=2*(k+1)
        for (x,r),mass in pop.items():
            den,coeff=tables(x,r)
            left=right=1
            for j in range(n):
                aa,bb,cc,dd=coeff[(j%2,1)]
                left,right=left*aa+right*cc,left*bb+right*dd
            ans+=mass*(left+right)/(2*den**n)
        return ans
    diff=abs(stretched(null)-stretched(alt))
    assert diff>0
    print('next gap spaced',2*(k+1),'marks',diff)

grid=incidence(3)
a=F(99,100)
s=t
while True:
    s/=2
    strength = interpolation([F(0),t*t,t*t/4],s*s)[1:]
    corrections=[(x,r,a*v*w) for x,v in zip(grid,interpolation(grid,neg))
                 for r,w in zip((t,t/2),strength)]
    if sum(abs(z) for _,_,z in corrections)<=1-a:
        break
alt={(neg,s):a}
null={(F(0),s):a}
for x,r,z in corrections:
    for pop,k in [(null,(x if z>0 else F(0),r)),(alt,(F(0) if z>0 else x,r))]:
        pop[k]=pop.get(k,0)+abs(z)
for pop in (alt,null):
    pop[F(0),t]=pop.get((F(0),t),0)+1-sum(pop.values())
for n in range(1,5):
    av,bv=probabilities(null,n,n-1),probabilities(alt,n,n-1)
    assert av==bv
    print('ordinary',n,'weak t',s,'all gaps',len(av))
for n in (5,6):
    av,bv=probabilities(null,n,n-1),probabilities(alt,n,n-1)
    print('ordinary',n,'max difference',max(abs(av[u]-bv[u]) for u in av))
