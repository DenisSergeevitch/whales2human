"""T-4508. A is one source, B is two sources. Use integers or fractions."""
from fractions import Fraction as F
from typing import NamedTuple


class Model(NamedTuple):
    stationary: tuple
    transition: tuple
    change: F
    second: F
    third: F
    d: F
    same_bab: F
    same_bbb: F


def span(p,q,b,theta):
    """Range of d for outside share b and conditional BB switch rate theta."""
    p,q,b,theta = map(F,(p,q,b,theta))
    if not all(0<t<1 for t in (p,q,b)) or not 0<=theta<=1:
        raise ValueError("use interior p,q,b and a BB switch rate in [0,1]")
    r,g = 1-p,1-b
    a = r*theta
    lo,hi = max(-a,a-2*g*r,-p*b),min(a,2*b*r-a,p*g)
    return None if lo>hi else (lo,hi)


def model(p,q,b,theta,d):
    """One complete three-source mechanism."""
    p,q,b,theta,d = map(F,(p,q,b,theta,d))
    support = span(p,q,b,theta)
    if not support or not support[0]<=d<=support[1]:
        raise ValueError("incompatible table or d outside support")
    r,g,z = 1-p,1-b,q/(p+q)
    a = r*theta
    x,y,w = (a+d)/(2*b),(a-d)/(2*g),b+d/p
    transition = ((1-q,q*w,q*(1-w)), (p,r-x,x), (p,y,r-y))
    pi = (1-z,z*b,z*g)
    mu = r-x-y
    bab = b*b+g*g+(b-g)*d/p
    bbb = 1-a*(r+mu)/(r*r)
    return Model(pi,transition,z*(2*p+a),1-p-q,mu,d,bab,bbb)


def excess(m,n):
    """Expected true changes minus expected same-count shuffle mean."""
    if not isinstance(n,int) or n<3:
        raise ValueError("n must be an integer of at least 3")
    s,t = m.second,m.third
    c0 = 1-sum(x*x for x in m.stationary)
    c1 = c0-m.change
    u,v,total = c0,c1,F(0)
    for j in range(2,n):
        u,v = v,(s+t)*v-s*t*u
        total += F(2*(n-j),n)*(v-c1)
    return total


def bounds(p,q,b,theta,n):
    """Ordered attainable endpoints and witnesses. None for an empty model."""
    support = span(p,q,b,theta)
    if support is None:
        return None
    made = (model(p,q,b,theta,d) for d in support)
    return tuple(sorted(((excess(m,n),m) for m in made),key=lambda v:v[0]))


def audit(p,q,b,theta,pattern,same):
    """Third eigenvalue from a conditional same-source frequency, or None."""
    p,q,b,theta,same = map(F,(p,q,b,theta,same))
    support = span(p,q,b,theta)
    if not support or not 0<=same<=1:
        return None
    r,g = 1-p,1-b
    a = r*theta
    if pattern=="BAB":
        if b==g and same!=F(1,2):
            return None
        mu = r+(p*(same-b*b-g*g)-a)/(2*b*g)
    elif pattern=="BBB":
        if not a:
            return r if same==1 else None
        mu = r*r*(1-same)/a-r
    else:
        raise ValueError("choose BAB or BBB")
    v,w = sorted(model(p,q,b,theta,d).third for d in support)
    return mu if v<=mu<=w else None
