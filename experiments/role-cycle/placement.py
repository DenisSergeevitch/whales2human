"""Calibrate from observable tables alone, then verify every hidden-role sum."""
from fractions import Fraction as R
from itertools import combinations, product
from math import lcm
from cycle import H, odds, roles, visible, total

C = visible(lambda i, j: R(8 if i == j else 1, 10))
rates = (R(1, 5), R(1, 2), R(4, 5))
second = (R(2, 3), R(1, 4), R(1, 2))
H2 = [[R(x, 20) for x in row] for row in ((1, 2, 3), (1, 1, 2), (2, 3, 5))]
I = visible(lambda i, j: R(i == j))
tr = lambda A: [list(row) for row in zip(*A)]
diag = lambda v: visible(lambda i, j: v[i] if i == j else R(0))
join = lambda *blocks: [sum(rows, []) for rows in zip(*blocks)]


def mm(A, *rest):
    for B in rest:
        A = [[sum(x*y for x, y in zip(row, col)) for col in zip(*B)] for row in A]
    return A


def cross(a, b):
    return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in roles]


def det(A):
    return sum(x*y for x, y in zip(A[0], cross(A[1], A[2])))


def inv(A):
    d = det(A)
    return tr([[x/d for x in cross(A[i-2], A[i-1])] for i in roles])


def columns(A, cols):
    return [[row[c] for c in cols] for row in A]


def block(A):
    return next((c for c in combinations(range(len(A[0])), 3) if det(columns(A, c))), None)


def rank(A):
    if block(A):
        return 3
    return 2 if any(any(cross(a, b)) for a, b in combinations(tr(A), 2)) else 1


def calibrate(L, Rhs):
    """Solve B L = Rhs. The check fixtures have three rational distinct roots."""
    ids = block(L)
    if ids is None:
        return None
    B = mm(columns(Rhs, ids), inv(columns(L, ids)))
    assert mm(B, L) == Rhs
    # det(zI-B) is monic. Clear denominators without assuming known bit rates.
    poly = [-det(B),
            sum(B[i][i]*B[j][j]-B[i][j]*B[j][i] for i, j in combinations(roles, 2)),
            -sum(B[i][i] for i in roles), R(1)]
    d = lcm(*(x.denominator for x in poly))
    labels, rhat = [None]*3, [None]*3
    for p in range(d+1):
        x = R(p, d)
        if sum(a*x**i for i, a in enumerate(poly)):
            continue
        rows = visible(lambda i, j: B[i][j]-x*I[i][j])
        v = next(cross(a, b) for a, b in combinations(rows, 2) if any(cross(a, b)))
        row = [y/sum(v) for y in v]
        idx = row.index(max(row))
        assert row[idx] > R(1,2) and min(row) >= 0 and labels[idx] is None
        labels[idx], rhat[idx] = row, x
    assert all(labels)
    return labels, tuple(rhat)


def signals(H0, labels, r, s, together):
    assert min(map(min, H0)) > 0 and total(H0) == 1
    assert all(sum(row) == 1 and min(row) >= 0 and row[i] > R(1,2)
               for i, row in enumerate(labels))
    for rates0 in r, s:
        assert len(set(rates0)) == 3 and 0 < min(rates0) and max(rates0) < 1

    def paired(D, E):
        return mm(tr(labels), D, H0, E, labels)
    D, E = diag(r), diag(s)
    G, U = paired(I, I), paired(D, I)
    V, W = (paired(E, I), paired(mm(D, E), I)) if together else (paired(I, E), paired(D, E))

    # Independently enumerate the 3*3*2*2 joint cells.
    for x, y in product(roles, repeat=2):
        for a, b in product((0, 1), repeat=2):
            p = 0
            for i, j in product(roles, repeat=2):
                v = s[i if together else j]
                p += (H0[i][j]*labels[i][x]*labels[j][y]*
                      (r[i] if a else 1-r[i])*(v if b else 1-v))
            bilinear = W[x][y] if a and b else U[x][y]-W[x][y] if a else (
                V[x][y]-W[x][y] if b else G[x][y]-U[x][y]-V[x][y]+W[x][y])
            assert p == bilinear
    return G, U, V, W


def recover(H0, s, together):
    G, U, V, W = signals(H0, C, rates, s, together)
    L, rhs = ((join(G, V), join(U, W)) if together else
              (join(G, tr(G), V, tr(U)), join(U, tr(V), W, tr(W))))
    ans = calibrate(L, rhs)
    if ans:
        labels, rhat = ans
        recovered = mm(tr(inv(labels)), G, inv(labels))
        assert (labels, rhat) == (C, rates) and recovered == H0
    print('same endpoint' if together else 'opposite endpoints',
          'ranks G, [G,Gt], used', rank(G), rank(join(G,tr(G))), rank(L),
          'recovery', bool(ans), 'true R', odds(H0))


def collisions():
    obs = signals(H2, C, rates, rates, False)
    for t in (R(-1, 100), R(1, 100)):
        x = rates[0]+t
        a, b = t/(x-rates[1]), -t/(x-rates[2])
        S = [[R(1),R(0),R(0)], [a,1-a,R(0)], [b,R(0),1-b]]
        Hnew, Cnew = mm(tr(S), H2, S), mm(inv(S), C)
        rnew = (x, *rates[1:])
        assert signals(Hnew, Cnew, rnew, rnew, False) == obs
        print('opposite endpoints shift and R', t, odds(Hnew))
    base = [[R(x, 36) for x in row] for row in ((4, 1, 1), (2, 8, 2), (3, 3, 12))]
    for t in (R(-1, 20), R(1, 20)):
        S = [[1-t,t,R(0)], I[1], I[2]]
        Hnew, Cnew = mm(tr(S), base, S), mm(inv(S), C)
        G = signals(Hnew, Cnew, rates, rates, False)[0]
        assert G == mm(tr(C), base, C)
        print('labels only shift and R', t, odds(Hnew))


if __name__ == '__main__':
    for H0 in (H, H2, visible(lambda i, j: R(1, 9))):
        recover(H0, rates, False)
        recover(H0, second, True)
        recover(H0, rates, True)
    collisions()
