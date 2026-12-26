"""Independent finite certificates for selected missing binary response labels.
Recheck of the OpenResearch ZCHOICE1 proposal. No empirical rows.
"""
from itertools import accumulate
from math import comb
import json


def bounds(z, d, scale=10**10):
    return [scale*z//d, (scale*z+d-1)//d]


def impossible(n=677):
    """Sum a submass of min(bot P1,top P0) for the likelihood-ratio bound.
    Use counts of audited and unopened outcomes, then a binary search over
    visible matches, with exact integer cross-products throughout.
    """
    if n==677:
        law0,law1=(906,894,47,53,100),(988,812,56,44,100)
        top,bot=11,4
        sy,sx,ay,ax=39,101,9,64
    elif n==800:
        law0,law1=(1824,1776,44,56,300),(1964,1636,59,41,300)
        top,bot=68,25
        sy,sx,ay,ax=39,119,3,49
    else:
        raise ValueError("A separate pair is required")
    D=sum(law0)
    assert sum(law1)==D and law0[4]==law1[4]
    for i,(a,b,c,d,e) in enumerate((law0,law1)):
        assert a+b==9*D//10 and c+d+e==D//10 and a+(2 if n==677 else 4)*c==(10+i)*D//20
    common=0
    included=0
    for v in range(n-sx,n-sy+1):
        # Counts for v initial readings. The coefficients cancel from the LR.
        x=[law0[0]**i*law0[1]**(v-i) for i in range(v+1)]
        y=[law1[0]**i*law1[1]**(v-i) for i in range(v+1)]
        a=list(accumulate((comb(v,i)*x[i] for i in range(v+1)),initial=0))
        b=list(accumulate((comb(v,i)*y[i] for i in range(v+1)),initial=0))
        assert a[-1]==b[-1]==(9*D//10)**v
        assert all(x[i]*y[i+1]>y[i]*x[i+1] for i in range(v))
        for j in range(ay,min(n-v,ax)+1):
            u=n-v-j
            common_factor=comb(n,v)*comb(n-v,j)*law0[4]**u
            mass=0
            for plus in range(j+1):
                x0=top*law0[2]**plus*law0[3]**(j-plus)
                x1=bot*law1[2]**plus*law1[3]**(j-plus)
                left,right=-1,v+1
                while right-left>1:
                    i=(left+right)//2
                    if x1*y[i]<=x0*x[i]:
                        left=i
                    else:
                        right=i
                assert left<0 or x1*y[left]<=x0*x[left]
                assert right>v or x1*y[right]>x0*x[right]
                mass+=comb(j,plus)*(x1*b[right]+x0*(a[-1]-a[right]))
            common+=common_factor*mass
            included+=common_factor*((law0[2]+law0[3])**j)*a[-1]
    total=D**n
    # power <= 1 + top/(20 bot) - (sum min(bot P1,top P0))/bot.
    numer=(20*bot+top)*total-20*common
    assert 0<included<=total and numer < 16*bot*total
    return {"n":n,"upper":bounds(numer,20*bot*total),"mass_counted":bounds(included,total)}


def times(vec,coef):
    # Multiplication by a cubic polynomial without division.
    vals=[0]*(len(vec)+3)
    for k,c in enumerate(coef):
        for i,v in enumerate(vec):
            vals[i+k]+=v*c
    return vals


def meet(a,b,k):
    """Coefficient of x^k in the product of two count distributions."""
    lo=max(0,k-len(b)+1)
    hi=min(k+1,len(a))
    return sum(a[i]*b[k-i] for i in range(lo,hi))


def endpoint(q20, n=678):
    """Plain convolutions of independent partial sums, with one mark removed
    to compute each audit-count contribution to the boundary. No exact division.
    """
    assert q20 in (10,11)
    # Under h=0 the score ranges from -2..1, under h=.1 from -1..2.
    first=(1,18-q20,1,q20)
    last=(20-q20,1,q20-2,1)
    polys=[[1]]
    for _ in range(n):
        polys.append(times(polys[-1],last))
    M=10**6
    denom=20**n
    # Each extreme law gives probability 1/20 of an adjudicated mark.
    # Bound the distortion from clipping the boundary randomization.
    pad=0
    for j in range(n+1):
        a=1077864-15275*j
        b=1077864-14245*j
        pad+=comb(n,j)*19**(n-j)*max(0,-a,b-M)
    vals=[]
    f=[1]
    for i in range(n+1):
        # i windows at h=0, n-i windows at h=.1.
        j=n-i
        g=polys[j]
        target=45+2*i+j
        assert sum(f)*sum(g)==denom
        # Sum of cdf coefficients through target uses a prefix sum on g.
        cum=list(accumulate(g))
        miss=sum(v*cum[min(target-k,len(g)-1)] for k,v in enumerate(f) if k<=target)
        at=meet(f,g,target)
        plus=j*meet(f,polys[j-1],target-3) if j else 0
        minus=i*meet(prev,g,target) if i else 0
        assert 0<=plus+minus<=n*at and at<=miss<=denom
        vals.append(M*(denom-miss)+1077864*at-15275*plus-14245*minus)
        prev=f
        f=times(f,first)
    bound=max(vals)+pad if q20==10 else min(vals)-pad
    assert len(vals)==n+1
    if q20==10:
        assert 20*bound < M*denom
    else:
        assert 5*bound > 4*M*denom
    return {"q20":q20,"n":n,"laws":len(vals),"clip_error":bounds(pad,M*denom),
            "extreme":bounds(bound,M*denom),"max_h0_count":vals.index(max(vals)),
            "min_h0_count":vals.index(min(vals))}


def solve(case):
    if case==0:
        return impossible()
    return endpoint(case)


if __name__=="__main__":
    print(json.dumps([solve(c) for c in (0,10,11)],sort_keys=True))
