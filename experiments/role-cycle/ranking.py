"""Sign with the ranking of bit rates. Exact check of the split design."""
from fractions import Fraction as R
from itertools import combinations
from cycle import visible, roles, odds, normalized
from placement import H2, C, rates, cross, det, tr, mm, diag, inv, signals, rank


def solve(G, V):
    """Choose one solution of G L = V by setting one unknown per column to zero."""
    for i, j in combinations(roles, 2):
        for a, b in combinations(roles, 2):
            d = G[i][a]*G[j][b]-G[i][b]*G[j][a]
            if d:
                L = visible(lambda i, j: R(0))
                for k in roles:
                    L[a][k] = (G[j][b]*V[i][k]-G[i][b]*V[j][k])/d
                    L[b][k] = (G[i][a]*V[j][k]-G[j][a]*V[i][k])/d
                assert mm(G, L) == V
                return L
    raise ValueError('rank below two')


def invariant(G, V):
    assert rank(G) == 2
    m = next(cross(x, y) for x, y in combinations(G, 2) if any(cross(x, y)))
    assert mm(G, tr([m])) == mm(tr(G), tr([m])) == [[0], [0], [0]]
    i = next(i for i in roles if m[i])
    a, b = (i+1) % 3, (i+2) % 3
    skew = (G[a][b]-G[b][a])/m[i]
    cofactor = (G[a][a]*G[b][b]-G[a][b]*G[b][a])/m[i]**2
    L = solve(G, V)
    vec = tr([m])
    return skew*cofactor*det([m, tr(mm(L, vec))[0], tr(mm(L, L, vec))[0]])


def check(name, H0, labels, r):
    A = signals(H0, labels, r, r, False)
    value = invariant(A[0], A[2])
    delta = (odds(H0)-1)*H0[1][0]*H0[2][1]*H0[0][2]
    assert value == det(labels)**2*delta*(r[1]-r[0])*(r[2]-r[0])*(r[2]-r[1])
    print(name, 'odds', odds(H0), 'invariant', value)
    return A


def collision():
    other = (R(7, 10), R(11, 20), R(79, 100))
    v = (R(3), R(1), R(1, 2))
    raw = visible(lambda i, j: v[j]/(other[j]-rates[i]))
    S = visible(lambda i, j: raw[i][j]/sum(raw[i]))
    w = tuple(abs(sum(row)) for row in raw)
    H0 = normalized(mm(diag(w), H2, diag(w)))
    H1 = mm(tr(S), H0, S)
    C1 = visible(lambda i, j: R(98 if i == j else 1, 100))
    C0 = mm(S, C1)
    first, second = check('original', H0, C0, rates), check('other', H1, C1, other)
    assert first == second and odds(H0)<1<odds(H1)
    print('minimum label diagonal', min(C0[i][i] for i in roles))


if __name__ == '__main__':
    collision()
    old = check('earlier', H2, C, rates)
    for t in (R(-1, 100), R(1, 100)):
        x = rates[0]+t
        a, b = t/(x-rates[1]), -t/(x-rates[2])
        S = [[R(1),R(0),R(0)], [a,1-a,R(0)], [b,R(0),1-b]]
        assert check('shifted', mm(tr(S), H2, S), mm(inv(S), C), (x, *rates[1:])) == old
    check('symmetric', visible(lambda i, j: (H2[i][j]+H2[j][i])/2), C, rates)
    check('zero coordinate', normalized([[R(x) for x in row]
          for row in ((1,1,2), (1,1,2), (3,3,1))]), C, rates)
