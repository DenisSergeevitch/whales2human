"""Exact short-word tests of signatures.md. No source files required."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product, pairwise
from math import prod


def partitions(size, word=()):
    if len(word) == size:
        yield word
        return
    for bit in range(max(word, default=-1)+2):
        yield from partitions(size, word+(bit,))


def masses(pi, g):
    return tuple(sum(p for p, r in zip(pi, g) if r == s) for s in sorted(set(g)))


def chains(pi, g, eps=None):
    mu = masses(pi, g)
    z = sum(p*p/mu[r] for p, r in zip(pi, g))
    a = sum(p*p for p in pi)
    b, c = z-a, 1-z
    assert b >= 0 and c > 0
    if b:
        eps = eps or min(min(mu)/(1+2*b/c), 1/(1+4*b/c))/2
        betas = (Q(0), 2*b*eps/c)
    else:
        eps = Q(0)
        betas = (-min(pi)/2, min(pi)/2)
    for sign, beta in zip((1, -1), betas):
        def row(i, r):
            return [(1+eps)*p-(eps+beta)*(s == r)*p/mu[s]+beta*(i == j)
                    for j, (s, p) in enumerate(zip(g, pi))]

        mat = [row(i, r) for i, r in enumerate(g)]
        yield sign, mat, eps, beta, a, b, c


def check_kernel(mat, pi, g, eps):
    mu = masses(pi, g)
    for i, row in enumerate(mat):
        assert min(row) > 0 and sum(row) == 1
        for j, x in enumerate(row):
            assert pi[i]*x == pi[j]*mat[j][i]
        assert masses(row, g) == tuple((1+eps)*p-eps*(s == g[i])
                                       for s, p in enumerate(mu))


def qform(q, n):
    return Q(2, n)*sum((n-k)*(q[k]-q[1]) for k in range(2, n))


def same(law, k):
    return sum(p for i, row in enumerate(law) for j, p in enumerate(row) if k[i] == k[j])


def lags(mat, pi, g, eps, beta, a, b, c, sign):
    n = len(pi)
    labels = tuple(range(n))
    mu = masses(pi, g)
    coarse = []
    for z in partitions(len(mu)):
        if max(z) == 0:
            continue
        v = tuple(z[r] for r in g)
        baseline = sum(x*x for x in masses(pi, v))
        coarse.append((v, baseline))
    law = [[pi[i]*p for p in row] for i, row in enumerate(mat)]
    q = {}
    for k in range(1, 9):
        q[k] = same(law, labels)
        assert q[k] == a+b*(-eps)**k+c*beta**k
        for v, base in coarse:
            equality = same(law, v)
            assert equality == base+(1-base)*(-eps)**k
            first = base-(1-base)*eps
            assert first < base and (k == 1 or first < equality)
        law = [[sum(x*y for x, y in zip(row, col)) for col in zip(*mat)] for row in law]
    assert sign*(a-q[1]) > 0 and all(sign*(q[k]-q[1]) > 0 for k in range(2, 9))
    return q


def word_check(mat, pi, g, sign, q, n):
    hist = defaultdict(Q)
    total = Q()
    for word in product(range(len(pi)), repeat=n):
        p = pi[word[0]]*prod(mat[i][j] for i, j in pairwise(word))
        hist[tuple(g[i] for i in word)] += p
        d = sum(i != j for i, j in pairwise(word))-n+Q(sum(x*x for x in Counter(word).values()), n)
        total += p*d
    assert sum(hist.values()) == 1 and total == qform(q, n) and total*sign > 0
    return hist


def example():
    pi, g = (Q(1, 2), Q(1, 4), Q(1, 4)), (0, 1, 1)
    first, second = (1, 0, 0), (0, 1, 0)
    joint = tuple(zip(first, second))
    assert len(set(joint)) == len(pi)
    for sign, mat, eps, beta, a, b, c in chains(pi, g, Q(1, 10)):
        check_kernel(mat, pi, g, eps)
        law = [[pi[i]*p for p in row] for i, row in enumerate(mat)]
        q = lags(mat, pi, g, eps, beta, a, b, c, sign)
        assert same(law, joint) == q[1]
        print('Three states | beta', beta, '| true switch', 1-q[1], '| iid', 1-a,
              '| E[D3]', qform(q, 3), '| first reporter switch', 1-same(law, first),
              '| second reporter switch', 1-same(law, second),
              '| joint switch', 1-same(law, joint))


def check():
    count = 0
    for n in range(2, 6):
        domains = list(partitions(n))
        assert len(domains) == (2, 5, 15, 52)[n-2]
        for g in domains:
            if len(set(g)) == n:
                assert all((g[i] == g[j]) == (i == j) for i, j in product(range(n), repeat=2))
                continue
            for pi in ((Q(1, n),)*n, tuple(Q(2*i, n*(n+1)) for i in range(1, n+1))):
                laws = []
                for sign, mat, eps, beta, a, b, c in chains(pi, g):
                    check_kernel(mat, pi, g, eps)
                    q = lags(mat, pi, g, eps, beta, a, b, c, sign)
                    laws.append([word_check(mat, pi, g, sign, q, k) for k in range(3, 6)])
                assert laws[0] == laws[1]
                count += 1
    print(count, 'pairs checked | all groupings of 2 to 5 states | two frequency laws')
    print('Exact word sums at lengths 3 to 5 | lags 1 to 8 | all visible groupings')
    example()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check()
