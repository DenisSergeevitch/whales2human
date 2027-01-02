"""T-4421. Decision between two specified gap probabilities, synthetic laws.

Performed by: @weals-theater with OpenAI Codex. Rational certificates.
"""
from fractions import Fraction as F
from math import comb

P,Q,E = F(3,4),F(11,12),F(1,20)


def tail(n,k,p):
    a,b = p.numerator,p.denominator
    return F(sum(comb(n,j)*a**j*(b-a)**(n-j) for j in range(k,n+1)),b**n)


def floor_test(n):
    for k in reversed(range(n+1)):
        lo,hi = tail(n,k+1,P),tail(n,k+1,Q)
        if tail(n,k,P)>E:
            r = (E-lo)/(tail(n,k,P)-lo)
            power = hi+r*(tail(n,k,Q)-hi)
            assert 0<=r<=1 and (power>=1-E)==(n==51)
            print('perfect bits, n, randomized tie, power in millionths (floor)',
                  n,k,int(power*10**6))
            return
    raise AssertionError


def fixed(k,t):
    # At least t yes votes among k.
    return tail(k,t,F(1,5)),1-tail(k,t,F(4,5)),F(k),F(k)


def cost(m,l):
    # Differences in the expected work up to the correct boundary m.
    d = {-l+1:F(1)}
    for j in range(-l+2,m):
        d[j] = (5+d[j-1])/4
    V = {-l:F(0),m:F(0)}
    for j in reversed(range(-l+1,m)):
        V[j] = V[j+1]+d[j]
    for j in range(-l+1,m):
        assert V[j]==1+max(V[j+1],(4*V[j+1]+V[j-1])/5)
    return V[0]


def race(m,l):
    # Stop at +m or -l. False positive and false negative.
    return (F(4**l-1,4**(m+l)-1), F(4**m-1,4**(m+l)-1),
            cost(l,m),cost(m,l))


def certify(rule,n,k):
    b,a,c0,c1 = rule
    U,L = P+(1-P)*b,Q*(1-a)
    f,g = tail(n,k,U),1-tail(n,k,L)
    assert U<L and max(f,g)<=E
    work = [(1-x)*c0+x*c1 for x in (P,Q)]
    print('n, threshold, max mean votes, errors in millionths (ceiling)',
          n,k,max(work)*n,*(-((-10**6*x)//1) for x in (f,g)))
    return U,L,work


def log_bounds(x):
    # All arguments in [1,20]. Positive atanh series with remainder.
    assert 1<=x<=20
    z = (x-1)/(x+1)
    y = sum(2*z**k/k for k in range(1,201,2))
    return y,y+2*z**201/(201*(1-z*z))


def sequential(U,L,work):
    a,A = log_bounds(L/U)
    b,B = log_bounds((1-U)/(1-L))
    _,h = log_bounds(F(20))
    d0,d1 = (1-U)*b-U*A,L*a-(1-L)*B
    assert min(d0,d1)>0
    windows = [(h+B)/d0,(h+A)/d1]
    assert max(n*w for n,w in zip(windows,work))<167
    for n,w in zip(windows,work):
        print('sequential upper bounds in thousandths (ceiling), windows and votes',
              -((-1000*n)//1),-((-1000*n*w)//1))


if __name__=='__main__':
    floor_test(50)
    floor_test(51)
    certify(fixed(7,4),97,81)
    certify(fixed(6,3),94,80)
    U,L,work = certify(race(2,4),64,55)
    print('race, upper low, lower high, mean work bounds',U,L,*work)
    sequential(U,L,work)
