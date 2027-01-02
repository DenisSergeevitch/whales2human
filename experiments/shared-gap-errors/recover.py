"""Exact Bernoulli calibration, flag scores and the repeat obstruction."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod


def solve(matrix, target):
    """Solve a square rational system or return None for singular."""
    n = len(matrix)
    a = [list(map(F, row)) + [F(y)] for row, y in zip(matrix, target, strict=True)]
    assert all(len(row) == n+1 for row in a)
    for j in range(n):
        pivot = next((i for i in range(j, n) if a[i][j]), None)
        if pivot is None:
            return None
        a[j], a[pivot] = a[pivot], a[j]
        a[j] = [x/a[j][j] for x in a[j]]
        for i in range(n):
            if i != j:
                a[i] = [x-a[i][j]*y for x, y in zip(a[i], a[j])]
    return [row[-1] for row in a]


def polynomial(moments):
    """Monic support polynomial, ascending powers. Assumes a valid population law."""
    k = len(moments)//2
    assert len(moments) == 2*k and moments[0] == 1
    for d in range(k, 0, -1):
        v = solve([moments[j:j+d] for j in range(d)], [-x for x in moments[d:2*d]])
        if v is not None:
            v.append(F(1))
            for j in range(2*k-d):
                assert sum(x*y for x, y in zip(v, moments[j:j+d+1])) == 0
            return v
    raise ValueError('invalid population moments')


def evaluate(c, x):
    return sum(y*x**i for i, y in enumerate(c))


def interpolate(nodes):
    """Coefficients of a polynomial giving exact adjacency on the supplied support."""
    assert all(0 <= x <= 1 and x != F(1, 2) for x in nodes)
    v = solve([[x**i for i in range(len(nodes))] for x in nodes],
              [x > F(1, 2) for x in nodes])
    if v is None:
        raise ValueError('collapse duplicates before interpolation')
    return v


def score(c, answers):
    assert len(answers) == len(c)-1
    return sum(y*prod(answers[:i]) for i, y in enumerate(c))


def calibrate(xs, weights, k):
    assert sum(weights) == 1 and min(weights) > 0
    moments = [sum(w*x**j for x, w in zip(xs, weights, strict=True)) for j in range(2*k)]
    p = polynomial(moments)
    # Verify a complete proposed factorization, rather than rounding numerical roots.
    active = sorted(set(xs))
    assert len(p) == len(active)+1 and all(evaluate(p, x) == 0 for x in active)
    c = interpolate(active)
    for x in active:
        expected = 0
        for word in product((0, 1), repeat=len(active)-1):
            yes = sum(word)
            expected += score(c, word)*x**yes*(1-x)**(len(word)-yes)
        assert expected == int(2*x > 1)
    return c


def joint():
    # A common latent variable determines all three difficulties.
    x = F(1, 20), F(1, 5), F(19, 20)
    laws = [(F(1, 3), (0, 1, 0)), (F(1, 6), (0, 2, 1)), (F(1, 2), (2, 2, 2))]
    masses = [sum(w*row.count(i)/3 for w, row in laws) for i in range(3)]
    p = calibrate(x, masses, 3)
    print('pooled masses', *masses, 'coefficients', *p)
    recovered = {key: F() for key in product((0, 1), repeat=3)}
    true = recovered.copy()
    for w, row in laws:
        true[tuple(int(i == 2) for i in row)] += w
        for word in product((0, 1), repeat=6):
            prob = w*prod(x[row[i//2]] if bit else 1-x[row[i//2]]
                          for i, bit in enumerate(word))
            z = tuple(score(p, word[i:i+2]) for i in (0, 2, 4))
            for key in recovered:
                recovered[key] += prob*prod(v if bit else 1-v for v, bit in zip(z, key))
    assert true == recovered
    both = recovered[1, 1, 1]
    marg = prod(sum(v for key, v in recovered.items() if key[i]) for i in range(3))
    assert both != marg
    print('joint all true', both, 'product of marginals', marg)
    for case in [(0,), (1,), (0, 0), (0, 1), x[:2], x+x, (F(1, 3), F(2, 3))]:
        calibrate(tuple(map(F, case)), (F(1, len(case)),)*len(case), 4)
    print('seven smaller and duplicate supports OK')


def repeated(k, e):
    """Take an interlaced stencil. Decrease only the high-node separation."""
    low = tuple(e*F(i, 2*k-1) for i in range(1, 2*k-1))
    y = 1-e/2
    tau = e/4
    while True:
        nodes = low+(y, y+tau)
        b = [1/prod(x-z for z in nodes if z != x) for x in nodes]
        scale = sum(t for t in b if t > 0)
        weights = [[max(0, sign*u)/scale for u in b] for sign in (-1, 1)]
        ts = sorted(sum(w[-2:]) for w in weights)
        if ts[0] > F(1, 2):
            break
        tau /= 2
    assert ts[0] < ts[1] < 1
    for w in weights:
        assert sum(w) == 1 and sum(u > 0 for u in w) == k
        active = [(x, v) for x, v in zip(nodes, w) if v]
        calibrate(*zip(*active), k)
    thresholds = (sum(ts)/2, (1+ts[1])/2)
    assert all(-1 < 1-1/u < 0 for u in thresholds)
    signs = [[1-t/u for u in thresholds] for t in ts]
    assert min(signs[0]) > 0 and min(signs[1]) < 0 < max(signs[1])
    for m in range(2*k):
        tv = 0
        for a in range(m+1):
            d = sum((v-w)*x**a*(1-x)**(m-a)
                    for x, v, w in zip(nodes, *weights))
            tv += abs(d)*comb(m, a)/2
        assert tv == (0 if m < 2*k-1 else 2**(m-1)/scale)
    print('K e', k, e, 'L', 2*k-1, 'high separation', tau,
          'TV at L', format(float(tv), '.10g'), 'change in high mass',
          format(float(ts[1]-ts[0]), '.10g'))


if __name__ == '__main__':
    joint()
    for cap in (2, 3, 4):
        for error in (F(1, 5), F(1, 100)):
            repeated(cap, error)
