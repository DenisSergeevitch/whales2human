"""Directional information guarantees for T-4437. No external inputs."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from math import comb

getcontext().prec = 50
P,Q = F(3,4),F(11,12)


def kl(p,q):
    def term(a,b):
        r = a/b
        return D(a.numerator)* (D(r.numerator)/r.denominator).ln()/a.denominator
    return term(p,q)+term(1-p,1-q)


def info(fpos,fneg,costs):
    # The least and greatest positive probabilities at either prevalence.
    pairs = [(p*(1-fneg), p+(1-p)*fpos) for p in (P,Q)]
    u,l = pairs[0][1],pairs[1][0]
    if u>=l:
        return (D(0),D(0))
    for numerator,denominator,side in ((u,l,0),(l,u,1)):
        a,b = numerator/denominator,(1-numerator)/(1-denominator)
        # Exact expectation of exp(score) under either endpoint of the null.
        assert max(t*a+(1-t)*b for t in pairs[1-side])==1
        # The worst true mean score uses the endpoint facing the null.
        assert (a>b)==(numerator>denominator)
        assert numerator==(min if a>b else max)(pairs[side])
    return tuple(kl(x,y)*c.denominator/c.numerator
                 for x,y,c in ((u,l,costs[0]),(l,u,costs[1])))


def threshold(n,k):
    def tail(t):
        return F(sum(comb(n,j)*4**(n-j) for j in range(t,n+1)),5**n)
    return info(tail(k),tail(n+1-k),(F(n),F(n)))


def boundary(m,l):
    # Signed count toward truth. Upper envelope for mean time to either exit.
    x = F(4**m-1,4**(m+l)-1)
    v = [F(0)]*(m+l+1)
    for k in range(m+l-1,0,-1):
        v[k] = v[k+1]+F(5,3)-F(2,3)*F(1,4)**(k-1)
    assert all(v[i]==1+max(v[i+1],(4*v[i+1]+v[i-1])/5) for i in range(1,m+l))
    # Independent ceiling hitting probability from l in [0,l+m].
    z = [F(4**(m+l-i)-1,4**(m+l)-1) for i in range(m+l+1)]
    assert z[0]==1 and z[-1]==0 and z[l]==x
    assert all(z[i]==(4*z[i+1]+z[i-1])/5 for i in range(1,m+l))
    return x,v[l]


if __name__ == "__main__":
    print("rates in nats per answer, lower bounds from binary summaries")
    print("n   best cut low, rate        best cut high, rate")
    for n in range(1,16):
        cuts = [threshold(n,k) for k in range(1,n+1)]
        choices = [max((s[i],-k) for k,s in enumerate(cuts,1)) for i in (0,1)]
        print(f"{n:2}",*(f"{-k:3} {v:.10f}" for v,k in choices))
    fn,c1 = boundary(2,4)
    fp,c0 = boundary(4,2)
    costs = [p*c1+(1-p)*c0 for p in (P,Q)]
    print("false positive, false negative and work per window",fp,fn,*costs)
    seq = info(fp,fn,costs)
    print("sequential bounds",*(f"{x:.12f}" for x in seq))
    print("work per log unit at most",*(f"{1/x:.9f}" for x in seq))
    print("perfect reviews",*(f"{kl(x,y):.12f}" for x,y in [(P,Q),(Q,P)]))
    assert Q*(1-F(2,11))==P and F(2,11)<=F(1,5)
