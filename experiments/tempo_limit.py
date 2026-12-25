"""An integer certificate for a capped sequence of binary pairs.

CPython 3.13, standard library. See tempo-rounding.md for the argument.
Both public margins stay fixed at each history under the two laws.
"""
from fractions import Fraction as F
from math import ceil, comb
import json
import sys

U = 1 << 38
W = 1 << 26


def geometry(m):
    # Choose the least dyadic r on this mesh with r**m >= 3.
    d = 1 << 42
    lo, hi = d, 2*d
    target = 3*d**m
    while hi>lo+1:
        x = (lo+hi)//2
        if x**m>=target:
            hi = x
        else:
            lo = x
    assert (hi-1)**m<target<=hi**m
    r = F(hi,d)
    w = [0]+[int(W/(r**i-1)) for i in range(1,m+1)]
    inv = [int(U/r**i) for i in range(m+1)]
    return r,w,inv


def pairs(cost,m):
    # Minimize over lengths in 1..m. The other pair needs at least 2.
    out = [None,None]
    for s in range(2,m+3):
        value = None
        for i in range(max(1,s-m),s//2+1):
            v = cost[i]+cost[s-i]
            if value is None or v<value:
                value,k = v,i
        out.append((value,k))
    return out


def convolution(upper,lower,w,m,value):
    def part(y,offset):
        items = [0]
        for i in range(1,m+1):
            v = y[i]-value
            items.append(v*(w[i]+offset+(v<0)))
        return pairs(items,m)
    return part(upper,0),part(lower,W)


def deficit(p,n,m):
    # Include totals smaller than m, then four possible excess totals.
    a = k = 0
    best = n[2][0]
    for i in range(m-2,1,-1):
        best = min(best,n[m-i][0])
        a = max(a,-p[i][0]-best)
    for d in range(1,5):
        e = -min(p[i][0]+n[m+d-i][0] for i in range(2,m+d-1))
        k = max(k,(e+d-1)//d)
    return a,k


def certificate(up,down,w,r,m):
    # The iteration proposes a useful value. Early exit only weakens the
    # certificate. The last two convolutions verify all length quadruples.
    v = up[0]
    for attempt in range(12):
        p,n = convolution(up,down,w,m,v)
        if attempt==11:
            break
        low,i = min((p[i][0]+n[m-i][0],i) for i in range(2,m-1))
        if low>=0:
            break
        j,h = p[i][1],n[m-i][1]
        mass = 2*W+w[j]+w[i-j]+w[h]+w[m-i-h]+4
        v = max(0,v+low//mass)
    assert 0<=v<=up[0]
    a,k = deficit(p,n,m)
    error = ceil((a+4*k*(r-1))/(14*W))
    return max(0,v-error)


def table(m,steps,extent):
    assert m>=4 and extent>=2
    r,w,inv = geometry(m)
    row = [U]*(extent*m+1)
    for count in range(1,steps+1):
        # Extend lower bounds by symmetry on the left and monotonicity on the right.
        block = ([row[i]*inv[i]//U for i in range(m,0,-1)]+
                 row+[row[-1]]*m)
        new = []
        last = 0
        for j in range(len(row)):
            up = block[m+j:2*m+j+1]
            down = block[j:m+j+1][::-1]
            value = certificate(up,down,w,r,m)
            last = max(last,value)
            assert last<=row[j]
            new.append(last)
        row = new
        # Any j yields an upper bound. Choose by float, verify exactly.
        j = min(range(2*m+1),key=lambda j:float(r)**j/20-row[j]/U)
        bound = 1+r**j/20-F(row[j],U)
        yield count,j,bound


def tail(n,k,p):
    return sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))


def witness():
    p,q = F(107,250),F(1411,2500)
    assert 1<(q*(1-p)/(p*(1-q)))**2<3
    size,power = (tail(82,43,x) for x in (p,q))
    assert size<F(1,20) and power>F(4,5)
    return dict(size_upper=ceil(size*10**10),power_lower=int(power*10**10))


def test():
    # Compare both convolution deficits with every ordered quadruple.
    from itertools import product
    for m in (4,5,8,11):
        r,w,inv = geometry(m)
        upper = [U//2+i*(U//(3*m)) for i in range(m+1)]
        for v in (U//2,U//3):
            lower = [x//2 for x in inv]
            a = k = 0
            for z in product(range(1,m+1),repeat=4):
                d = sum(z)-m
                if d>4:
                    continue
                total = 0
                for j,i in enumerate(z):
                    b = (upper if j<2 else lower)[i]-v
                    total += (w[i]+(j>=2)*W+(b<0))*b
                if d>0:
                    k = max(k,ceil(F(-total,d)))
                else:
                    a = max(a,-total)
            assert deficit(*convolution(upper,lower,w,m,v),m)==(a,k)
    witness()
    print("Integer envelope and binomial checks passed")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:]==["--test"]:
        test()
    else:
        m,extent = map(int,sys.argv[1:])
        print(json.dumps(witness()),flush=True)
        for n,j,b in table(m,82,extent):
            if n in (1,25,34,44,50,54,55,58,62,72,78,79,80,81,82):
                print(json.dumps(dict(n=n,j=j,upper=ceil(b*10**10))),flush=True)
