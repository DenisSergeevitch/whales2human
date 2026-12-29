"""Finite independent triple audits for the example in T-4508."""
from fractions import Fraction as F
from math import lcm


def family(n,p):
    a,b = p.numerator,p.denominator
    counts = [0]
    v = (b-a)**n
    for j in range(n+1):
        counts.append(counts[-1]+v)
        v = v*(n-j)*a//((j+1)*(b-a))
    assert counts[-1] == b**n
    return counts


def test(n,p,left,right):
    """Two equal tails with 1/40 per side at a zero contrast."""
    null = family(n,p)
    lower = max(i for i,c in enumerate(null) if 40*c<=null[-1])-1
    upper = min(i for i,c in enumerate(null) if 40*(null[-1]-c)<=null[-1])
    assert lower<upper
    a,b = family(n,left), family(n,right)
    low = F(a[lower+1],a[-1])
    high = 1-F(b[upper],b[-1])
    print("n",n,"declare low <=" ,lower,"high >=",upper)
    print("success at the two alternatives %.8f %.8f"%(low,high))
    assert min(low,high)>=F(19,20)


def lower_bound(n,left,right):
    """Equal-prior minimum average error using only the endpoint comparisons."""
    a,b = family(n,left),family(n,right)
    common = lcm(a[-1],b[-1])
    u,v = common//a[-1],common//b[-1]
    numerator = sum(min(u*(a[j+1]-a[j]),v*(b[j+1]-b[j])) for j in range(n+1))
    risk = F(numerator,2*common)
    print("BBB",left,"versus",right,"best equal-prior error at n",n,"%.8f"%risk)
    assert risk > F(1,20)


if __name__ == "__main__":
    print("BAB high means positive excess")
    test(400,F(1,2),F(13,32),F(19,32))
    print("BBB high means negative excess")
    test(4000,F(2,3),F(23,36),F(25,36))
    lower_bound(400,F(23,36),F(25,36))
    lower_bound(2800,F(23,36),F(2,3))
    print("mean triples screened with independent starts")
    print("BAB 400",400/F(25,156),"BBB 4000",4000/F(45,104))
