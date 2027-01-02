"""T-4421. Finite tests for weights.md. Synthetic rational arithmetic.

Performed by: @weals-theater with OpenAI Codex.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt

L, R = F(4,5), F(2)
N = 8


def root(x):
    """Lower endpoint of a width-2^-80 square-root enclosure."""
    return F(isqrt((x.numerator<<160)//x.denominator), 1<<80)


def extra(j,mode):
    if mode=='smooth':
        return F(4,(1+j)**2)
    return F(4 if j in (1,N) else 0)


def raw(j,s,common,mode):
    if mode=='arbitrary':
        return 1+F((3+s)**2,5)+j%4
    d = F(9,10)**j
    if common:
        # eta_j equals ((j+1)*d + extra) / sqrt(j+1).
        return ((j+1)*d+extra(j,mode))/L**j
    return (d+extra(j,mode))*R**abs(s)/L**j


def projection(h,outputs,A):
    """Direct projection, conditional on one potential prefix.

    Collapse the unexplored future into the mean required after
    reaching N+1. This is a finite identity check using truth A,
    not an executable stopping rule. Add a private equiprobable
    +/-1/2 on every stopping atom to leave nonzero residual variance.
    """
    prob = [1-1/h[0]]+[1/h[j-1]-1/h[j] for j in range(1,N+1)]
    tail = (A-sum(p*y for p,y in zip(prob,outputs)))*h[N]
    prob.append(1/h[N])
    value = outputs+[tail]
    assert sum(prob)==1 and min(prob)>=0
    assert sum(p*y for p,y in zip(prob,value))==A
    mse = sum(p*((y-A)**2+F(1,4)) for p,y in zip(prob,value))
    coef,projected = [F(0)],F(0)
    for j in range(1,N+1):
        z = [(k>j)*h[j]-(k>=j)*h[j-1] for k in range(N+2)]
        v = h[j]-h[j-1]
        assert sum(p*x for p,x in zip(prob,z))==0
        assert sum(p*x*x for p,x in zip(prob,z))==v
        c = sum(p*x*(y-A) for p,x,y in zip(prob,z,value))
        coef.append(c)
        if v:
            projected += c*c/v
        else:
            assert not c
    assert projected+F(1,4)<=mse
    if h[0]==1:
        assert projected+F(1,4)==mse
    return coef,mse


def test(common,mode):
    p,a,x,inv = [[F(0)]*(N+1) for _ in range(4)]
    M = F(0)
    zeros = 0
    for word in product((-1,1),repeat=N):
        h = [F(3,2) if mode=='arbitrary' else F(1)]
        out,maj = [F(1,2)],[F(1,2)]
        p0,p1 = F(1),F(1)
        s = 0
        for j,y in enumerate(word,1):
            s += y
            p0 *= F(1 if y>0 else 4,5)
            p1 *= F(4 if y>0 else 1,5)
            assert p1==(L/2)**j*R**s and p0==(L/2)**j*R**(-s)
            maj.append(F((s>0)+(s>=0),2))
            out.append(out[-1]+h[-1]*(maj[-1]-maj[-2]))
            if mode=='arbitrary':
                out[-1] = F(j-s,5)
            h.append(max(h[-1],raw(j,s,common,mode)))
            v = h[j]-h[j-1]
            zeros += int(not v)
            H = L**j*R**(-abs(s))*h[j]
            # One fair N-word carries mass 2^-N. Convert the prefix
            # likelihood to its density against the fair law.
            p[j] += (p0+p1)/(h[j]*2**(N-j))
            a[j] += H*v/h[j]/2**N
            x[j] += root(H)/2**N
            inv[j] += (1+R**(-2*abs(s)))/H/2**N
        c0,m0 = projection(h,out,0)
        c1,m1 = projection(h,out,1)
        M += p0*m0+p1*m1
        for j in range(1,N+1):
            assert c1[j]-c0[j]==h[j]-h[j-1]
            if mode!='arbitrary':
                assert c0[j]==-(h[j]-h[j-1])*maj[j]
    assert sum(a)<=2*M
    x[0] = root(h[0])
    eps = F(1,1<<80)
    rho_upper = (root(L/R)+root(L*R))/2+eps
    assert rho_upper<1
    for j in range(1,N+1):
        assert p[j]==L**(2*j)*inv[j]
        assert (x[j]+eps)**2*inv[j]>=1
        assert x[j]<=rho_upper*(x[j-1]+eps)+root(a[j])+eps
        if mode!='arbitrary' and extra(j,mode):
            limit = L**(j if common else 2*j)/extra(j,mode)
            # P_j sums two laws. These gates are sign symmetric.
            assert p[j]<=2*limit
    print('common',common,'gate',mode,'flat increments',zeros,
          'sum lambda^(2j)/P_j in thousandths (floor)',
          int(1000*sum(1/i for i in inv[1:])))


if __name__=='__main__':
    print('potential words per gate',2**N,'depth',N)
    test(False,'arbitrary')
    for common in (False,True):
        for mode in ('sparse','smooth'):
            test(common,mode)
