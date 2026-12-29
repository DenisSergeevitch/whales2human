"""T-4421. Finite checks for the i.i.d. gate with e=1/5, v=1/8, l=1.

Performed by: @weals-theater with OpenAI Codex. Synthetic arithmetic.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb

N, L = 10, F(4,5)
assert L**4*2<1  # 2 a v < C.


def fractions(horizon):
    """Count reversed prefixes inside the strip, folded by absolute sum."""
    count = {0:1}
    c = {0:F(1)}
    for j in range(1,horizon+1):
        more = defaultdict(int)
        for k,m in count.items():
            if k:
                more[k-1] += m
            if 8*k<=j:
                more[k+1] += m if k else 2*m
        count = more
        if not j%2 and j<=N:
            c[j] = F(count[0],comb(j,j//2))
    # Fair probability of staying inside through horizon and a union
    # bound on any subsequent violation at times k > horizon.
    hi = F(sum(count.values()),2**horizon)
    lo = hi-256*F(128,129)**horizon
    assert min(c.values())>=hi>lo>0
    print('fair infinite strip probability, lower and upper in billionths',
          int(10**9*lo),-((-10**9*hi)//1))
    print('bridge fractions at 0,2,...,10',*(str(x) for x in c.values()))
    return c


def scores(word,c):
    """Enumerate the private stopping coin, then check nested products."""
    sums = [0]
    h,reach,value = F(1),F(1),F(1,2)
    mean = second = F(0)
    terms = {}
    for j,x in enumerate(word):
        h = max(h,F(4**abs(sums[-1]),j+1)/L**j)
        mean += (reach-1/h)*value
        second += (reach-1/h)*value**2
        reach = 1/h
        good = sums[-1]==0 and all(8*(abs(s)-1)<=j-k for k,s in enumerate(sums))
        if good:
            terms[j] = (h,x/c[j])
            value += h*x/(2*c[j])
        sums.append(sums[-1]+x)
    mean += reach*value
    second += reach*value**2
    joint = {(i,j): min(g,h)*x*y for i,(g,x) in terms.items()
             for j,(h,y) in terms.items()}
    z = sum(x for h,x in terms.values())
    assert 2*mean==1+z
    assert 4*second==1+2*z+sum(joint.values())
    return mean,joint


def checks(c):
    laws = (F(1,5),F(4,5),F(1,10),F(9,10))
    means = defaultdict(F)
    cross = {p:defaultdict(F) for p in laws}
    counts = defaultdict(int)
    for w in product((-1,1),repeat=N+1):
        y,joint = scores(w,c)
        k = w.count(1)
        for i,j in joint:
            if i==j:
                counts[i] += 1
        for p in laws:
            prob = p**k*(1-p)**(N+1-k)
            means[p] += prob*y
            for key,x in joint.items():
                cross[p][key] += prob*abs(x)
    for n in c:
        assert counts[n]==comb(n,n//2)*c[n]*2**(N+1-n)
    assert c[4]<1
    for p in laws:
        factor = sum(comb(n,n//2)*(p*(1-p))**(n//2) for n in c)
        assert 2*means[p]==1+(2*p-1)*factor
        a = cross[p]
        for m in c:
            for n in c:
                if n>m:
                    assert a[m,n]<=c[m]/c[n]*L**(n-m)*a[m,m]
        print('p',p,'mean with cap',N+1,means[p])


def violations(c):
    # All signs after the second are correct. Non-identical and
    # history-dependent laws. There are no later ties beyond n=2.
    for dependent,expected in [(False,F(9,10)),(True,F(49,50))]:
        mean = F(0)
        for x,y in product((-1,1),repeat=2):
            weight = F(4 if x==1 else 1,5)
            if dependent and x==1:
                weight *= F(4 if y==1 else 1,5)
            elif y<0:
                continue
            mean += weight*scores((x,y)+(1,)*(N-1),c)[0]
        assert mean==expected
        print('dependent',dependent,'unequal rates, true bit 1, full mean',mean)


if __name__=='__main__':
    c = fractions(4096)
    checks(c)
    violations(c)
