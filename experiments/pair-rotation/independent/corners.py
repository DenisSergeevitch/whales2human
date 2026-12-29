"""Rational check of the shifted mechanisms. Pure Python. Flat row-major pairs."""
from fractions import Fraction as R
from math import prod


def arr(values, base=1):
    return tuple(R(x,base) for x in values)


I = arr((1,0,0,1))
pairs = ((0,1),(0,2),(1,2))
subsets = ((),(0,),(1,),(2,))+pairs


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b,strict=True))


def times(a,t):
    return tuple(x*t for x in a)


def mul(a,b):
    return tuple(a[i]*b[j]+a[i+1]*b[j+2] for i in (0,2) for j in (0,1))


def det(a):
    u,v,w,x = a
    return u*x-v*w


def solve(a,b):
    # Solve by eliminating the second unknown, two right-hand sides.
    u,v,w,x = a
    if not x:
        assert v and w
        return solve(a[2:]+a[:2],b[2:]+b[:2])
    y = tuple((b[j]-b[j+2]*v/x)/(u-w*v/x) for j in range(2))
    return y+tuple((b[j+2]-w*y[j])/x for j in range(2))


def measure(m):
    f,d,s,p = m
    assert all(0<x<1 for x in f+sum(d,())+sum(s,()))
    assert all(0<=x<1 for x in p)
    P = plus(f,plus(*d))
    assert P[0]+P[1] == P[2]+P[3] == 1
    # First retained mark from unnormalized stationary flow.
    flux = tuple(P[2]*v[i]+P[1]*v[i+2] for v in d for i in range(2))
    U = times(flux,1/sum(flux))
    ops, N = {}, {}
    for S in subsets:
        u = tuple(x*prod(1-s[k][i] for k in S) for i,x in enumerate(f))
        M = tuple(times(solve(minus(I,u),v), prod(1-p[k] for k in S)) for v in d)
        ops[S] = M
        right = tuple(v[i]+v[i+1] for i in (0,2) for v in M)
        N[S] = mul(U,right)
        if not S:
            V = right
    Q = plus(*ops[()])
    lag = mul(mul(U,Q),V)
    return N,lag[0],(det(P),det(Q),det(N[()])),ops


def build(name,noise=True):
    s = tuple(arr(row,10) for row in ((2,3,4,7),(4,8,2,5),(8,6,3,2)))
    p = arr((2,4,5),20) if noise else arr((0,0,0))
    f,g,v = arr((8,36,33,36),200),arr((8,12,11,9),20),arr((8,2,7,3),10)
    if name=='double':
        f,g,v = arr((736,10,10,736),1000),arr((8,2,2,8),10),arr((9,5,5,1),10)
    elif name=='boundary':
        g = arr((1,1,1,1),2)
    elif name=='fresh1':
        f,g,v = arr((7,2,4,5),30),arr((6,4,7,3),10),arr((5,8,3,7),11)
        s = tuple(arr(r,10) for r in ((1,8,6,2),(3,2,5,7),(7,6,1,4)))
        p = arr((1,2,3),17)
    elif name=='fresh2':
        f,g,v = arr((7,9,1,8),41),arr((4,3,1,6),7),arr((5,2,4,3),7)
        s = tuple(arr(r,11) for r in ((5,2,7,5),(1,5,7,3),(4,3,8,6)))
        p = arr((0,2,1),13)
    else:
        assert name=='primary'
    both = minus(g,f)
    x = tuple(a*b for a,b in zip(both,v))
    return f,(x,minus(both,x)),s,p


def shifted(delta):
    # Independent row-scaling form of the boundary perturbation.
    f,d,s,p = build('boundary')
    b = 1/(1-p[0])
    L = tuple(1+delta/(b*s[0][i]) for i in (0,3))
    def scale(x):
        return tuple(a*L[i//2] for i,a in enumerate(x))
    g = minus(I,scale(minus(I,f)))
    u = [list(v) for v in s]
    for i in range(4):
        if i in (0,3):
            u[0][i] = L[i//2]*b*s[0][i]/(b+delta)
            for k in [1,2]:
                u[k][i] = L[i//2]*f[i]*s[k][i]/g[i]
        else:
            u[0][i] = (delta+b*s[0][i])/(b+delta)
    return g, tuple(scale(a) for a in d),tuple(map(tuple,u)),(1-1/(b+delta),*p[1:])


def audit():
    base = measure(build('boundary'))
    for k in (-1,0,1):
        t = R(k,1000)
        m = shifted(t)
        N,z,dets,ops = measure(m)
        assert dets[0] == -R(81,28)*t
        assert (z,dets[1:]) == (base[1],base[2][1:])
        assert all(ops[S]==base[3][S] for S in subsets[:-1])
        print(k,"det P Q G",*dets)
        print("BC silence",sum(N[1,2]),float(sum(N[1,2])))
        print("BC by labels",*(f"{float(q):.12f}" for q in N[1,2]))
        print("000 + 010",z)
    for name in ("primary","double","fresh1","fresh2"):
        N,z,dets,_ = measure(build(name))
        print(name,"det P Q G",*dets,"BC silence",sum(N[1,2]))


if __name__ == '__main__':
    audit()
