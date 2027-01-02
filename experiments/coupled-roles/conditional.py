"""Paired signs under the two toy mechanisms of PR 4030. No simulation."""
from fractions import Fraction as R
from math import comb

def cutoff(n):
    k, term, s = n, 1, 0
    while k>=0 and 20*(s+term) <= 2**n:
        s+=term
        term=term*k//(n-k+1)
        k-=1
    assert 20*s<=2**n<20*(s+term)
    return k+1,R(s,2**n)

def power(n,k,p):
    a,b=p.numerator,p.denominator-p.numerator
    term=comb(n,k)*a**k*b**(n-k)
    s=term
    for j in range(k,n):
        term,z=divmod(term*a*(n-j),(j+1)*b)
        assert not z
        s+=term
    assert term==a**n
    return R(s,(a+b)**n)

def check(n,k,p):
    # Independent evaluation by summing ratios about the mode.
    v=float(p)
    mode=int((n+1)*v)
    terms=[1.]*(n+1)
    for i in range(mode,0,-1):terms[i-1]=terms[i]*(1-v)*i/v/(n-i+1)
    for i in range(mode,n):terms[i+1]=terms[i]*v*(n-i)/(1-v)/(i+1)
    return sum(terms[k:])/sum(terms)

def rates():
    q=R(13,25)
    r0,r1=R(4,5),R(9,10)
    # P(next reported mark is 1 | current reported mark is x)
    a=1-(1-q)*(1-r0)
    d=1-(1-q)*(1-r1)
    det=a*d-q**2*(1-r0)*(1-r1)
    h0=(d*q*r1+q*(1-r1)*(1-q)*r1)/det
    h1=(a*(1-q)*r1+q*(1-r0)*q*r1)/det
    assert h0==(1-q)*(1-r0)*h0+q*(r1+(1-r1)*h1)
    assert h1==q*(1-r0)*h0+(1-q)*(r1+(1-r1)*h1)
    yield 'retained',h0,h1
    yield 'adjacent',q*r1/((1-q)*r0+q*r1),(1-q)*r1/(q*r0+(1-q)*r1)

def run():
    for label,a,b in rates():
        discord=a*(1-b)+(1-a)*b
        p=a*(1-b)/discord
        print(label,"a b d theta:",a,b,discord,p)
        print("delta = %.6f discord = %.6f theta = %.6f"%(a-b,discord,p))
        wins=[]
        for n in (128,256,512,1024,2048,4096):
            k,err=cutoff(n)
            value=power(n,k,p)
            assert abs(float(err)-check(n,k,R(1,2)))<1e-12
            assert abs(float(value)-check(n,k,p))<1e-12
            if value>=R(4,5):wins.append(n)
            print(n,k,"%.7f %.7f"%(err,value))
        print("first tested success",wins[0] if wins else "none")
        if wins:
            pairs=wins[0]/discord
            print("expected matched pairs %.2f and eligible role checks %.2f"%(pairs,pairs*R(400,19)))
if __name__=="__main__":run()
