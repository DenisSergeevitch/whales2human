"""Replay synthetic unmarked gaps directly with a retained-role x clock state.

Run python -I -B check.py. All path probabilities and moments are rational.
Only the sufficient-sample log/sqrt expressions use decimal approximations.
"""
from decimal import Decimal as D, localcontext, ROUND_CEILING
from fractions import Fraction as F
from itertools import product


def mat(m, n, f):
    return tuple(tuple(f(i, j) for j in range(n)) for i in range(m))


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def mm(a, b):
    return tuple(tuple(dot(row, col) for col in zip(*b)) for row in a)


def inv(a):
    (x, y), (z, t) = a
    return tuple(tuple(F(s, x*t-y*z) for s in row) for row in ((t, -y), (-z, x)))


def closed(q, r, s):
    # Sum over missed prefixes via the 2x2 resolvent and its derivative.
    h = inv(mat(2, 2, lambda i,j: int(i==j) - s*q[i][j]*(1-r[j])))
    kernel = mm(h, mat(2, 2, lambda i,j: s*q[i][j]*r[j]))
    return kernel, mm(h, kernel)


def check(lam, r, plain=False, jitter=True, directed=False):
    q = mat(2, 2, lambda i,j: (1+(1 if i==j else -1)*lam)/2)
    k, weighted = closed(q, r, F(1))
    kappa = sum(k[i][i] for i in range(2))-1
    assert (kappa>0)-(kappa<0) == (lam>0)-(lam<0)
    if directed:
        assert r == (1, 1) and not jitter
        h = mat(2, 2, lambda i,j: q[i][j]*((3+2*(i-j)) if plain else F(1,2)**(3+2*(i-j))))
    elif plain:
        h = mat(2, 2, lambda i,j: 3*weighted[i][j])
    else:
        h = closed(q, r, F(1, 8))[0]
    errors = [-1,1] if jitter else [0]
    states = list(product(range(2), errors))
    w = tuple(F(r[i], sum(r)*len(errors)) for i,e in states)
    trans, score = [], []
    for i, err in states:
        row, val = [], []
        for j, nex in states:
            p = k[i][j]/len(errors)
            g = h[i][j]/len(errors)
            row.append(p)
            val.append(g+(nex-err)*p if plain else g*F(2)**(err-nex))
        trans.append(row)
        score.append(val)
    assert mm([w], trans)[0] == w
    f = mm([w], score)
    mu = sum(f[0])
    cov = []
    for _ in range(7):
        cov.append(sum(mm(f, score)[0])-mu**2)
        f = mm(f, trans)
    mom = tuple(cov[i]-2*cov[i+1]+cov[i+2] for i in range(1,5))
    means = [sum(sum(row) for row,(j,e) in zip(score,states) if j==i)/len(errors)
             for i in range(2)]
    variance = dot(w, [(means[i]-mu)**2 for i,e in states])
    if directed:
        assert variance>0
        variance = -variance
    else:
        assert bool(variance) == (r[0] != r[1] and bool(lam))
    wt = variance*(1-kappa)**2
    assert mom == tuple(wt*kappa**j for j in range(1,5))
    ratio = cov[1]/cov[0] if cov[0] else None
    print(('directed' if directed else 'iid'), lam, r[0], r[1], 'gap' if plain else 'bounded', 'jitter' if jitter else 'clean',
          'k', kappa, 'weight', wt, 'raw', cov[0], cov[1], 'ratio', ratio, 'moments', *mom)
    return kappa, wt, mom


def combine(pair, z):
    return tuple((1-z)*a+z*b for a,b in zip(pair[0][2], pair[1][2]))


def masses(m, a,b):
    return (b*m[0]-m[1])/(a*(b-a)), (m[1]-a*m[0])/(b*(b-a))


def recover(m, pair):
    u,v,w,t = m
    det = u*w-v*v
    assert det<0
    s = (u*t-v*w)/det
    p = (v*t-w*w)/det
    a,b = (e[0] for e in pair)
    assert s == a+b and p == a*b
    wa, wb = masses(m,a,b)
    assert wa == pair[0][1]/4 and wb == 3*pair[1][1]/4
    print('mix', *m, 'det', det, 'roots', a,b, 'masses', wa,wb)
    return det


def collision(m):
    # Full retention balanced chains, mixture 1/2 each, gap-score contrast
    # between repeats adjusted in (0,1), common switch score = 1/2.
    a = F(-1,4)
    b = (m[2]-a*m[1])/(m[1]-a*m[0])
    assert 0 < b < 1 and b != F(2,5)
    weights = masses(m,a,b)
    mnew = [dot(weights, (a**j,b**j)) for j in range(1,5)]
    sq = [32*w/(1-k*k)**2 for k,w in zip((a,b), weights)]
    assert all(0<x<1 for x in sq)
    assert mnew[:3]==list(m[:3]) and mnew[3]!=m[3]
    print('bounded collision', a,b,'masses',*weights, 'repeat contrasts squared', *sq, 'new m4', mnew[3])


def witnesses(m):
    for a in (F(-5,2),F(7,2)):
        q = m[0]+2*a*m[1]+a*a*m[2]
        assert q*a>0
        cap = (1+abs(a))**2
        with localcontext() as c:
            c.prec=55
            # One-sided Hoeffding, intersection-union decision; 10% miss per witness.
            for inv_alpha in (20,40):
                mult = 2*(cap/q)**2
                need = D(mult.numerator)/D(mult.denominator)*(D(inv_alpha).ln().sqrt()+D(10).ln().sqrt())**2
                print('a',a,'q',q,float(q),'alpha=1/'+str(inv_alpha),'ceil',need.to_integral_value(rounding=ROUND_CEILING))


def loss():
    # Both chains emit identical full timed paths, including identified roles.
    q = ((F(1,4),F(3,4)),(F(1,2),F(1,2)))
    f = mat(2,2, lambda i,j:F(i==j,2))
    d = mat(2,2, lambda i,j:q[i][j]/2)
    p = mat(2,2, lambda i,j:f[i][j]+d[i][j])
    assert q[0][0]+q[1][1]-1 == F(-1,4)
    assert p[0][0]+p[1][1]-1 == F(3,8)
    z=d
    for n in range(25):
        assert z == mat(2,2, lambda i,j: q[i][j]/2**(n+1))
        z=mm(f,z)
    print('loss counterexample eigenvalues',F(-1,4),F(3,8))


if __name__ == '__main__':
    r = F(1,2), F(1)
    for plain,jitter in product((False,True), repeat=2):
        pair = [check(l,r,plain,jitter) for l in (F(-1,2),F(1,2))]
        for l in (F(0),F(-1)):
            check(l,r,plain,jitter)
        for l in (F(-1,2),F(1,2)):
            check(l,(r[0],r[0]),plain,jitter)
        m=combine(pair,F(3,4))
        recover(m,pair)
        if not plain and jitter:
            collision(m)
            witnesses(m)
        if not jitter:
            directed=check(F(1,2),(1,1),plain,False,True)
            u,v,w,t=combine([pair[1],directed],F(1,2))
            assert u*w-v*v<0
            print('same-sign false alarm determinant',u*w-v*v)
    loss()
