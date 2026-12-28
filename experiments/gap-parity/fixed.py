"""Direct test of fixed quotas versus switching the permitted designs.

Use only the first-return and linear span routines of independent.py.
The weights below are unnormalized signed weights. Sums for each
population agree in absolute value, so a common rescaling suffices.
"""

from fractions import Fraction as Z
from itertools import product
from math import prod

from independent import (H, I, Q, S, close, mat, mv, pi, solve, step, times)


def inputs(n, j):
    a = Z(3, 7)
    eta = Z(1, 20*n)
    d = Z(1, 2)+eta**2/(2*(1+a))
    z = j*eta
    c = times(times(H, ((a, z), (z, d))), H)
    r = solve(mat(lambda i, k: I[i][k]+c[i][k]/2), c)
    f = mat(lambda i, k: I[i][k]-r[i][k])
    retained = times(r, Q)
    assert min(min(row) for row in f+retained) > 0
    assert max(map(sum, f)) < 1
    dx = [mat(lambda i, k: retained[i][k]*(k == x)) for x in S]
    p = mat(lambda i, k: f[i][k]+retained[i][k])
    lam = p[0][0]+p[1][1]-1
    assert (lam < 0 if j == 0 else lam > 0)
    return f, dx, (1+a)*(1+d)-z*z


def comparison(n):
    from independent import absorbed
    ids = list(range(-n, n+1))
    base_weights = []
    laws = []
    for j in ids:
        f, dx, h = inputs(n, j)
        law, covariance = absorbed(f, dx)
        assert covariance == -Z(1, 8)
        for x in S:
            law[x, 'direct'] = dx[x]
            law[x, 'miss'] = mat(lambda i, k: law[x, None][i][k]-dx[x][i][k])
        laws.append(law)
        denom = prod(j*j-i*i for i in range(n+1) if i != abs(j))
        base_weights.append((Z(-1, denom*(2 if j else 1)), h))
    cost = (4*n+2)//3
    for a in range(cost//2+1):
        p = cost-2*a
        weights = [w*h**a for w, h in base_weights]
        assert sum(weights) == 0
        mu = tuple(w*u for w in weights for u in pi)
        start = [step(mu, (x, None), laws) for x in S]
        spans = {}
        for i in range(cost//2+1):
            for j in range(cost-2*i+1):
                generators = start.copy() if i == j == 0 else []
                for key, tokens in [((i-1, j), ('direct', 'miss')), ((i, j-1), S)]:
                    if key in spans:
                        generators.extend(step(v, event, laws) for v in spans[key]
                                          for event in product(S, tokens))
                spans[i, j] = close(generators, laws)
                if i <= a and j <= p:
                    assert not any(sum(v) for v in spans[i, j])
        good = [(i, j) for (i, j), basis in spans.items() if any(sum(v) for v in basis)]
        witness = min(good, key=lambda x: (2*x[0]+x[1], x))
        print('n', n, 'cost', cost, 'fixed quotas', a, p, 'agree at all lengths',
              'another design separates', *witness)


if __name__ == '__main__':
    comparison(3)
    comparison(5)
