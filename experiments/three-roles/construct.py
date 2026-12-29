"""Exact reversible pairs with the same marked law. Standard library only."""
from fractions import Fraction as F

IX = range(3)
I = tuple(tuple(F(i == j) for j in IX) for i in IX)
PI = (F(1,2), F(1,4), F(1,4))
BASE = (PI,)*3


def lin(*terms):
    return tuple(tuple(sum(a*m[i][j] for a,m in terms) for j in IX) for i in IX)


def mul(u,v):
    return tuple(tuple(sum(u[i][k]*v[k][j] for k in IX) for j in IX) for i in IX)


def inv(m):
    """Solve three systems by rational Gauss-Jordan elimination."""
    block = [list(row+eye) for row,eye in zip(m,I)]
    for k in IX:
        i = next(i for i in range(k,3) if block[i][k])
        block[k],block[i] = block[i],block[k]
        a = block[k][k]
        block[k] = [x/a for x in block[k]]
        for i in IX:
            if i != k:
                a = block[i][k]
                block[i] = [x-a*y for x,y in zip(block[i],block[k])]
    return tuple(tuple(row[3:]) for row in block)


def norm(m):
    return max(sum(map(abs,row)) for row in m)


def minimum(m):
    return min(map(min,m))


def det(m):
    return sum(m[0][i]*(m[1][(i+1)%3]*m[2][(i+2)%3] -
                        m[1][(i+2)%3]*m[2][(i+1)%3]) for i in IX)


def diagonal(m):
    return sum(PI[i]*m[i][i] for i in IX)


H = lin((1,I),(-1,BASE))
S = lin((F(1,2),((0,-1,1),(-2,2,0),(2,0,-2))))
J = lin((F(1,2),((0,1,-1),(-2,0,2),(2,-2,0))))
T = mul(S,J)


def parameters(err,family):
    """A covers all lengths. B holds the true determinant away from zero at n=3."""
    assert 0 < err <= F(1,10)
    t = err/8
    a = (1-2*t*t)/(1+2*t*t)
    b = 2*t/(1+2*t*t)
    s = 1/(1+8*t)
    if family == "A":
        m,n = t/2,F(0)
    else:
        assert family == "B"
        m,n = F(1,15),F(1,15)
    w = lin((1,BASE),(m,S),(n,T))
    return w,m,n,a,b,s


def missing(w,mode):
    if mode == "edge":
        return lin((F(1,10),I),(F(1,20),BASE))
    assert mode in ("none","quarter")
    return lin((F(mode == "quarter",4),w))


def pair(err,family,mode):
    w,m,n,a,b,s = parameters(err,family)
    f = missing(w,mode)
    v = lin((1,w),(-1,f))
    q = mul(inv(lin((1,I),(-1,f))),v)
    assert minimum(q) > 0 and det(q) and mul(BASE,q) == BASE
    assert mul(S,S) == lin((2,H)) and mul(J,J) == lin((-2,H))
    assert mul(T,T) == lin((4,H)) and T == lin((-1,mul(J,S)))

    models = []
    for side in (1,-1):
        r = lin((1,BASE),(s*a,H),(side*s*b,J))
        ri = inv(r)
        p = mul(mul(ri,w),r)
        gap = mul(mul(ri,f),r)
        rates = mul(ri,v)
        marks = tuple(tuple(tuple(rates[i][j]*r[j][k] for k in IX)
                            for i in IX) for j in IX)
        assert p == lin((1,gap),*((1,u) for u in marks))
        assert (minimum(gap) > 0) == (mode != "none") and minimum(gap) >= 0
        assert all(minimum(u)>0 for u in marks)
        for matrix in (q,r,p):
            assert minimum(matrix)>0 and mul(matrix,BASE) == BASE
            assert mul(BASE,matrix) == BASE and det(matrix)
        assert all(PI[i]*p[i][k] == PI[k]*p[k][i] for i in IX for k in IX)
        assert det(p) == -2*m*m-4*n*n
        c1 = diagonal(p)-diagonal(BASE)
        c2 = diagonal(mul(p,p))-diagonal(BASE)
        assert c1 == (n*(a*a-2*b*b)+side*2*a*b*m)/4
        assert c2 == F(5,8)*(2*m*m+4*n*n)
        assert (c1-c2)*side > 0
        if family == "A":
            assert c1*side > c2
        models.append((p,gap,marks,r))
    assert all(models[0][3][i][i] == models[1][3][i][i] > 1-err for i in IX)
    return q,f,v,models
