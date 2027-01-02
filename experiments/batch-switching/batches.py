"""Exact checks for the two-length rule. Standard library only."""
from collections import defaultdict
from fractions import Fraction as R
from itertools import product
from math import prod

SIGNS = (-1, 1)
STATES = range(2)


def matrix(f):
    return tuple(tuple(f(i, j) for j in STATES) for i in STATES)


def reduce_misses(F, observed):
    """Solve (I-F) M_x = D_x separately for each reported mark."""
    a, b = 1-F[0][0], -F[0][1]
    c, d = -F[1][0], 1-F[1][1]
    det = a*d-b*c
    assert det > 0
    inv = ((d/det, -b/det), (-c/det, a/det))
    return {x: matrix(lambda i, j: sum(inv[i][l]*D[l][j] for l in STATES))
            for x, D in observed.items()}


def model(M):
    Q = matrix(lambda i, j: sum(T[i][j] for T in M.values()))
    assert all(min(row) >= 0 for T in M.values() for row in T)
    assert all(sum(row) == 1 for row in Q)
    a, b = Q[0][1], Q[1][0]
    assert min(a, b) > 0
    return (b/(a+b), a/(a+b)), 1-a-b


def exact(k):
    return {x: matrix(lambda i, j: R(1+SIGNS[i]*SIGNS[j]*k, 2)
                      if SIGNS[j] == x else R(0)) for x in SIGNS}


def edge(k, u, v, h):
    return {x: matrix(lambda i, j: (1 + k*SIGNS[i]*SIGNS[j] +
            x*(u*SIGNS[j] + v*SIGNS[i] + h*SIGNS[i]*SIGNS[j]))/4)
            for x in SIGNS}


def asymmetric():
    P = ((R(3, 4), R(1, 4)), (R(1, 2), R(1, 2)))
    r = (R(1, 2), R(3, 4))
    F = matrix(lambda i, j: P[i][j]*(1-r[j]))
    D = {x: matrix(lambda i, j: P[i][j]*r[j]*R(4 if x == SIGNS[j] else 1, 5))
         for x in SIGNS}
    return reduce_misses(F, D)


def examples():
    yield from ((str(k), exact(k)) for k in map(R, (-1, '-1/2', '-1/9', 0, '1/2')))
    yield 'rival', edge(R(1, 9), R(3, 10), R(-3, 10), R(0))
    yield 'asym', asymmetric()


def paths(M, n):
    """Sum over every latent path and every printed word."""
    w, _ = model(M)
    out = defaultdict(R)
    for path in product(STATES, repeat=n+1):
        for word in product(M, repeat=n):
            out[word] += w[path[0]]*prod(M[x][path[t]][path[t+1]]
                                         for t, x in enumerate(word))
    return out


def count_law(M, m):
    """Forward recursion over count and final state, avoiding word enumeration."""
    w, _ = model(M)
    V = {(0, i): w[i] for i in STATES}
    for _ in range(m):
        W = defaultdict(R)
        for (c, i), p in V.items():
            for x, T in M.items():
                for j in STATES:
                    W[c+(x == 1), j] += p*T[i][j]
        V = W
    return tuple(sum(V[c, i] for i in STATES) for c in range(m+1))


def count_words(words):
    out = [R(0)]*(len(next(iter(words)))+1)
    for word, p in words.items():
        out[word.count(1)] += p
    return tuple(out)


def excess(law):
    """Half the excess variance of a sum of +/-1 marks."""
    m = len(law)-1
    assert m >= 1 and sum(law) == 1 and min(law) >= 0
    mean = sum((2*c-m)*p for c, p in enumerate(law))/m
    return (sum((2*c-m)**2*p for c, p in enumerate(law))
            - (m*mean)**2 - m*(1-mean**2))/2


def L(m, k):
    return sum((m-j)*k**(j-1) for j in range(1, m))


def sign(x):
    return (x > 0)-(x < 0)


def synthetic():
    print('case    k D(2) D(3) D(4) J')
    for name, M in examples():
        _, k = model(M)
        D = {}
        for m in range(1, 17):
            law = count_law(M, m)
            if m <= 6:
                assert count_words(paths(M, m)) == law
            D[m] = excess(law)
        for m in range(1, 17):
            assert D[m] == D[2]*L(m, k)
        assert D[2]*(D[4]-2*D[2]) == (D[3]-D[2])**2
        for n in (2, 4, 6, 8):
            J = (n-1)*D[2*n] - (2*n-1)*D[n]
            if D[n]:
                assert sign(k) == sign(D[n]*J)
        print(name, k, D[2], D[3], D[4], D[4]-3*D[2])


def receipt(m):
    """Include the immediate outside arrivals, discard the two outside ranks."""
    out = defaultdict(R)
    for z in product(SIGNS, repeat=m+2):
        p = R(1, 2)*prod(R(9-x*y, 18) for x, y in zip(z, z[1:]))
        for lag in product((0, 1), repeat=m+2):
            q = prod(R(1 if delayed else 9, 10) for delayed in lag)
            arrived = sorted((2*i+3*d, s) for i, (s, d) in enumerate(zip(z, lag)))
            out[tuple(s for _, s in arrived[1:-1])] += p*q
    return out


def delay():
    rival = dict(examples())['rival']
    assert receipt(3) == paths(rival, 3)
    print('D(2),D(3),D(4),residual,lag3')
    for name, source in [('receipt', receipt),
                         ('closed', lambda m: paths(exact(R(-1, 9)), m)),
                         ('rival', lambda m: paths(rival, m))]:
        a, b, c = [excess(count_words(source(m))) for m in (2, 3, 4)]
        lag3 = sum(w[0]*w[3]*p for w, p in source(4).items())
        residual = a*(c-2*a)-(b-a)**2
        assert bool(residual) == (name == 'receipt')
        print(name, a, b, c, residual, lag3)


def single_size():
    k1, k2 = R(-1, 2), R(1, 2)
    a, b = L(4, k1), L(4, k2)
    C = (a**-2-b**-2)/(4*a-4*b/9)
    laws = []
    for k in (k1, k2):
        g, h = -C/L(4, k), -C*L(4, k)/(1+k)
        M = edge(k, R(1, 10), 10*g, h)
        law = count_words(paths(M, 4))
        assert law == count_law(M, 4) and excess(count_law(M, 2)) == g
        print('single', k, g, h, min(p for T in M.values() for row in T for p in row))
        laws.append(law)
    assert laws[0] == laws[1]
    print('matched cells', *laws[0])


def no_transfer():
    """Recreate the same retained operators via two distinct loss laws."""
    rivals = []
    for z in (R(3, 5), R(11, 10)):
        F = matrix(lambda i, j: R(1, 4)+(1-z)*SIGNS[i]*SIGNS[j]/2)
        D = matrix(lambda i, j: R(1, 4)-z*SIGNS[i]*SIGNS[j]/8)
        assert all(min(row) >= 0 for T in (F, D) for row in T)
        assert all(sum(F[i])+sum(D[i]) == 1 for i in STATES)
        M = reduce_misses(F, {x: matrix(lambda i, j: D[i][j] if SIGNS[j] == x else R(0))
                              for x in SIGNS})
        k_true = 1-F[0][1]-F[1][0]-D[0][1]-D[1][0]
        print('true and retained', k_true, model(M)[1])
        rivals.append(M)
    assert rivals[0] == rivals[1] == exact(R(-1, 4))


if __name__ == '__main__':
    synthetic()
    delay()
    single_size()
    no_transfer()
