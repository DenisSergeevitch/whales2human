"""Audit r=2 by rational first returns and row-space closure for all lengths.

A window has a single latent regime. Start in stationary retained time.
Arbitrary observed words may be read before choosing the queried interior
gaps. This checker uses no polynomial degree or determinant identity for
the observable probabilities. Only the generation of kernels uses C.
"""

from collections import deque
from fractions import Fraction as Z
from itertools import product

I = ((1, 0), (0, 1))
H = ((1, 1), (1, -1))
S = (0, 1)
eta = Z(1, 60)
levels = list(range(-3, 4))
difference = [Z(x, 32) for x in (-1, 6, -15, 20, -15, 6, -1)]
Q = ((Z(1, 4), Z(3, 4)), (Z(3, 4), Z(1, 4)))
pi = (Z(1, 2), Z(1, 2))


def mat(f):
    return tuple(tuple(f(i, j) for j in S) for i in S)


def mv(v, a):
    return tuple(sum(v[i]*a[i][j] for i in S) for j in S)


def times(a, b):
    return tuple(mv(row, b) for row in a)


def solve(a, b):
    """Solve a Y = b with multiple right sides."""
    n = len(a)
    g = [list(map(Z, left)) + list(map(Z, right)) for left, right in zip(a, b)]
    for i in range(n):
        pos = next(k for k in range(i, n) if g[k][i])
        g[i], g[pos] = g[pos], g[i]
        g[i] = [x/g[i][i] for x in g[i]]
        for k in range(n):
            if k != i:
                g[k] = [x-g[k][i]*y for x, y in zip(g[k], g[i])]
    return tuple(tuple(row[n:]) for row in g)


def generate(j, eps):
    """Physical miss and retained-label kernels."""
    a = Z(3, 7)
    d = Z(1, 2)+eta**2/(2*(1+a))
    z = j*eta
    c = times(times(H, ((a, z), (z, d))), H)
    r = solve(mat(lambda i, k: I[i][k]+c[i][k]/2), c)
    f = mat(lambda i, k: I[i][k]-r[i][k])
    d = times(r, Q)
    dx = [mat(lambda i, k: d[i][k]*(1-eps if k == x else eps)) for x in S]
    p = mat(lambda i, k: f[i][k]+dx[0][i][k]+dx[1][i][k])
    assert min(min(row) for row in f+d) > 0
    assert min(min(row) for m in dx for row in m) >= 0
    if eps:
        assert min(min(row) for m in dx for row in m) > 0
    assert all(sum(row) == 1 for row in p)
    assert max(map(sum, f)) < 1  # eventual absorption
    lam = p[0][0]*p[1][1]-p[1][0]*p[0][1]
    assert (lam < 0 if j == 0 else lam > 0)
    return f, dx, lam


def absorbed(f, dx):
    """Four transient states (running parity, physical state).

    Terminal states encode retained label, parity of the preceding
    missed count and the next physical state. Includes *all* miss counts.
    """
    t = list(product(S, repeat=2))
    b = list(product(S, repeat=3))
    lhs = [[int((p, i) == (e, k)) - (f[i][k] if p != e else 0)
            for e, k in t] for p, i in t]
    rhs = [[dx[x][i][k] if p == e else 0
            for x, e, k in b] for p, i in t]
    y = solve(lhs, rhs)
    assert all(min(row) >= 0 and sum(row) == 1 for row in y)
    a = {(x, e): mat(lambda i, k: y[t.index((0, i))][b.index((x, e, k))])
         for x, e in product(S, repeat=2)}
    for x in S:
        a[x, None] = mat(lambda i, k: sum(a[x, e][i][k] for e in S))
    q = mat(lambda i, k: a[0, None][i][k]+a[1, None][i][k])
    assert q == Q and mv(pi, q) == pi
    v = mv(pi, a[0, None])
    h = sum(mv(v, a[0, None]))-sum(v)**2
    assert h
    return a, h


def step(v, word, a):
    return tuple(u for j, law in enumerate(a)
                 for u in mv(v[2*j:2*j+2], law[word]))


def close(generators, a):
    """Span of the generators and all extensions by unqueried marks."""
    q = deque(generators)
    pivot = {}
    while q:
        v = q.popleft()
        for i in sorted(pivot):
            if v[i]:
                v = tuple(x-v[i]*y for x, y in zip(v, pivot[i]))
        if any(v):
            i = next(i for i, x in enumerate(v) if x)
            pivot[i] = tuple(x/v[i] for x in v)
            for mark in S:
                q.append(step(pivot[i], (mark, None), a))
    return list(pivot.values())


def compare(eps):
    print('Independent symmetric mark error', eps)
    a, eigen = [], {}
    for j in levels:
        f, dx, lam = generate(j, eps)
        eigen[j] = lam
        law, h = absorbed(f, dx)
        assert h == -(1-2*eps)**2/8
        a.append(law)
    assert all(eigen[j] == eigen[-j] for j in levels)
    assert len(set(eigen.values())) == 4
    print('lambda by absolute index', *(eigen[j] for j in range(4)), 'covariance', h)
    for sign in (-1, 1):
        ids = [j for j, w in zip(levels, difference) if w*sign > 0]
        assert len({eigen[j] for j in ids}) == 2
        assert sum(w*sign for w in difference if w*sign > 0) == 1
        print('mixture', sign, 'indices', *ids)
    mu = tuple(w*p for w in difference for p in pi)
    basis = close([step(mu, (x, None), a) for x in S], a)
    witness = step(mu, (0, None), a)
    for k in range(7):
        any_gap = any(sum(v) for v in basis)
        print('queries', k, 'rank', len(basis), 'distinguishable', any_gap)
        assert any_gap == (k == 6)
        if k == 6:
            break
        basis = close((step(v, token, a) for v in basis
                       for token in product(S, repeat=2)), a)
        witness = step(witness, (0, 0), a)
    print('gap on seven zeros and six even answers', sum(witness))
    assert sum(witness)
    if eps == 0:
        assert sum(witness) == -45*eta**6/(4*8**6)


if __name__ == '__main__':
    compare(Z(0))
    compare(Z(1, 4))
