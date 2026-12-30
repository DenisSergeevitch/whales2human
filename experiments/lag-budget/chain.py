"""T-4549. Small exact matrices for checking the constructions."""
from fractions import Fraction as F


def matrix(n,f):
    return tuple(tuple(f(i,j) for j in range(n)) for i in range(n))


def eye(n):
    return matrix(n,lambda i,j:F(i==j))


def outer(v,w):
    return tuple(tuple(x*y for y in w) for x in v)


def linear(*terms):
    return matrix(len(terms[0][1]),lambda i,j:sum(s*m[i][j] for s,m in terms))


def dot(v,w):
    return sum(x*y for x,y in zip(v,w,strict=True))


def mul(a,*rest):
    for b in rest:
        cols = tuple(zip(*b))
        a = tuple(tuple(dot(row,col) for col in cols) for row in a)
    return a


def mean(v,a):
    return dot(v,(row[i] for i,row in enumerate(a)))


def inverse(a):
    n = len(a)
    rows = [list(x+y) for x,y in zip(a,eye(n))]
    for i in range(n):
        j = next(j for j in range(i,n) if rows[j][i])
        rows[i],rows[j] = rows[j],rows[i]
        rows[i] = [x/rows[i][i] for x in rows[i]]
        for j in range(n):
            if j!=i and rows[j][i]:
                rows[j] = [y-rows[j][i]*x for y,x in zip(rows[j],rows[i])]
    result = tuple(tuple(x[n:]) for x in rows)
    assert mul(a,result)==eye(n)
    return result


def rank(rows):
    basis = {}
    for r in rows:
        v = list(map(F,r))
        for j,row in basis.items():
            if v[j]:
                v = [x-v[j]*y for x,y in zip(v,row)]
        if any(v):
            k = next(i for i,x in enumerate(v) if x)
            basis[k] = [x/v[k] for x in v]
    return len(basis)


def setup(k):
    """One heavy role and rational centered spectral projectors."""
    alpha = (F(1,2),) + (F(1,2*k-2),)*(k-1)
    ones = (F(1),)*k
    unit = eye(k)
    parts = [outer(ones,alpha)]
    for j in range(1,k):
        # Weighted Gram-Schmidt using unnormalized vectors.
        v = list(unit[j])
        for part in parts:
            v = [x-dot(row,v) for x,row in zip(v,part)]
        wt = [x*w for x,w in zip(v,alpha)]
        parts.append(outer(v,[y/dot(v,wt) for y in wt]))
    assert linear(*[(1,x) for x in parts]) == unit
    s = F(99,100)
    r0 = linear((s,unit),(1-s,parts[0]))
    return alpha,parts,r0


def perturb(k,j,drift=0):
    """Cycle on 0,1,j, plus a signed flow which can move true shares."""
    alpha,_,r = setup(k)
    f = [[F(0)]*k for _ in range(k)]
    for a,b in ((0,1),(1,j),(j,0)):
        f[a][b] = F(1)
        f[b][a] = F(-1)
    if drift:
        a,b = r[0][0],r[1][1]
        f[0][0] += a*drift
        f[0][1] += (b-1)*drift
        f[0][2] += (1-a-b)*drift
        f[1][0] += (1-a)*drift
        f[1][1] -= b*drift
        f[1][2] += (a+b-1)*drift
    return matrix(k,lambda i,h:f[i][h]/alpha[i])


def weights(alpha,parts,r):
    pi = mul((alpha,),r)[0]
    rinv = inverse(r)
    d = [mean(pi,mul(rinv,m,r)) for m in parts[1:]]
    assert sum(d)==1-dot(pi,pi)
    return d


def examples(k):
    """Two signs at length three with identical adjacent change rates."""
    alpha,parts,base = setup(k)
    if k==4:
        direction = perturb(k,3)
    elif k==3:
        direction = perturb(k,2,F(1,20))
    else:
        raise ValueError("separate examples for 3 and 4 roles")
    choices = tuple(linear((1,base),(F(sign,7200),direction)) for sign in (-1,1))
    d,e = (weights(alpha,parts,r) for r in choices)
    difference = [u-v for u,v in zip(d,e)]
    middle = [u+v for u,v in zip(d,e)]
    if k==3:
        t = (F(1), -difference[0]/difference[1])
    else:
        t = (F(11,10), 1-difference[0]/(10*difference[1]), F(1))
    assert dot(t,difference)==0
    c = dot(t,middle)/dot([x*x for x in t],middle)
    roots = tuple(1-c*x for x in t)
    w = linear(*zip((1,*roots),parts))
    return alpha,roots,w,choices
