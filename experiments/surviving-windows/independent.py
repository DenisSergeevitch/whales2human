"""Independent check of determinant, grid and bounds for #4405. No field data."""
from itertools import product
from math import isqrt
from fractions import Fraction as F
from collections import defaultdict
from random import Random


def mat(first):
    return [[first, first+1],[first+2,first+3]]


H,G,T = map(mat,(0,4,8))
powers = [(i,j,k,l) for i in range(2) for j in range(2)
          for k in range(2) for l in range(2)]


def det_entries(m):
    return [(1,m[0][0],m[1][1]),(-1,m[0][1],m[1][0])]


def terms():
    # det(H)det(H-G) + det(G)det(T)
    for a,i,j in det_entries(H):
        for b,k,l in det_entries(H):
            for x,y in product(range(2),repeat=2):
                yield a*b*(-1)**(x+y), (i,j,k+4*x,l+4*y)
    for a,i,j in det_entries(G):
        for b,k,l in det_entries(T):
            yield a*b, (i,j,k,l)
    # tr(adj(H-G) G adj(H) T)
    for i,j,k,l in powers:
        for x in range(2):
            yield (-1)**(i+j+k+l+x), (H[1-j][1-i]+4*x,G[j][k],H[1-l][1-k],T[l][i])


def expand(raw,counts):
    translated = defaultdict(int)
    for coefficient,t in raw:
        for used in product((False,True),repeat=len(t)):
            p = coefficient
            keep = []
            for pick,j in zip(used,t):
                if pick:
                    keep.append(j)
                else:
                    p *= counts[j]
            translated[tuple(sorted(keep))] += p
    return translated


def centered(terms,c,e):
    poly = expand(terms,c)
    crude = 0
    rest = 0
    for m,b in poly.items():
        if m:
            w = abs(b)*e**len(m)
            crude += w
            rest += (len(m)-1)*w
    rims = []
    for z in product(range(2),range(2),range(2),range(3)):
        i,j,g,t = z
        active = {H[i][j]}
        if g:
            active.add(G[i][j])
        if t<2:
            active.add(T[i][t])
        diff = defaultdict(int)
        for m,b in poly.items():
            for a,x in enumerate(m):
                if x in active:
                    diff[m[:a]+m[a+1:]] += b
        midpoint = diff[()]
        deviation = sum(abs(v)*e**len(q) for q,v in diff.items() if q)
        rims.extend([midpoint+deviation,midpoint-deviation])
    radius = min(crude,rest+e*(max(rims)-min(rims)))
    return poly[()],radius


def original(c,e):
    n = sum(c[:4])
    h,g,t = [[(max(0,m-e),min(n,m+e)) for m in c[i:i+4]] for i in (0,4,8)]
    def plus(u,v):
        return u[0]+v[0],u[1]+v[1]
    def minus(u,v):
        return u[0]-v[1],u[1]-v[0]
    def mul(u,v):
        p = [a*b for a in u for b in v]
        return min(p),max(p)
    def det(x):
        return minus(mul(x[0],x[3]),mul(x[1],x[2]))
    def mixed(x,y):
        return minus(plus(mul(x[0],y[3]),mul(x[3],y[0])),
                     plus(mul(x[1],y[2]),mul(x[2],y[1])))
    d = det(h)
    a,b,p = mixed(g,h),mixed(t,h),mixed(g,t)
    w = plus(minus(plus(mul(d,d),mul(a,b)),mul(plus(a,p),d)),
             mul(det(g),det([minus(u,v) for u,v in zip(h,t)])))
    return d,w


def code(d,f):
    if d[0]<=0<=d[1] or f[0]<=0<=f[1]:
        return 0
    return 1 if f[0]>0 else -1


def grid(a):
    # At mark 2 the equal and unequal entries are 1/8 and 3/8.
    # G is 4/5 of H. T has entries a times 5/16 and 3/16.
    first = [None,None]
    for j in range(11):
        n = 320*10**j
        c = [n//8,3*n//8,3*n//8,n//8,n//10,3*n//10,3*n//10,n//10,
             n*5*a//16,n*3*a//16,n*3*a//16,n*5*a//16]
        e0 = isqrt(25*n//8)
        standard = code(*original(c,e0+(8*e0*e0<25*n)))
        e = isqrt(13*n//4)
        e += 4*e*e<13*n
        bounds = [centered(table,c,e) for table in
                  ([(1,(0,3)),(-1,(1,2))],terms())]
        advanced = code(*[(m-r,m+r) for m,r in bounds])
        for k,r in enumerate((standard,advanced)):
            assert r in (0,1 if a<F(1,2) else -1)
            if r and first[k] is None:
                first[k] = n
        if n in (32000,320000):
            print('a',a,'n',n,'sign guard radius / absolute center',*[round(r/abs(m),7) for m,r in bounds])
    print('a',a,'first original, centered',first)
    assert first==[32000000,320000]


def models(N=300):
    rng = Random(522)
    nonsingular = 0
    for k in range(N):
        P = []
        Fm,M0,M1 = [],[],[]
        for i in range(2):
            z = rng.randint(1,19)
            P.extend([F(z,20),F(20-z,20)])
        survival = [F(rng.randint(1,8),8) for _ in range(4)]
        if k%2:
            survival[3] = survival[1]*survival[2]
            survival[0] = 1
        K = [p*s for p,s in zip(P,survival)]
        for t in K:
            f = rng.randint(0,8)
            m = rng.randint(0,9-f)
            Fm.append(f*t/9)
            M0.append(m*t/9)
            M1.append((9-f-m)*t/9)
        x = rng.randint(0,10)
        u = [F(x,10),F(10-x,10)]
        d = (1-Fm[0])*(1-Fm[3])-Fm[1]*Fm[2]
        def step(p,m,exact=False):
            if exact:
                a,b = p
            else:
                a = ((1-Fm[3])*p[0]+Fm[2]*p[1])/d
                b = (Fm[1]*p[0]+(1-Fm[0])*p[1])/d
            return [a*m[0]+b*m[2],a*m[1]+b*m[3]]
        def prob(pair,r):
            i,j = pair
            p = step(u,i)
            if r==2:
                p = step(p,[x+y for x,y in zip(M0,M1)])
            return sum(step(p,j,r==1))
        c = [prob(pair,r) for r in range(3) for pair in product((M0,M1), repeat=2)]
        D = c[0]*c[3]-c[1]*c[2]
        if D:
            nonsingular += 1
        z = sum(a*c[i]*c[j]*c[t]*c[w] for a,(i,j,t,w) in terms())
        assert z == D*D*(K[0]*K[3]-K[1]*K[2])
        if D and k%2:
            assert (z>0)-(z<0) == (P[0]>P[2])-(P[0]<P[2])
    print('independent transition models',N,'nonsingular',nonsingular)


if __name__ == '__main__':
    grid(F(1,4))
    grid(F(3,4))
    models()
