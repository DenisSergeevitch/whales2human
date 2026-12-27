"""Exact randomized binomial likelihood-ratio benchmark. No input labels."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb


@lru_cache(maxsize=None)
def best(n, shift=F(1,20), alpha=F(1,20)):
    """Fractions for the rejection boundary, its randomization and power."""
    p = F(1,2)+shift
    assert isinstance(shift,F) and isinstance(alpha,F) and n >= 0
    assert F(1,2) <= p < 1 and 0 < alpha < 1
    num, den = p.numerator, p.denominator
    budget = alpha * (1 << n)
    # Descend from n correct predictions to the randomization bit.
    mass = 1
    successes = num**n
    tail = 0
    for k in range(n,-1,-1):
        if budget <= mass:
            rho = budget/mass
            return k, rho, (tail + budget*successes)/den**n
        budget -= mass
        tail += mass*successes
        mass = mass*k//(n-k+1)
        successes = successes//num*(den-num)
    raise AssertionError("No critical boundary")


def first(shift=F(1,20), target=F(4,5)):
    """Power cannot fall when another independent observation may be ignored."""
    assert 0 < shift < F(1,2) and F(1,20) < target < 1
    a,b = 0,1
    while best(b,shift)[2] < target:
        a,b = b,2*b
    while b-a>1:
        m=(a+b)//2
        if best(m,shift)[2] >= target:
            b=m
        else:
            a=m
    assert best(a,shift)[2] < target <= best(b,shift)[2]
    return b


def bracket(z, scale=10**10):
    return [int(z*scale//1), -int(-z*scale//1)]


def pack(n,d):
    k,r,v = best(n,d)
    return dict(n=n,cut=k,tie=float(r),power=float(v),pow_1e10=bracket(v))


def report(rows):
    ns={v[t][m]for v in rows.values()for t in ('total','without_largest')
        for m in ('windows','responding','oracle')}
    out={}
    for d in (F(1,40),F(1,20),F(1,10)):
        n=first(d)
        out[str(d)]=dict(first=n,adjacent=[pack(n-1,d),pack(n,d)],
                         counts=[pack(r,d) for r in sorted(ns)])
    return out
