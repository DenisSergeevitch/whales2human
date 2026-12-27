"""Independent upper certificate on a single price t = (11/9)^5.
Uses NumPy, upward rounding, actual adjacent chord intercepts and a
different grid from the executable in tight.py.
"""
from fractions import Fraction as F
from math import comb
import numpy as np

G=F(11,9)
M=1<<30


def root_floor(a,b,k):
    # Integer floor of M (a/b)^(1/k). Verify exactly.
    l,u=0,2*M
    v=a*M**k
    while u>l+1:
        mid=(l+u)//2
        if mid**k*b<=v:
            l=mid
        else:
            u=mid
    assert l**k*b<=v<(l+1)**k*b
    return l


def cap(k=192,R=80,n=613):
    assert k>=2 and R>=6
    a,b=G.numerator,G.denominator
    step=F(root_floor(a,b,k)+1-M,M)
    q=[(a*M-b*root_floor(a**i,b**i,k)+(a-b)-1)//(a-b) for i in range(1,k)]
    assert all(0<=u<=M for u in q)
    rev=root_floor(b,a,k)
    # For t<1 bracket it from below by repeated downward multiplication.
    past=[M]
    for _ in range(k*R):
        past.append(past[-1]*rev//M)
    values=np.array([M-x for x in past[::-1]]+[0]*(k*R),np.int64)
    size=len(values)
    total=0
    for _ in range(n):
        ext=np.pad(values,(k,k),constant_values=(M,0))
        assert np.all(np.diff(ext)<=0)
        intercept=a*ext[:-k]-b*ext[k:]
        total+=max(0,int(np.max(intercept[:-1]-intercept[1:])))
        raw=values*M
        for i,u in enumerate(q,1):
            ls=k-i
            np.maximum(raw, u*ext[ls:ls+size]+(M-u)*ext[ls+k:ls+k+size], out=raw)
        # Cap by one. Running minima are safe because V decreases and
        # the omitted right-tail error t/G^R increases with t.
        values=np.minimum.accumulate(np.minimum(M, (raw+M-1)//M))
    t=G**5
    approx=F(int(values[(R+5)*k]),M)
    cost=step*total/(4*(a-b)*M)
    bound=approx+cost+t*(F(1,20)+G**(-R))
    return dict(k=k,R=R,n=n,t=str(t),integer=int(approx*M),increments=total,
                step_upper=str(step),interpolation=float(cost),cap=str(bound),
                power_cap=float(bound))


def tail(n,k,x):
    # Probability of k or more successes, computed from the lower tail.
    a,b=x.numerator,x.denominator
    p=sum(comb(n,i)*a**i*(b-a)**(n-i) for i in range(k))
    return 1-F(p,b**n)


def witness():
    p=F(472542,1000000)
    q=G*p/(1+(G-1)*p)
    assert q*(1-p)*9==11*p*(1-q)
    s,v=tail(614,311,p),tail(614,311,q)
    assert s<F(1,20) and v>F(4,5)
    return dict(n=614,cut=311,p=str(p),q=str(q),size=float(s),power=float(v))
