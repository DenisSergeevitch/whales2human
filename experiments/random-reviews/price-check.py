"""Independent finite posterior calculation, for validation only."""
from decimal import Decimal as F, getcontext
from fractions import Fraction as R
from itertools import product

getcontext().prec=38
Z = F(0)


def kl(p,q):
    return p*(p/q).ln() + (1-p)*((1-p)/(1-q)).ln()


def check(high, depth):
    c = F("0.02406" if high else "0.02814")
    allowed = ("090 080 140 185 195 200 200","200 200 200 170 050 005 005") if high else (
               "200 005 095 180 200 200 200","200 200 190 170 095 040 015")
    low_fn,high_fp = ([F(a)/1000 for a in s.split()] for s in allowed)
    def f(p,q,t,s):
        if t==depth:
            return max(Z,kl(p,q)-c)
        j=4+max(-4,min(s,2))
        low=(F(".2"),1-low_fn[j])
        big=(high_fp[j],F(".8"))
        (p0,p1),(q0,q1) = (big,low) if high else (low,big)
        pp=(1-p)*p0+p*p1
        qq=(1-q)*q0+q*q1
        ans=kl(pp,qq)-c
        ans+=pp*f(p*p1/pp,q*q1/qq,t+1,s+1)
        ans+=(1-pp)*f(p*(1-p1)/(1-pp),q*(1-q1)/(1-qq),t+1,s-1)
        return max(Z,ans) if t else ans
    p,q=F(11)/12,F(3)/4
    return f(p,q,0,0) if high else f(q,p,0,0)


# Independent exact linear solves using the two inner extremes in precise.md.


def policies(high):
    p=R(11 if high else 9,12)
    def pair(m,l):
        a=R(4**m-1,4**(m+l)-1)
        yield a,R(5,3)*(m-(m+l)*a)
        yield 0,R(5*m,3)-R(8,9)*R(1,4)**(l-1)*(1-R(1,4)**m)
    return [(p*(1-x)+(1-p)*y, p*a+(1-p)*b)
            for (x,a),(y,b) in product(pair(2,4),pair(4,2))]


def solve(policy,high,answers):
    opts=policies(high)
    lo=0 if answers or not high else 1
    hi=0 if answers or high else 1
    values={}
    for _ in range(10):
        reduced={}
        for i,k in policy.items():
            t,c=opts[k]
            d={i:R(1)}
            cost=c if answers else R(0)
            if i+5>=80:
                cost+=t*hi
            else:
                d[i+5]=-t
            if i-29<=-80:
                cost+=(1-t)*lo
            else:
                d[i-29]=t-1
            j=min(d)
            while j<i:
                a=d.pop(j)
                row,rhs=reduced[j]
                cost-=a*rhs
                for l,g in row.items():
                    d[l]=d.get(l,0)-a*g
                j=min(d)
            scale=d.pop(i)
            reduced[i]=({j:v/scale for j,v in d.items()},cost/scale)
        for i in reversed(reduced):
            row,b = reduced[i]
            values[i]=b-sum(v*values[j] for j,v in row.items())
        done=True
        for i in values:
            rhs=[(c if answers else 0)+t*values.get(i+5,hi)+(1-t)*values.get(i-29,lo) for t,c in opts]
            assert values[i]==rhs[policy[i]]
            if values[i]!=max(rhs):
                policy[i]=rhs.index(max(rhs))
                done=False
        if done:return values[0]
    raise RuntimeError


for high in (False,True):
    gain = check(high,14)
    expected = -147129 if high else -28677
    assert expected-1 < gain*10**9 <= expected
    print(high, "root gain rounded up in billionths", expected)
    for answers in (False,True):
        v = solve({i:0 for i in range(-79,80)},high,answers)
        expected = ((49811,111318560),(48821,127876183))[high][answers]
        assert expected-1 < v*10**6 <= expected
        print(high, "answers" if answers else "risk", "in billionths",
              int(v*10**9),int(v*10**9)+1)
