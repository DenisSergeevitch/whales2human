"""Exact timing-only and mark-assisted checks of transition-sensitive registration.

Run python3 -IB common.py. Only Python's standard library is needed.
"""
from collections import Counter, defaultdict
from fractions import Fraction as R
from itertools import combinations, product


def matrix(f, dim=2):
    return tuple(tuple(R(f(i,j)) for j in range(dim)) for i in range(dim))


def dot(u,v):
    return sum(a*b for a,b in zip(u,v,strict=True))


def multiply(a,b):
    return tuple(tuple(dot(row,col) for col in zip(*b)) for row in a)


def path(w,*ms):
    row = (w,)
    for m in ms:
        row = multiply(row,m)
    return sum(row[0])


def inv(a):
    (u,v),(x,y) = a
    return ((y/(u*y-v*x), -v/(u*y-v*x)), (-x/(u*y-v*x), u/(u*y-v*x)))


def sign(x):
    return (x>0)-(x<0)


def contrast(values, kernel, mean):
    return matrix(lambda i,j:values[i][j]-mean*kernel[i][j], len(kernel))


def infer(k,m,g,h):
    determinant = m*(k*m+h)-g
    if not determinant or not k:
        return None
    return k*(1-k)*m*m/determinant


def clock(m,c2,c3,t):
    if not c2 or not c3:
        return None
    k = c3/c2
    return k,infer(k,m,c2/k,t/c3)


def kernels(a,b,r):
    p = ((1-a,a),(b,1-b))
    d = matrix(lambda i,j:p[i][j]*r[2*i+j])
    return matrix(lambda i,j:p[i][j]-d[i][j]),d


