"""Independent check by enumerating stationary endpoint choices."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product

getcontext().prec = 45


def decimal(q):
    return D(q.numerator)/q.denominator


def solve(profile,start,charge,terminal):
    # Express all values in terms of the unknown value at position one.
    def end(x):
        v = [0,x]
        for e in profile:
            v.append((v[-1]-charge-e*v[-2])/(1-e))
        return v
    lo,hi = end(F(0)),end(F(1))
    u = (terminal-lo[-1])/(hi[-1]-lo[-1])
    v = end(u)
    assert v[-1]==terminal
    return v[start]


def branches(truth,yes,lower):
    absolute = 1 if yes else -1
    H = lower+2
    j = absolute+lower if truth else 2-absolute
    out = set()
    for profile in product((F(0),F(1,5)),repeat=H-1):
        right = solve(profile,j,0,1)
        cost = solve(profile,j,1,0)
        out.add((right if truth else 1-right,cost))
    return out


def check(high):
    if high:
        early = F(11,20)
        lower = 6
        w = [1135,1179,414,1197,123]
        p,q = F(11,12),F(3,4)
        scale = F(56783642459,56797000)
        rate = 22580
    else:
        early = F(29,50)
        lower = 4
        w = [878,848,2500,836,4740]
        p,q = F(3,4),F(11,12)
        scale = F(32508831,32500)
        rate = 25918
    laws = []
    for t in (0,1):
        outcomes = set()
        for e,after0,after1 in product((F(0),F(1,5)),branches(t,False,4),branches(t,True,lower)):
            pi = 1-e if t else e
            u,v = after0
            x,y = after1
            keep = pi*(1-early)
            mass = pi*early,(1-pi)*u,(1-pi)*(1-u),keep*x,keep*(1-x)
            assert sum(mass)==1
            cost = 1+(1-pi)*v+keep*y
            outcomes.add((mass,cost))
        laws.append(outcomes)
    def average(mass,items):
        return sum(a*b for a,b in zip(mass,items))
    Z = [decimal(F(z)/scale).ln() for z in w]
    maximum = [max(average(m,w) for m,c in cases) for cases in laws]
    assert (1-q)*maximum[0]+q*maximum[1]==scale
    def margin(k):
        worst = [min(average(map(decimal,m),Z)-decimal(c)*D(k)/10**6
                     for m,c in cases) for cases in laws]
        return (1-decimal(p))*worst[0]+decimal(p)*worst[1]
    assert margin(rate)>0>margin(rate+1)
    print("high" if high else "low","distinct outcomes",*(len(v) for v in laws),
          "rate bracket in millionths",rate,rate+1)


if __name__=="__main__":
    check(False)
    check(True)
