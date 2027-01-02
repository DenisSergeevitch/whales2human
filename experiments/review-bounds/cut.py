"""T-4306. Check a critical common-answer cap using full bin laws and Taylor bounds.

Run without arguments for exact verification with the standard library.
--solve optionally rebuilds the two endpoint witnesses using NumPy and SciPy.
This post hoc check uses the frozen score from shared.json.
"""
from fractions import Fraction as F
import json
from math import comb, isqrt
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
LIMIT = F(135, 3109) - F(1, 100)
E = F(1, 5)
RATES = F(268947, 10**7), F(268948, 10**7)
S = 10**15


def penalty(k, up):
    """Bound sqrt(6/m) on the indicated side."""
    m = 120000 // k
    a = isqrt(6*S*S // m)
    assert a*a*m <= 6*S*S < (a+1)**2*m
    return F(a+int(up), S)


def law(k, u, rate):
    p = [(1-rate)*comb(k, i)*u**i*(1-u)**(k-i) for i in range(k+1)]
    p[0] += rate*(1-u)
    p[-1] += rate*u
    assert min(p) >= 0 and sum(p) == 1
    return p


def lower(k, cap, atoms):
    """A signed measure on both intervals bounds every choice of k+1 scores."""
    tv = target = F(0)
    bins = [F(0)]*(k+1)
    for u, rate, weight in atoms:
        assert 0 <= rate <= cap and (0 <= u <= E or 1-E <= u <= 1)
        tv += abs(weight)
        target += weight if u > F(1, 2) else -weight
        for i, p in enumerate(law(k, u, rate)):
            bins[i] += weight*p
    assert tv > 0
    return target / max(tv, sum(map(abs, bins)) / penalty(k, False))


def powers(z, rate):
    """Ordinary powers of the yes probability, indexed by increasing degree."""
    k = len(z)-1
    a = [F(0)]*(k+1)
    for i, value in enumerate(z):
        for j in range(k-i+1):
            a[i+j] += (1-rate)*value*comb(k, i)*comb(k-i, j)*(-1)**j
    a[0] += rate*z[0]
    a[1] += rate*(z[-1]-z[0])
    return a


def passes(z, cap, limit=LIMIT):
    """Enclose the absolute sign error on both intervals, allowing both cap endpoints."""
    bound = limit - penalty(len(z)-1, True)*max(map(abs, z))
    for rate in (F(0), cap):
        a = powers(z, rate)
        stack = [(F(0), E, -1), (1-E, F(1), 1)]
        while stack:
            l, r, sign = stack.pop()
            c, h = (l+r)/2, (r-l)/2
            # Exact coefficients of p(c+x) for |x| <= h.
            b = [sum(a[i]*comb(i, j)*c**(i-j) for i in range(j, len(a)))
                 for j in range(len(a))]
            b[0] -= sign
            if sum(abs(v)*h**j for j, v in enumerate(b)) < bound:
                continue
            if abs(b[0]) >= bound or h < F(1, 2**40):
                return False
            stack.extend([(l, c, sign), (c, r, sign)])
    return True


def search(k, cap, upper, limit=LIMIT):
    """Propose a feasible score or a lower witness. Rationals decide, not the solver."""
    import numpy as np
    from scipy.optimize import linprog

    grid = {(u, rate) for j in range(13) for u in (E*j/12, 1-E*j/12)
            for rate in (F(0), cap)}
    for _ in range(20):
        rows, rhs = [], []
        sites = sorted(grid)
        for u, rate in sites:
            p = list(map(float, law(k, u, rate)))
            for side in (-1, 1):
                rows.append([side*x for x in p]+[-1, 0])
                rhs.append(side if u > F(1, 2) else -side)
        for i in range(k+1):
            for side in (-1, 1):
                rows.append([side*int(i == j) for j in range(k+1)]+[0, -1])
                rhs.append(0)
        res = linprog([0]*(k+1)+[1, float(penalty(k, False))], rows, rhs,
                      bounds=(None, None), method='highs-ipm', options={
                          'primal_feasibility_tolerance': 1e-10,
                          'dual_feasibility_tolerance': 1e-10,
                          'ipm_optimality_tolerance': 1e-12})
        if not res.success:
            raise ArithmeticError(res.message)
        z = [F(round(float(x)*S), S) for x in res.x[:k+1]]
        m = res.ineqlin.marginals
        atoms = [(u, rate, F(round(float(m[2*i+1]-m[2*i])*S), S))
                 for i, (u, rate) in enumerate(sites)]
        atoms = [row for row in atoms if row[2]]
        if upper and passes(z, cap, limit):
            return list(map(str, z))
        if not upper and lower(k, cap, atoms) >= limit:
            return [list(map(str, row)) for row in atoms]
        for rate in (F(0), cap):
            derivative = [j*float(v) for j, v in enumerate(powers(z, rate)) if j]
            for root in np.polynomial.polynomial.polyroots(derivative):
                u = F(round(float(root.real)*S), S)
                if 0 <= u <= E or 1-E <= u <= 1:
                    grid.add((u, rate))
    raise ArithmeticError((k, cap, upper))


def main():
    if not __debug__:
        raise RuntimeError('Run without -O.')
    path = HERE / 'cut.json'
    if '--solve' in sys.argv:
        data = {'pass': search(9, RATES[0], True),
                'fail': [search(k, RATES[1], False) for k in range(1, 10)]}
        path.write_text(json.dumps(data, indent=1)+'\n', encoding='ascii', newline='\n')
    data = json.loads(path.read_text(encoding='ascii'))
    scores = list(map(F, data['pass']))
    assert len(scores) == 10 and passes(scores, RATES[0])
    assert len(data['fail']) == 9
    for k, atoms in enumerate(data['fail'], 1):
        assert lower(k, RATES[1], [list(map(F, a)) for a in atoms]) >= LIMIT
    print('refitted, k=1..9, pass at 2.68947%, fail at 2.68948%')
    original = json.loads((HERE/'shared.json').read_text(encoding='ascii'))
    rows = [r for pct, r in original if pct == 0 and r[:3] == [2, 120000, 9]]
    assert len(rows) == 1 and len(rows[0][4]) == 5
    half = [F(v, 10**12) for v in rows[0][4]]
    z = [-v for v in half]+half[::-1]
    assert passes(z, F(105576054, 10**10))
    p = law(9, E, F(105576055, 10**10))
    error = abs(1+sum(x*y for x, y in zip(z, p)))
    assert error+penalty(9, False)*max(map(abs, z)) >= LIMIT
    print('frozen k=9, pass at 1.05576054%, fail at 1.05576055%')


if __name__ == '__main__':
    main()