def analyze(f,d,gaps):
    """Direct renewal reward recursion, carrying clock noise through 4 states."""
    p = matrix(lambda i,j:f[i][j]+d[i][j])
    a,b = p[0][1],p[1][0]
    lam = 1-a-b
    pi = (b/(a+b),a/(a+b))
    rho = path(pi,d)
    w = tuple(z/rho for z in multiply((pi,),d)[0])
    mu = path(pi,matrix(lambda i,j:p[i][j]*gaps[i][j]))
    fundamental = inv(matrix(lambda i,j:int(i==j)-f[i][j]))
    q = multiply(fundamental,d)
    k = 1-q[0][1]-q[1][0]
    assert multiply((w,),q)==(w,)
    # A true step contributes its duration to the retained edge ending
    # either immediately or at the first retention after this miss.
    missed = multiply(matrix(lambda i,j:f[i][j]*gaps[i][j]),q)
    direct = matrix(lambda i,j:d[i][j]*gaps[i][j]+missed[i][j])
    weighted = multiply(fundamental,direct)
    assert path(w,weighted)==mu/rho
    # The unselected retained event carries a timestamp offset ±1/4.
    # A retained edge uses the difference of the two offsets.
    u = tuple(w[i//2]/2 for i in range(4))
    transition = matrix(lambda i,j:q[i//2][j//2]/2,4)
    y = matrix(lambda i,j:weighted[i//2][j//2]/2+
               R((j%2)-(i%2),2)*transition[i][j],4)
    mark = matrix(lambda i,j:(2*(j//2)-1)*transition[i][j],4)
    m = path(u,y)
    yc = contrast(y,transition,m)
    xc = contrast(mark,transition,path(u,mark))
    c2 = path(u,yc,transition,yc)
    c3 = path(u,yc,transition,transition,yc)
    t = path(u,yc,transition,yc,transition,yc)
    assert c3==k*c2 and m==mu/rho
    gx = path(u,xc,xc)
    assert gx==4*w[0]*w[1]*k
    marked = None
    if gx:
        # Two marks flanking a different transition, which supplies the gap.
        g = path(u,xc,yc)*path(u,yc,xc)/gx
        h = path(u,xc,yc,xc)/gx
        assert c2==k*g and t==c3*h
        marked = infer(k,m,g,h)
    return lam,rho,mu,k,(m,c2,c3,t),marked,gx


def grid():
    cases = Counter()
    pool = defaultdict(list)
    unit = matrix(lambda i,j:1)
    for values in product([R(1,4),R(1,2),R(3,4)],repeat=6):
        a,b,*r = values
        f,d = kernels(a,b,r)
        lam,rho,mu,k,mom,marked,_ = analyze(f,d,unit)
        cases['laws'] += 1
        if lam*k<0:
            cases['retained sign reversed'] += 1
        if lam==0:
            cases['true tie'] += 1
        if k==0:
            cases['zero retained root'] += 1
        if marked is not None:
            assert 1-rho*marked==lam
            cases['mark recovery'] += 1
        result = clock(*mom)
        if result is None:
            cases['no time reading'] += 1
            continue
        root,chi = result
        assert root==k and chi==marked and 1-rho*chi==lam
        cases['time recovery'] += 1
        if lam*k<0:
            cases['time recovery after reversal'] += 1
        if lam==0:
            cases['time recovery at tie'] += 1
        if lam:
            pool[rho,sign(lam)].append((values,k,mom))
    for name in sorted(cases):
        print(name,cases[name])
    return pool


def mix(pool):
    # Explore equal mixtures within the grid. Same rho and true sign,
    # same mean gap, so centering also commutes with mixing.
    for (rho,sgn), rows in pool.items():
        for (one,k1,m1),(two,k2,m2) in combinations(rows,2):
            assert m1[0]==m2[0]
            avg = tuple((x+y)/2 for x,y in zip(m1,m2))
            fit = clock(*avg)
            if fit is None:
                continue
            k,chi = fit
            if chi is None or not -1<k<1:
                continue
            apparent = 1-rho*chi
            if abs(apparent)<1 and sign(apparent)==-sgn:
                print('mixture, rho',rho,'true sign',sgn)
                print('parameters A',*one,'k',k1)
                print('parameters B',*two,'k',k2)
                print('apparent k and lambda',k,apparent)
                return
    print('no opposite apparent sign in the chosen equal mixtures')


def insert(f,d,u):
    return (matrix(lambda i,j:(1-u[i])*int(i==j)+u[i]*f[i][j]),
            matrix(lambda i,j:u[i]*d[i][j]))


def example(a,u,p):
    # The next skeleton step follows Geom(u_i) true steps. If each
    # duration has success chance p/u_i, their sum is Geom(p).
    f,d = kernels(a,a,(R(1,2),R(3,4))*2)
    f,d = insert(f,d,u)
    assert all(0<e for row in f+d for e in row)
    for r in u:
        assert 0<p<=r<=1
        for z in (R(1,5),R(1,2),R(3,4),R(1)):
            step = z*p/(r-z*(r-p))
            assert r*step/(1-(1-r)*step)==p*z/(1-(1-p)*z)
    lam,rho,mu,k,mom,marked,gx = analyze(f,d,matrix(lambda i,j:u[i]/p))
    got,chi = clock(*mom)
    assert got==k and chi==marked
    print('u',*u,'true lambda',lam,'rho',rho,'mu',mu,'k',k,'gX',gx)
    print('m c2 c3 t',*mom,'chi',chi,'inferred lambda',1-rho*chi)
    return lam,rho,mu,k,mom,gx,chi


def blind():
    for sgn in (-1,1):
        f = matrix(lambda i,j:R(3,8)+R(sgn*(1 if i==j else -1),4))
        d = matrix(lambda i,j:R(1,8))
        lam,rho,mu,k,mom,marked,gx = analyze(f,d,matrix(lambda i,j:1))
        assert rho==R(1,4) and lam==R(sgn,2) and k==gx==0
        assert clock(*mom) is None and marked is None
    print('zero-root collision, true signs opposite, rho 1/4, no reading')


if __name__=='__main__':
    first = example(R(5,8),(R(1),R(1)),R(3,5))
    other = example(R(5,8),(R(3,5),R(3,5)),R(3,5))
    assert first[3:]==other[3:] and first[0]==-other[0]==R(-1,4)
    assert first[3]==R(-3,22)
    first = example(R(3,4),(R(3,5),R(3,5)),R(1,3))
    other = example(R(3,4),(R(1),R(3,7)),R(1,3))
    assert first[1:]==other[1:] and first[0]*other[0]<0
    assert first[0]==1-first[1]*first[-1] and other[0]!=1-other[1]*other[-1]
    blind()
    mix(grid())
