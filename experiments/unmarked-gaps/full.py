"""Verify the full registration collision by coefficient-by-coefficient renewal."""
from fractions import Fraction as R
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import analyze, matrix, multiply


def eig(plus,minus):
    return matrix(lambda i,j:(plus+(minus if i==j else -minus))/2)


def total(ms):
    parts = list(ms)
    return matrix(lambda i,j:sum(m[i][j] for m in parts))


def scale(m,x):
    return matrix(lambda i,j:x*m[i][j])


def detect(m):
    return matrix(lambda i,j:m[i][j]*R(1,2+j))


def remaining(p,d):
    return matrix(lambda i,j:p[i][j]-d[i][j])


def renewal(f,d):
    out = {}
    for n in range(1,len(f)+1):
        steps = [multiply(f[t],out[n-t]) for t in range(1,n)]
        out[n] = total([d[n]]+steps)
    return out


def main():
    u = eig(R(1),R(1,5))
    a = eig(R(0),R(-1,2))
    p = total((u,a))
    d = detect(u)
    f = remaining(p,d)
    q = eig(R(1),R(2,15))
    qd = detect(q)
    qf = remaining(q,qd)
    assert all(v>0 for row in f+d+qf+qd for v in row)

    f1,d1,f2,d2,v = {},{},{},{},{}
    for n in range(1,13):
        # Coefficients of V=h U+h A V by recursion, checked against
        # the two geometric series in the constant and sign directions.
        h = R(1,2**n)
        first = scale(u,h)
        v[n] = total([first]+[scale(multiply(a,v[n-t]),R(1,2**t)) for t in range(1,n)])
        assert v[n]==eig(h,R(1,10*4**(n-1)))
        assert all(w>0 for row in v[n] for w in row)
        f1[n],d1[n] = scale(f,h),scale(d,h)
        d2[n] = detect(v[n])
        f2[n] = remaining(v[n],d2[n])
    assert renewal(f1,d1)==renewal(f2,d2)
    print('all four joint coefficients agree for each reported time 1 through 12')

    weighted = eig(R(2),R(8,45))
    gaps = matrix(lambda i,j:weighted[i][j]/q[i][j])
    assert gaps[0][0]==R(98,51) and gaps[1][0]==R(82,39)
    first = analyze(f,d,matrix(lambda i,j:2))
    other = analyze(qf,qd,gaps)
    assert first[1:]==other[1:] and first[0]==R(-3,10) and other[0]==R(2,15)
    _,rho,mu,k,mom,chi,gx = first
    assert rho==R(5,12) and mu==2 and all(mom) and gx!=0
    assert 1-rho*chi==first[0]
    print('true lambda',first[0],other[0],'rho',rho,'mu',mu,'k',k,'gX',gx)
    print('m c2 c3 t',*mom,'chi',chi,'common-mean reading',1-rho*chi)


if __name__=='__main__':
    main()
