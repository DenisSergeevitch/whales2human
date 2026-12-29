"""T-4549. Verify word probabilities and count changes on true sequences."""
from fractions import Fraction as F
from itertools import product
from math import lcm, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chain import (eye, outer, matrix, mul, dot, mean, inverse, linear,
                   setup, examples, perturb, rank)


def rank_test(k):
    a,parts,r = setup(k)
    inv = inverse(r)
    # Differentiate each spectral weight at the same baseline R.
    rows = []
    for shift in [*(perturb(k,j) for j in range(2,k)), perturb(k,2,F(1,20))]:
        change = mul((a,),shift)[0]
        assert all(sum(row)==0 for row in shift)
        assert all(a[i]*shift[i][i]==r[i][i]*change[i] for i in range(k))
        row = []
        for m in parts[1:]:
            c = linear((1,mul(m,shift)),(-1,mul(shift,m)))
            row.append(mean(change,m) + mean(a,mul(inv,c)))
        assert sum(row)==-2*dot(change,a)
        rows.append(row)
    assert rank(rows[:-1])==k-2 and rank(rows)==k-1
    print("roles, ranks at fixed and free shares", k, rank(rows[:-1]), rank(rows))


def truth(a,w,r):
    k = len(a)
    inv = inverse(r)
    pi = mul((a,),r)[0]
    b = mul(inv,w)
    p = mul(b,r)
    assert min(min(row) for m in (w,r,b,p) for row in m)>0
    assert all(sum(row)==1 for m in (w,r,b,p) for row in m)
    assert sum(pi)==1 and mul((pi,),p)[0]==pi and mul((a,),w)[0]==a
    obs = [matrix(k,lambda i,h:F(3,4)*b[i][j]*r[j][h]) for j in range(k)]
    obs.append(linear((F(1,4),p)))
    assert linear(*((1,m) for m in obs))==p
    for j,op in enumerate(obs):
        dest = linear((F(1,4),w)) if j==k else matrix(k,lambda i,h:F(3,4)*w[i][j]*(h==j))
        assert mul(r,op,inv)==dest
    acc = tuple(mul((pi,),obs[j])[0][j]/(F(3,4)*pi[j]) for j in range(k))
    assert min(acc)>F(99,100)
    assert acc==tuple(a[j]*r[j][j]/pi[j] for j in range(k))
    return pi,p,obs,acc


def integers(matrices):
    d = lcm(*(x.denominator for m in matrices for row in m for x in row))
    return d, [[[int(d*x) for x in row] for row in m] for m in matrices]


def words(pi, matrices):
    # No conjugacy used here. Enumerate unnormalized prefixes recursively.
    k = len(pi)
    d,(init,*ops) = integers([(pi,), *matrices])
    totals = {}
    def extend(prefix,u):
        if len(prefix)==4:
            return
        for i,op in enumerate(ops):
            v = [sum(u[j]*op[j][h] for j in range(k)) for h in range(k)]
            key = prefix+(i,)
            totals[key] = F(sum(v),d**(len(key)+1))
            extend(key,v)
    extend((),init[0])
    for n in range(1,5):
        assert sum(p for key,p in totals.items() if len(key)==n)==1
    return totals


def count(pi,p,n):
    k = len(pi)
    den,(init,m) = integers([(pi,),p])
    mass = switches = reference = 0
    for w in product(range(k),repeat=n):
        edges = list(zip(w,w[1:]))
        prob = init[0][w[0]]*prod(m[i][j] for i,j in edges)
        mass += prob
        switches += prob*sum(i!=j for i,j in edges)
        reference += prob*(n*n-sum(w.count(i)**2 for i in range(k)))
    assert mass==den**n
    assert F(switches,mass*(n-1))==1-mean(pi,p)
    return F(n*switches-reference,n*mass)


def coeff(w):
    """Monic characteristic polynomial by Newton's identities."""
    k = len(w)
    tr = []
    power = eye(k)
    a = [F(1)]
    for j in range(1,k+1):
        power = mul(power,w)
        tr.append(sum(power[i][i] for i in range(k)))
        a.append(-dot(a,reversed(tr))/j)
    assert sum(a)==0
    return a


def extend(w,queries,shares=None,limit=30):
    a = coeff(w)
    if shares is not None:
        a = [sum(a[:i+1]) for i in range(len(a)-1)]
    offset = F(0) if shares is None else dot(shares,shares)
    values = [1-offset] + [x-offset for x in queries]
    m = len(a)-1
    assert len(values)==m
    while len(values)<limit:
        values.append(-dot(a[1:],reversed(values[-m:])))
    return [x+offset for x in values]


