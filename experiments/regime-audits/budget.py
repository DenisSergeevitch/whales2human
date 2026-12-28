"""Audit budget, check positions and finite information. Exact tests."""
from importlib.util import module_from_spec, spec_from_file_location
from fractions import Fraction as F
from math import comb, isqrt
from pathlib import Path

spec = spec_from_file_location("example", Path(__file__).with_name("example.py"))
ex = module_from_spec(spec)
spec.loader.exec_module(ex)


def split(n):
    def group(start):
        return [(F(2*i-1, 8*n+8), F(comb(n, i), 2**(n-1)))
                for i in range(start, n+1, 2)]
    return group(0), group(1)


def solve(rows):
    a = [row[:] for row in rows]
    for j in range(len(a)):
        v = a[j][j]
        assert v > 0
        a[j] = [x/v for x in a[j]]
        for k in range(len(a)):
            if k != j:
                a[k] = [x-a[k][j]*y for x, y in zip(a[k], a[j])]
    return [row[-1] for row in a]


def inertia(a):
    # Diagonalize by rational congruence, including a zero diagonal.
    signs = []
    while a:
        candidates = [i for i in range(len(a)) if a[i][i]]
        if not candidates:
            uv = [(i, j) for i in range(len(a)) for j in range(i)
                  if a[i][j]]
            if not uv:
                break
            u, v = uv[0]
            a[u] = [x+y for x, y in zip(a[u], a[v])]
            for row in a:
                row[u] += row[v]
            candidates = [u]
        k = candidates[0]
        v = a[k][k]
        rest = [i for i in range(len(a)) if i != k]
        signs.append(v > 0)
        a = [[a[i][j]-a[i][k]*a[k][j]/v for j in rest] for i in rest]
    return signs.count(False), signs.count(True)


def audit(atoms, r):
    assert sum(w for x, w in atoms) == 1
    k = ex.powers(32*atoms[0][0])
    for x, w in atoms:
        assert ex.powers(32*x) == k != 0
    m = [sum(w*k**(2*r)*x**j for x, w in atoms) for j in range(2*r)]
    d = len(atoms)
    mat = [m[i+1:i+1+r] for i in range(r)]
    signs = inertia(mat)
    assert signs == (sum(x < 0 for x, w in atoms),
                     sum(x > 0 for x, w in atoms))
    assert inertia([m[i:i+r] for i in range(r)]) == (0, d)
    coeff = solve([m[i:i+d]+[-m[i+d]] for i in range(d)])+[F(1)]
    for x, w in atoms:
        assert sum(c*x**j for j, c in enumerate(coeff)) == 0
    return m, signs


def comparison():
    for r in range(2, 9):
        n = 2*r-1
        left, right = split(n)
        a, sx = audit(left, r)
        b, sy = audit(right, r)
        assert a[:-1] == b[:-1] and a[-1] != b[-1]
        assert min(x for x, w in left) < 0 < min(x for x, w in right)
        print('r', r, 'first difference', n, 'inertias', sx, sy)
    a, b = split(4)
    left, x = audit(a, 4)
    right, y = audit(b, 4)
    assert left[:4] == right[:4] and left[4] != right[4]
    print('three checks can fail at three levels', x, y)
    assert audit([(F(-1, 8), F(1, 3)), (0, F(1, 3)),
                  (F(1, 8), F(1, 3))], 4)[1] == (1, 1)
    for count in range(1, 6):
        a, b = (ex.mixture(g, count+1, tuple(range(1, count+1)))
                for g in (ex.A, ex.B))
        assert (a == b) == (count <= 4)
        print('consecutive', count, 'compared', len(a), 'same', a == b)


def oracle(mix):
    p = [(F(1, 2)+F(theta, 16), w) for theta, w in mix]
    return [comb(3, j)*sum(w*t**j*(1-t)**(3-j) for t, w in p)
            for j in range(4)]


def power(x, n, unit, up):
    # x is a nonnegative bound in units of 1/unit.
    def multiply(i, j):
        return (i*j+(unit-1 if up else 0))//unit
    y = unit
    while n:
        if n % 2:
            y = multiply(x, y)
        x = multiply(x, x)
        n //= 2
    return y


def limits():
    for lam in (F(-1, 4), F(1, 4)):
        ex.components(lam*32)
    a, b = map(oracle, (ex.A, ex.B))
    assert sum(a) == sum(b) == 1
    print('oracle counts A', *a)
    print('oracle counts B', *b)
    print('oracle total variation', sum(abs(x-y) for x, y in zip(a, b))/2)
    unit = 10**32
    low = sum(isqrt(int(x*y*unit*unit)) for x, y in zip(a, b))
    high = low+4
    assert 0 < low < high < unit
    # TV >= 9/10 requires rho^(2N) <= 19/100.
    lo, hi = 0, 1
    while 100*power(low, 2*hi, unit, False) > 19*unit:
        hi *= 2
    while hi-lo > 1:
        n = (hi+lo)//2
        if 100*power(low, 2*n, unit, False) > 19*unit:
            lo = n
        else:
            hi = n
    assert 100*power(high, 2*hi, unit, True) <= 19*unit
    assert 100*power(low, 2*lo, unit, False) > 19*unit
    print('affinity %.12f, necessary window count' % (low/unit), hi)
    print('power before and at %.10f %.10f' %
          (power(low, 2*lo, unit, False)/unit,
           power(high, 2*hi, unit, True)/unit))


if __name__ == '__main__':
    comparison()
    limits()
