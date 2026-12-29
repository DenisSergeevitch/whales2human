"""Can three separately paired searches suffice? Conditional exact recovery."""
from fractions import Fraction as F
from itertools import permutations, combinations
from math import prod, isqrt
import numpy as np

from replay import shift, make, determinant, I, one, inv, tables, same, swap


def trim(a):
    a = list(a)
    while a and not a[-1]:
        a.pop()
    return a


def multiply(a, b):
    out = [F(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def gcd(a, b):
    while b:
        while a and len(a) >= len(b):
            q = a[-1]/b[-1]
            for i in range(1, len(b)+1):
                a[-i] -= q*b[-i]
            a = trim(a)
        a, b = b, a
    return [v/a[-1] for v in a]


def poly_det(rows):
    ans = [F(0)]*7
    for i, j, k in permutations(range(3)):
        q = multiply(multiply(rows[0][i], rows[1][j]), rows[2][k])
        for t, x in enumerate(q):
            ans[t] += x if (j-i)%3 == 1 else -x
    return trim(ans)


def five(z, t, u):
    a, b, c, bc, d, bd, cd = np.array((1, t), object)@z@np.array((1, u), object)
    return np.array([a*bc-b*c, a*bd-b*d, a*cd-c*d, b*cd-c*bd, b*cd-d*bc], object)


def interpolate(f):
    p, q, r = f(0), f(1), f(-1)
    return np.array([p, (q-r)/2, (q+r)/2-p])


def axes(z):
    rows = interpolate(lambda t: interpolate(lambda u: five(z, t, u))).transpose(2, 1, 0)
    polynomials = [poly_det(r) for r in combinations(rows, 3)]
    common = []
    for poly in polynomials:
        common = gcd(common, poly)
    assert max(len(poly) for poly in polynomials) == 7  # degree 6 in these examples
    if len(common) != 3:
        return len(common)-1, None
    c, b, a = common
    v = b*b-4*a*c
    assert v > 0
    root = F(isqrt(v.numerator), isqrt(v.denominator))
    assert root**2 == v
    out = []
    for t in [(-b+root)/(2*a), (-b-root)/(2*a)]:
        candidates = rows@np.array([F(1), t, t*t])
        for u, w in combinations(candidates, 2):
            x, y, q = [u[i]*w[j]-u[j]*w[i] for i, j in [(1, 2), (2, 0), (0, 1)]]
            if x:
                assert x*q == y*y and not five(z, t, y/x).any()
                out.append((np.array([F(1), t]), np.array([F(1), y/x])))
                break
    assert len(out) == 2
    return 2, out


def moment(q):
    u = q/q[0]
    m = u[[1, 2, 4]]
    xy = m[0]*m[1]-u[3]
    xz = m[0]*m[2]-u[5]
    yz = m[1]*m[2]-u[6]
    assert min(xy, xz, yz) > 0
    return m, np.array([F(1), yz/xz, yz/xy]), xy


def calibrate(n):
    g = n[0]
    assert len(n) == 7 and g[0, 1] == g[1, 0] and g.sum() == 1
    z = np.array([inv(q)@g for q in n])
    degree, candidates = axes(z)
    assert degree == 2
    (r0, s1), (r1, s0) = candidates
    raw = np.column_stack([s0, s1])
    vi = raw@np.diag(inv(raw)@one)
    v = inv(vi)
    diag = [r0@z@vi[:, 0], r1@z@vi[:, 1]]
    (m0, h0, c0), (m1, h1, c1) = map(moment, diag)
    system = np.column_stack([h0, -h1])
    index = next(list(ix) for ix in combinations(range(3), 2) if determinant(system[list(ix)]))
    t0, t1 = inv(system[index])@(m0-m1)[index]
    b = m0-t0*h0
    assert np.array_equal(b, m1-t1*h1) and b.min() >= 1
    f0, f1 = t0**2*h0[1]/c0, t1**2*h1[1]/c1
    assert 0 < f0 < 1 and 0 < f1 < 1
    rows = np.array([r0*(1-f0)/diag[0][0], r1*(1-f1)/diag[1][0]])
    r = rows@vi
    f = I-r
    assert f[0, 0] == f0 and f[1, 1] == f1
    a = np.array([1-(I-rows@z[s]@vi/b[i])/f for i, s in enumerate([1,2,4])])
    return v, f, a, 1-1/b


def fill(x, row, col):
    assert row.sum() == col.sum()
    return np.array([[x, row[0]-x], [col[0]-x, row[1]-col[0]+x]])


def restore(n, central):
    g = n[0]
    v, f, a, alarm = calibrate(n)
    h = np.array([fill(x, g[:, j], g[j]) for j, x in enumerate(central)])
    d = (I-f)@v@inv(g)@h@inv(v)
    model = f, d, a, alarm
    assert min(f.min(), d.min(), a.min()) > 0 and a.max() < 1
    assert 0 <= alarm.min() <= alarm.max() < 1
    assert np.array_equal((f+d.sum(axis=0))@one, one)
    no, triple, exact = tables(model)
    assert np.array_equal(n, no[:7]) and np.array_equal(h, triple)
    return model


def signs(n, lag2):
    g = n[0]
    v, f, _, _ = calibrate(n)
    q = inv(g)@fill(lag2, g@one, one@g)
    p = I-inv(v)@(I-f)@v@(I-q)
    return determinant(p), determinant(q), determinant(g)


def caution():
    # Added after recovery. A three-way alarm interaction invisible on pairs.
    p = (F(1,10), F(1,5), F(1,4))
    prob = [prod(x if (1 << i) & m else 1-x for i, x in enumerate(p)) for m in range(8)]
    other = [q+F((-1)**j.bit_count(), 1000) for j, q in enumerate(prob)]
    assert min(other)>0 and sum(other)==1
    def quiet(weights, mask):
        return sum(q for j, q in enumerate(weights) if not j & mask)
    assert all(quiet(prob, mask)==quiet(other, mask) for mask in range(7))
    print('three-way interaction, withheld silence multiplier', other[0]/prob[0])


def tests():
    for name in ('primary', 'double'):
        count = 0
        for noise in (False, True):
            f, d, a, p = make(name, noise)
            for order in permutations(range(3)):
                model = f, d, a[list(order)], p[list(order)]
                n, h, found = tables(model)
                reduced = restore(n[:7], h[:, 0, 0])
                assert same(reduced, model) or same(reduced, swap(model))
                assert same((n, h, found), tables(reduced)) or same((n, h, found), tables(swap(reduced)))
                expected = (determinant(f+d.sum(axis=0)),
                            determinant(inv(I-f)@d.sum(axis=0)), determinant(n[0]))
                assert signs(n[:7], h[:, 0, 0].sum()) == expected
                count += 1
        print(name, 'recoveries with pairwise tables', count,
              'degree 6, gcd degree 2, withheld tables reproduced')
    ref = make('boundary')
    for delta in (F(-1, 1000), F(0), F(1, 1000)):
        model = shift(ref, delta)
        n, h, exact = tables(model)
        restored = restore(n[:7], h[:, 0, 0])
        assert same(restored, model) or same(restored, swap(model))
        assert same((n, h, exact), tables(restored)) or same((n, h, exact), tables(swap(restored)))
        assert signs(n[:7], h[:, 0, 0].sum())[0] == determinant(model[0]+model[1].sum(axis=0))
        print('boundary delta', delta, 'recovered, gcd degree 2, signs match')
    f, d, a, p = ref
    a[:] = F(1, 2)
    n = tables((f, d, a, p))[0][:7]
    try:
        calibrate(n)
    except (AssertionError, StopIteration):
        print('constant sensitivities, sufficient test failed')
    else:
        raise AssertionError('unexpected recovery')
    caution()


if __name__ == '__main__':
    tests()
