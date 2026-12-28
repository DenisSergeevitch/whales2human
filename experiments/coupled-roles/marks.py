"""Check what the two-list inversion of T-4005 estimates in T-4030."""
from fractions import Fraction as F
from itertools import product
from math import isqrt, prod

S = range(2)
T = range(3)


def solve(rows, y):
    (a, b), (c, d) = rows
    return ((d*y[0]-b*y[1])/(a*d-b*c), (a*y[1]-c*y[0])/(a*d-b*c))


def forward(rate, d):
    p = [[rate if i != j else 1-rate for j in S] for i in S]
    r = [1-row[0, 0] for row in d]
    e = [[d[i][bit]/r[i] for bit in ((1, 0), (0, 1), (1, 1))] for i in S]
    # First-step recursion Q = P diag(r) + P diag(1-r) Q.
    a = [[int(i == j)-p[i][j]*(1-r[j]) for j in S] for i in S]
    q = list(zip(*(solve(a, [p[i][j]*r[j] for i in S]) for j in S)))
    assert 1-q[0][1]-q[1][0] and e[0] != e[1]
    w = [v/sum(r) for v in r]
    triple = {}
    for u, v, z in product(T, repeat=3):
        triple[u, v, z] = sum(w[i]*e[i][u]*q[i][j]*e[j][v]*q[j][k]*e[k][z]
                              for i, j, k in product(S, repeat=3))
    link = [sum(w[i]*e[i][u]*p[i][j]*r[j] for i, j in product(S, repeat=2))
            for u in T]  # P(first mark u AND adjacent) among recorded edges
    return triple, link, q, e


def reverse(triple, link):
    assert sum(triple.values()) == 1
    mean = [sum(v for key, v in triple.items() if key[0] == u) for u in T]

    def moment(*indices):
        return sum(v*prod((key[i] == mark) - mean[mark] for i, mark in indices)
                   for key, v in triple.items())

    # Name state 1 by the larger left-only conditional probability.
    c1 = moment((0, 0), (1, 0))
    c2 = moment((0, 0), (2, 0))
    t = moment((0, 0), (1, 0), (2, 0))
    k = c2/c1
    ratio = t/c2
    sq = ratio**2 + 4*c1**2/c2
    diff = F(isqrt(sq.numerator), isqrt(sq.denominator))
    assert diff > 0 and diff**2 == sq
    weight = (1-ratio/diff)/2
    w = [1-weight, weight]
    a, b = weight*(1-k), (1-weight)*(1-k)
    q = [(1-a, a), (b, 1-b)]
    contrast = [moment((0, u), (1, 0))*diff/c1 for u in T]
    e = [[mean[u]+(i-weight)*contrast[u] for u in T] for i in S]
    # Recover retention from the linked audit, then from independence.
    rows = [[w[i]*e[i][u] for i in S] for u in T]
    h = solve(rows[:2], link[:2])
    assert sum(rows[2][i]*h[i] for i in S) == link[2]
    g = solve(q, h)
    r = [h[i]/(1+h[i]-g[i]) for i in S]
    assert r == [c/(c+l*v) for l, v, c in e]
    x, y = a*r[0], b*r[1]
    assert x == y
    return q, e, x/(k+x+y)


def inversion(rate, d):
    triple, link, q, e = forward(rate, d)
    found, rows, estimate = reverse(triple, link)
    swap = int(e[0][0] > e[1][0])
    assert all(rows[i] == e[i ^ swap] for i in S)
    assert all(found[i][j] == q[i ^ swap][j ^ swap] for i in S for j in S)
    assert estimate == rate
    print("retained off-diagonals", q[0][1], q[1][0],
          "two-list recovered change", estimate)
    a, b = q[0][1], q[1][0]
    print("retained role changes", 2*a*b/(a+b),
          "independent baseline", 2*a*b/(a+b)**2)
