"""Variance maximizer and a separate cost supremum for a review with e=1/5.

Performed by: @weals-theater with OpenAI Codex. Synthetic arithmetic only.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def variance_prefix(q,n):
    """Tilt to fair answers, fold the sign, group by absolute sum and record height."""
    a,b = q.numerator,q.denominator
    # A height at time t and absolute sum k is (a/b)^t 2^k.
    # All heights use the common denominator b^n.
    base = [a**t*b**(n-t) for t in range(n+1)]
    frontier = [{base[0]:1}]
    total = 0
    for t in range(1,n+1):
        nxt = [defaultdict(int) for _ in range(t+1)]
        total *= 5
        for k in range((t-1)%2,t,2):
            h = base[t]<<(k+1)
            final = base[n]<<(k+1+n-t)
            for record,count in frontier[k].items():
                if k:
                    if record<final//4:
                        nxt[k-1][record] += count
                else:
                    count *= 2
                if h>record:
                    # Negative records take half the folded contribution.
                    total += (count*(h-record))<<(t-k-1)
                if record<final:
                    nxt[k+1][max(h,record)] += count
        frontier = nxt
    return F(total,2*(5*b)**n)


def cost_prefix(q,n):
    """Exact optimal adaptive cost through n questions. Terminal continuation has zero value."""
    a,b = q.numerator,q.denominator
    base = [a**t*b**(n-t) for t in range(n+1)]
    scale = (2*a)**n
    @lru_cache(None)
    def value(t,s,record):
        if t==n:
            return 0
        own = scale*base[0]//record
        assert own*record==scale*base[0]
        right = value(t+1,s+1,max(record,base[t+1]<<abs(s+1)))
        wrong = value(t+1,s-1,max(record,base[t+1]<<abs(s-1)))
        return 5**(n-t)*own+5*right+max(0,wrong-right)
    out = F(value(0,0,base[0]),scale*5**n)
    value.cache_clear()
    return out


def checks(q,n=10):
    values = {}
    work = {}
    average = F(0)
    flips = 0
    for answers in product((-1,1),repeat=n):
        s,weight,prev,cost = 0,F(1),F(1),F(0)
        work[answers] = 0
        for t,x in enumerate(answers,1):
            work[answers] += 1/prev
            s += x
            weight *= F(4 if x>0 else 1,5)
            h = max(prev,q**t*2**abs(s))
            if s<0:
                cost += h-prev
            if s==0:
                assert h==prev
            prev = h
        values[answers] = cost
        average += weight*cost
    for path,cost in values.items():
        for i,x in enumerate(path):
            if x<0:
                assert cost>=values[path[:i]+(1,)+path[i+1:]]
                flips += 1
    assert average==variance_prefix(q,n)
    # Collapse the complete answer tree by choosing the larger expected
    # work at each prefix, allowing endpoints 0 or 1/5 for its error.
    for t in reversed(range(n)):
        for w in product((-1,1),repeat=t):
            right,wrong = work[w+(1,)],work[w+(-1,)]
            work[w] = max(right,(4*right+wrong)/5)
    assert work[()]==cost_prefix(q,n)
    print('depth, paths and one-coordinate flips',n,len(values),flips)


def enclose(lo,hi):
    return int(10**6*lo),-((-10**6*hi)//1)


def report(q,n):
    z = F(4,5)*q
    rho = F(4,5)/q
    checks(q)
    last = variance_prefix(q,64)
    print('q',q,'variance through 64 in millionths',*enclose(last,last))
    v = variance_prefix(q,n)
    rem = (2*q-1)*z**n/(5*(1-z))
    c = cost_prefix(q,48)
    c_rem = rho**48/(1-rho)
    print('worst variance in millionths, depth',n,*enclose(v,v+rem))
    print('worst cost in millionths, depth 48',*enclose(c,c+c_rem))
    assert rem<F(1,1000)
    # Check the sharper analytic upper bound without square-root rounding.
    t = 10*(v+rem)/(2*q-1)-1/(1-z)
    assert t<=0 or t*t*(1-z*z)<1


if __name__ == '__main__':
    report(F(9,8),180)
    report(F(6,5),390)
