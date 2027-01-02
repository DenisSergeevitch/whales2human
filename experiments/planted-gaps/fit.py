"""T-4506. Exact endpoint tables for untreated and deliberately enlarged gaps.
Shared parameters and two-state operations adapted from T-4496.
"""
from fractions import Fraction as F
from itertools import product, permutations, combinations
from math import prod, isqrt
import numpy as np

one = np.array([F(1), F(1)], object)
I = np.diag(one)


def matrix(values, d):
    return np.array([F(q, d) for q in values], object).reshape(2, 2)


def determinant(q):
    return q[0, 0]*q[1, 1]-q[0, 1]*q[1, 0]


def inv(q):
    return np.array([[q[1, 1], -q[0, 1]], [-q[1, 0], q[0, 0]]])/determinant(q)


def pi(p):
    return np.array([p[1, 0], p[0, 1]])/(p[0, 1]+p[1, 0])


def make(name, noise=True):
    assert name in ('primary', 'double', 'boundary')
    f = matrix([8, 36, 33, 36], 200)
    P = matrix([8, 12, 11, 9], 20)
    label = matrix([8, 2, 7, 3], 10)
    if name == 'boundary':
        P = matrix([1]*4, 2)
    if name == 'double':
        f = matrix([736, 10, 10, 736], 1000)
        P = matrix([8, 2, 2, 8], 10)
        label = matrix([9, 5, 5, 1], 10)
    a = np.array([matrix(w, 10) for w in
                  ((2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2))])
    p = np.array([F(int(noise), b) for b in (10, 5, 4)])
    return f, np.array([(P-f)*k for k in (label, 1-label)]), a, p


def shift(model, delta):
    f, d, a, p = model
    b = 1/(1-p)
    b2 = b.copy()
    b2[0] += delta
    e = b[:, None, None]*(1-a)
    f2, d2 = f.copy(), d.copy()
    for i in range(2):
        v = f[i, i]
        m = (b-v*e[:, i, i])/(1-v)
        w = v*(m[0]-b2[0])/(m[0]-b[0])
        L = (1-w)/(1-v)
        f2[i, i], f2[i, 1-i] = w, L*f[i, 1-i]
        d2[:, i] *= L
        e[:, i, i] = m-(m-b2)/w
    return f2, d2, 1-e/b2[:, None, None], 1-1/b2


def same(x, y):
    return all(np.array_equal(u, v) for u, v in zip(x, y, strict=True))


def swap(model):
    f, d, a, p = model
    return f[::-1, ::-1], d[:, ::-1, ::-1], a[:, ::-1, ::-1], p



def contrast(P, n):
    w = pi(P)
    difference = F(0)
    for x in product(range(2), repeat=n):
        prob = w[x[0]]*prod(P[i, j] for i, j in zip(x, x[1:]))
        changes = sum(i != j for i, j in zip(x, x[1:]))
        shuffled = F(2*sum(x)*(n-sum(x)), n)
        difference += prob*(changes-shuffled)
    assert difference*determinant(P) < 0 or difference == determinant(P) == 0
    return difference



def expose(model, assigned=None):
    """Return G, H_x, quiet on ordinary intervals, quiet with one hidden mark x."""
    f, d, a, p = model
    assert len(p) == len(a) == 2
    assert min(f.min(), d.min(), a.min()) > 0 and a.max() < 1
    assert 0 <= p.min() <= p.max() < 1
    assert np.array_equal((f+d.sum(axis=0))@one, one)
    m = inv(I-f)@d
    u = pi(m.sum(axis=0))@m
    v = (m@one).T
    g, h = u@v, u@m@v
    n, y = [], []
    for i in range(2):
        loss = 1-(a[i] if assigned is None else assigned[i])
        t = inv(I-f*(1-a[i]))
        n.append((1-p[i])*u@t@(d@one).T)
        y.append((1-p[i])*u@t@(d*loss)@t@(d@one).T)
    return g, h, np.array(n), np.array(y)


def poly(a):
    a = list(a)
    while a and not a[-1]:
        a.pop()
    return a


def gcd(a, b):
    while b:
        while len(a) >= len(b):
            x = a[-1]/b[-1]
            for j in range(1, len(b)+1):
                a[-j] -= x*b[-j]
            a = poly(a)
        a, b = b, a
    return [x/a[-1] for x in a]


class Abstain(ValueError):
    pass