def excess(q,n):
    return sum(F(2*(n-j),n)*(q[j]-q[1]) for j in range(2,n))


def check_chain(w,pi,p):
    k = len(pi)
    q = []
    power = eye(k)
    for _ in range(30):
        q.append(mean(pi,power))
        power = mul(power,p)
    assert extend(w,q[1:k])==q
    assert extend(w,q[1:k-1],pi)==q
    for n in range(3,8):
        assert count(pi,p,n)==excess(q,n)
    return q


def observed_basis(obs,r):
    k = len(r)
    b = tuple(zip(*[tuple(map(sum,m)) for m in obs[:-1]]))
    det = linear((1,eye(k)),(-1,obs[-1]))
    c = mul(r,b)
    h = mul(inverse(det),b)
    q = mul(r,h)
    lag = mul(r,inverse(det),linear(*[(1,m) for m in obs[:-1]]),h)
    z = mul(c,inverse(q))
    return linear((1,eye(k)),(-1,z),(1,mul(z,lag,inverse(q))))


def main():
    for k in range(3,9):
        rank_test(k)
    total = 0
    for k in (3,4):
        a,roots,w,choices = examples(k)
        assert len(set(roots))==k-1 and all(roots)
        print("k",k,"roots",*(f"{float(x):.9f}" for x in roots))
        compare,signs = [],[]
        for r in choices:
            pi,p,obs,acc = truth(a,w,r)
            assert observed_basis(obs,r)==w
            q = check_chain(w,pi,p)
            total += sum(k**n for n in range(3,8))
            h = excess(q,3)
            compare.append((words(pi,obs),acc,q[1]))
            signs.append(h)
            print("shares",*pi,"min accuracy", min(acc),
                  f"change {float(1-q[1]):.12f} H3 {float(h):+.12f}")
        assert signs[0] == -signs[1] != 0
        assert compare[0]==compare[1]
        print("matching marked words",len(compare[0][0]))
    print("enumerated true paths in both pairs",total)

    # Nonsymmetric three-role control with a nontrivial Jordan block.
    a,parts,r = setup(3)
    v = F(1,8)
    w = linear((v,eye(3)),(1-v,parts[0]),(F(1,100),outer((1,-2,0),(2,1,-3))))
    assert coeff(w)==[1,-1-2*v,2*v+v*v,-v*v]
    assert rank(linear((1,w),(-v,eye(3))))==2
    pi,p,obs,_ = truth(a,w,r)
    assert observed_basis(obs,r)==w
    q = check_chain(w,pi,p)
    assert q[2]-dot(a,a)!=v*(q[1]-dot(a,a))
    print("nonsymmetric repeated-root control passed")

    # A singular true transition can coexist with an invertible
    # observed pair kernel when misses depend on the transition.
    p = linear((1,parts[0]),(F(1,100),outer((1,-2,0),(2,1,-3))))
    kept = linear((F(19,25),p),(-F(1,100),eye(3)))
    obs = [matrix(3,lambda i,h:kept[i][h]*r[h][x]) for x in range(3)]
    obs.append(linear((1,p),(-1,kept)))
    assert min(v for m in obs for row in m for v in row)>0
    assert mul((a,),p)[0]==a
    assert mul((a,),kept)[0]==tuple(F(3,4)*v for v in a)
    for x in range(3):
        assert mul((a,),obs[x])[0]==tuple(F(3,4)*a[x]*v for v in r[x])
    assert rank(kept)==3 and rank(p)==2 and coeff(p)==[1,-1,0,0]
    assert observed_basis(obs,r)==p
    assert check_chain(p,a,p)==[1,F(19,50)]+[F(3,8)]*28
    print("singular transition, invertible reported pair kernel passed")

    k = 4
    a = (F(1,k),)*k
    w = linear((F(3,5),eye(k)),(F(2,5),outer((1,)*k,a)))
    r = linear((F(99,100),eye(k)),(F(1,100),outer((1,)*k,a)))
    pi,p,obs,_ = truth(a,w,r)
    q = check_chain(w,pi,p)
    assert all(x==F(1,k)+(1-F(1,k))*F(3,5)**j for j,x in enumerate(q))
    print("uniform control, both recurrences through block length 30 passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the checks")
    main()
