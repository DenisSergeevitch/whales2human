"""Two exact certificates for the cap on differential correlations.

Usage: python -I certify.py RETAGGED PAIRS
The search uses high-precision decimals, all acceptance checks use fractions.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import compare


X = ((1,0),(3,1),(1,3),(0,1))
I = range(4)
SCALE = 10**16
GRID = 10**8


def as_dec(x):
    return D(x.numerator)/D(x.denominator)


def form(a,c):
    return [[a*i*j+c*k*l-i*l-k*j for j,l in X] for i,k in X]


def sign(x):
    return int(x>0)-int(x<0)


def positive(m):
    """LDL with exact pivots. A strict certificate suffices here."""
    work = [row.copy() for row in m]
    for j in I:
        if work[j][j] <= 0:
            return False
        for i in range(j+1,4):
            q = work[i][j]/work[j][j]
            for k in range(j+1,4):
                work[i][k] -= q*work[j][k]
    return True


def wedge(v,w,r):
    # All four diagonal elements of X' H X must be positive.
    lo,hi = Q(0),2*r/v
    for slope,base in ((9*w-v,2*r-6*w),(w-9*v,18*r-6*w)):
        if slope > 0:
            lo = max(lo,-base/slope)
        elif slope < 0:
            hi = min(hi,-base/slope)
        else:
            assert base>0
    assert lo < hi
    return lo,hi


def search(v,w,r):
    """Give the independent verifier short rational inputs."""
    lo,hi = map(as_dec,wedge(v,w,r))
    v,w,r = map(as_dec,(v,w,r))

    def cost(a):
        c = (2*r-v*a)/w
        diag = (a,9*a-6+c,a-6+9*c,c)
        return (1-a*c)*sum(D((X[i][0]*X[j][1]-X[i][1]*X[j][0])**2)/(diag[i]*diag[j])
                          for i,j in combinations(I,2))

    # Optimality of the scalar search is never needed for the certificate.
    for _ in range(140):
        x,y = (2*lo+hi)/3,(lo+2*hi)/3
        if cost(x) < cost(y):
            hi = y
        else:
            lo = x
    a = (lo+hi)/2
    rho = 1/(1+(4+cost(a)).sqrt())
    g = form(a,(2*r-v*a)/w)
    s = [D(1)]*4
    for _ in range(600):
        z = [sum(abs(g[i][j])*s[j] for j in I)/g[i][i] for i in I]
        s = [x/max(z) for x in z]
    return [int((x*SCALE).to_integral_value()) for x in (a,rho,*s)]


def project(cov, p, q):
    return sum(X[i][p]*cov[i][j]*X[j][q] for i in I for j in I)


def verify(v,w,r,ints):
    a,rho,*s = [Q(t,SCALE) for t in ints]
    low = Q(int(rho*GRID)-1,GRID)
    high = Q(int(rho*GRID)+2,GRID)
    c = (2*r-v*a)/w
    g = form(a,c)
    dual = [[g[i][i] if j==i else -low*abs(g[i][j]) for j in I] for i in I]
    assert v*a+w*c == 2*r and positive(dual)

    mat = [[s[i]*s[j]*(1 if i==j else -rho*sign(g[i][j])) for j in I] for i in I]
    scale = (v+w)/(project(mat,0,0)+project(mat,1,1))
    mat = [[z*scale for z in row] for row in mat]
    mat[0][0] += v-project(mat,0,0)
    mat[3][3] += w-project(mat,1,1)
    mat[0][3] += r-project(mat,0,1)
    mat[3][0] = mat[0][3]
    assert (project(mat,0,0),project(mat,1,1),project(mat,0,1)) == (v,w,r)
    assert positive(mat)
    assert all(mat[i][j]**2 <= high**2*mat[i][i]*mat[j][j] for i,j in combinations(I,2))
    assert 0<low<high and high-low <= Q(1,10**6)
    return low,high


def zero(v,w,r):
    # Central mass fixed at zero. Construct an independent fit explicitly.
    b = min(r/3,(v-r/3)/8)
    d = r/3-b
    a,f = v-9*b-d,w-b-9*d
    assert min(a,b,d,f) >= 0 and 3*(b+d) == r


def run(table):
    m = [compare.covariance(rows) for rows in table]
    return m + [compare.average(m,weights) for weights in ((0,1,1),(2,1,1))]


def main():
    source, pairs = map(Path,sys.argv[1:])
    records = compare.read(source,compare.SOURCE)
    keys = [compare.match(records,d) for d in compare.DATES]
    links = {frozenset((int(row['line']),int(row['other_line'])))
             for row in compare.read(pairs,compare.LINKS).values() if row['table']=='S19A'}
    panels,_ = compare.select(records,keys,links,5)
    print('selection,slot,bound_lo,bound_hi,a,rho,s0,s1,s3,s4')
    for key in ('primary','intersection'):
        for index,m in enumerate(run(panels[key]),1):
            values = compare.vw(m)
            if max(compare.limits(m)[0]) == 0:
                zero(*values)
                print(key,index,0,0,*([0]*6),sep=',')
                continue
            with localcontext() as ctx:
                ctx.prec = 70
                params = search(*values)
            lo,hi = verify(*values,params)
            print(key,index,int(lo*GRID),int(hi*GRID),*params,sep=',')


if __name__ == '__main__':
    main()
