"""A two-sided power certificate for freely chosen adaptive binary laws."""
from fractions import Fraction as F
from pathlib import Path
import subprocess

from adaptive import Q
from power import bracket

A = 1 << 50


def grid(k, radius=66, odds=F(11,9)):
    """Enclose the geometric step by adjacent multiples of 1/A.
    Radius in whole log-odds steps. r^(-radius*k) = odds^(-radius)."""
    assert k>=2 and 1 < odds <= 2 and odds**radius > 20
    x,y=odds.numerator,odds.denominator
    left,right=A,2*A
    target=x*A**k
    while right>left+1:
        mid=(left+right)//2
        if y*mid**k <= target:
            left=mid
        else:
            right=mid
    assert y*left**k <= target < y*right**k
    m=radius*k
    high=low=A
    near=[(A,A)]
    for _ in range(m):
        low=low*left//A
        high=(high*right+A-1)//A
        near.append((low,high))
    # Weights on the lower threshold, rounded down. Error < 2/Q.
    weights=[]
    for d in range(1,k):
        lo,hi=near[d]
        w=Q*(A*x-y*hi)//(A*(x-y))
        assert 0 <= w <= Q and Q*(A*x-y*lo) <= (w+2)*A*(x-y)
        weights.append(w)
    neg=[(A*A//hi,(A*A+lo-1)//lo) for lo,hi in reversed(near[1:])]
    limits=neg+near
    inputs=[]
    # At node i, the minimum over (t_{i-1},t_i] is at least
    # V_i + alpha*t_{i-1}, since V is decreasing.
    prev=0
    for lo,hi in limits:
        value=max(0,Q-(hi*Q+A-1)//A)
        assert max(0,Q*(A-lo)) <= A*(value+2)
        inputs.append((value,min(20*Q,(hi*Q+A-1)//A),prev))
        prev=min(20*Q,lo*Q//A)
    # The first node also covers all smaller positive thresholds.
    beta=odds**(-radius)
    halo=((1-beta)*Q)//1
    h=F(right-A,A)
    # Convex interpolation on both ends of a sliding chord.
    gap=odds*h*h/(2*(odds-1))
    return weights,inputs,halo,gap,beta


def sandwich(binary, k=384, steps=617, radius=66, odds=F(11,9)):
    w,rows,halo,eps,beta=grid(k,radius,odds)
    spec=f"{radius*k} {k} {steps} 1 {halo}\n"
    spec+=" ".join(map(str,w))+"\n"
    spec+="".join(f"{v} {t} {u}\n" for v,t,u in rows)
    p=subprocess.run([str(Path(binary).resolve())],input=spec,capture_output=True,text=True,
                     check=True,timeout=900)
    out={}
    for line in p.stdout.splitlines():
        n,b,j,a=map(int,line.split())
        # Large thresholds capped at 20 give 1, a trivial upper bound.
        assert a<=b and 0<=a<=20*Q
        high=F(b,20*Q)
        if b!=20*Q:
            ti=F(rows[j+radius*k][1],Q)
            high+=beta*(1+ti)+F(2+3*n,Q)+n*eps
        out[n]=(F(a,20*Q),min(F(1),high),j)
    assert len(out)==steps
    return out


def summary(bounds,counts):
    no=max((n for n,(_,u,_) in bounds.items() if u<F(4,5)),default=0)
    yes=min((n for n,(l,_,_) in bounds.items() if l>=F(4,5)),default=None)
    assert yes is None or no<yes
    selected=(set(counts)|{no,yes}) & bounds.keys()
    return dict(fails_through=no,passes_by=yes,scale=10**10,
                bounds={str(n):[bracket(bounds[n][0])[0],bracket(bounds[n][1])[1]]
                        for n in sorted(selected)})