def roots(rows):
    """Common roots of the two by two minors of three quadratic forms."""
    degrees = []
    common = []
    for x, y in combinations(rows, 2):
        for i, j in combinations(range(3), 2):
            vals = np.convolve(x[i], y[j])-np.convolve(x[j], y[i])
            degrees.append(len(poly(vals))-1)
            common = gcd(common, poly(vals))
    if len(common) != 3:
        raise Abstain('common factor degree '+str(len(common)-1))
    assert max(degrees) == 4
    c, b, a = common
    w = b*b-4*a*c
    if w <= 0:
        raise Abstain('no distinct real roots')
    q = F(isqrt(w.numerator), isqrt(w.denominator))
    if q*q != w:
        raise Abstain('example solver needs rational roots')
    return np.array([[F(1), (-b+i*q)/(2*a)] for i in (-1, 1)])


def axes(E):
    # 3 x 2 x 2 x 2, k (including unweighted), label x, row, column.
    def weights(t, u):
        z = np.array([F(1), F(t)])@E@np.array([F(1), F(u)])
        return np.array([z[i, 0]*z[j, 1]-z[i, 1]*z[j, 0]
                         for i, j in combinations(range(3), 2)])
    def interp(fn):
        a, b, c = fn(0), fn(1), fn(-1)
        return np.array([a, (b-c)/2, (b+c)/2-a])
    coeff = interp(lambda t: interp(lambda u: weights(t, u)))
    return roots(coeff.transpose(2, 1, 0)), roots(coeff.transpose(2, 0, 1))


def fit(obs):
    g, h, n, y = obs
    if not determinant(g) or any(not determinant(q) for q in n):
        raise Abstain('singular')
    # Each D_x is observed through the same unknown left and right factors.
    E = np.array([inv(g)@h]+[inv(q)@v@inv(q)@g for q, v in zip(n, y)])
    Z = np.array([inv(q)@g for q in n])
    rows, cols = axes(E)
    raw = cols.T
    W = raw@np.diag(inv(raw)@one)
    matches = []
    for w in (W, W[:, ::-1]):
        d = rows@E@w
        # Ratios against the first label, cross-checked on the second.
        if d[0].min() <= 0:
            continue
        e = d[1:, 0]/d[0, 0]
        if e.min() <= 0 or not np.array_equal(d[1:, 1], d[0, 1]*e):
            continue
        r, z = rows@w, rows@Z@w
        if any(r[i, i] <= 0 or r[i, 1-i] >= 0 for i in range(2)):
            continue
        if any(not np.array_equal(z[:, i, 1-i], r[i, 1-i]*e[:, i, 1-i])
               for i in range(2)):
            continue
        m = np.array([z[:, i, i]/r[i, i] for i in range(2)])
        line = m-np.array([e[:, i, i] for i in range(2)])
        A = np.column_stack((line[0], -line[1]))
        if not determinant(A):
            raise Abstain('parallel lines')
        diag = inv(A)@(m[0]-m[1])
        b = m[0]-diag[0]*line[0]
        if min(diag) <= 0 or max(diag) >= 1 or b.min() < 1:
            continue
        L = np.diag((1-diag)/r.diagonal())
        model = I-L@r, L@d[0], 1-e/b[:, None, None], 1-1/b
        if model[2].min() <= 0:
            continue
        if same(expose(model), obs):
            matches.append(model)
    if len(matches) != 1:
        raise Abstain('solutions '+str(len(matches)))
    return matches[0]


def checks():
    for name in ('primary', 'double', 'boundary'):
        count = failures = 0
        for noise in ((False, True) if name != 'boundary' else (True,)):
            for delta in ((F(-1, 1000), F(0), F(1, 1000)) if name == 'boundary' else (F(0),)):
                f, d, a, p = shift(make(name, noise), delta)
                for order in permutations(range(3), 2):
                    model = f, d, a[list(order)], p[list(order)]
                    try:
                        out = fit(expose(model))
                        assert same(model, out) or same(swap(model), out)
                        count += 1
                    except Abstain as reason:
                        print('  abstain', name, noise, delta, order, reason)
                        failures += 1
        print(name, 'quartics on both sides, exact recoveries', count, 'abstentions', failures)
    f, d, a, p = make('boundary')
    for name, tests in [('constant', a[:2]*0+F(1, 2)), ('copies', a[[0, 0]])]:
        try:
            fit(expose((f, d, tests, p[:2])))
        except Abstain as reason:
            print(name, reason)
        else:
            print(name, 'recovered')


if __name__ == '__main__':
    checks()
