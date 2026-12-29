"""Independently verify all design bounds from witnesses.json using rationals."""
from fractions import Fraction as F
from itertools import product
from json import loads
from math import comb, isqrt, prod
from pathlib import Path


SCALE = 10**12
TOL = F(1, 1000000)


def decimal(v, up=False, digits=9):
    """Round a nonnegative rational outward. No conversion to binary float."""
    assert v >= 0
    scale = 10**digits
    units = -(-v*scale//1) if up else v*scale//1
    return f'{units//scale}.{units%scale:0{digits}d}'


def penalty(m):
    if not m:
        return F(0), F(0)
    z = isqrt(6*SCALE*SCALE//m)
    assert z*z*m <= 6*SCALE*SCALE < (z+1)**2*m
    return F(z, SCALE), F(z+1, SCALE)


def split(coeffs, cut):
    """de Casteljau: coefficients before and after the cut, in their own coordinates."""
    a, left, right = coeffs, [], []
    while a:
        left.append(a[0])
        right.append(a[-1])
        a = [(1-cut)*x+cut*y for x, y in zip(a, a[1:])]
    return left, right[::-1]


def enclose(a, limit, depth=0):
    if max(map(abs, a)) <= limit:
        return 1
    if depth >= 28 or abs(a[0]) > limit or abs(a[-1]) > limit:
        raise ArithmeticError((depth, float(limit), float(max(map(abs, a)))))
    return sum(enclose(t, limit, depth+1) for t in split(a, F(1, 2)))


def prob(k, i, r):
    return comb(k, i)*r**i*(1-r)**(k-i)


def pair(k, frequencies):
    """Match all count probabilities for two proposed mixing laws."""
    a, b = [], []
    for r, value in frequencies.items():
        high, low = (1-r, r) if value > 0 else (r, 1-r)
        a.append((high, abs(value)))
        b.append((low, abs(value)))
    assert sum(w for _, w in a) == sum(w for _, w in b) == 1
    for i in range(k+1):
        assert sum(w*prob(k, i, u) for u, w in a) == sum(w*prob(k, i, u) for u, w in b)
    return sum(w for u, w in a if 2*u > 1)-sum(w for u, w in b if 2*u > 1)


def dual(k, e, paid, pts, penalty_lo):
    assert len(pts) and all(0 <= x <= e for x in pts)
    d = (k+1)//2
    if not paid:
        # Construct an exact annihilator on the proposed grid support.
        assert len(pts) == d+1
        xs = {p: 1-2*p for p in pts}
        w = {p: 1/(x*prod(x*x-y*y for y in xs.values() if y != x))
             for p, x in xs.items()}
        scale = sum(map(abs, w.values()))*(1 if sum(w.values()) > 0 else -1)
        w = {q: v/scale for q, v in w.items()}
        assert pair(k, w) == sum(w.values())
    else:
        w = pts
    a = sum(abs(v) for v in w.values())
    b = sum(abs(sum(y*(prob(k, i, r)-prob(k, k-i, r)) for r, y in w.items()))
            for i in range(d))
    if not paid:
        assert b == 0
    scale = max(F(1), a, b/penalty_lo if paid else 0)
    assert a <= scale and b <= scale*penalty_lo
    return sum(w.values())/scale


def majority(k, e, g):
    sign = [1 if 2*i < k else (0 if 2*i == k else -1) for i in range(k+1)]
    low = sum(v*prob(k, i, e) for i, v in enumerate(sign))
    assert 0 < low < 1 and g < low
    return 1-low+g, (1-low+2*g)/(1+low)


def verify(row):
    t, paid, k, grid, integers, knots = row
    e = F(t, 10)
    z = [F(v, SCALE) for v in integers]
    assert len(z) == (k+1)//2 and grid > 0
    g, h = penalty(paid//k)
    points = {e*j/grid: F(v, SCALE) for j, v in knots}
    assert len(points) == len(knots)
    lower = dual(k, e, paid, points, g)
    high = lower+TOL
    # Here i counts NO answers on an affected location. For i YES use signs[k-i].
    signs = z + ([F(0)] if k % 2 == 0 else []) + [-v for v in z[::-1]]
    R = max(map(abs, signs))
    controls, _ = split([v-1 for v in signs], e)
    # Independent endpoint evaluation from the binomial probabilities.
    assert controls[0] == signs[0]-1
    assert controls[-1] == sum((v-1)*prob(k, i, e) for i, v in enumerate(signs))
    nodes = enclose(controls, high-R*h)
    simple, scaled = majority(k, e, g)
    assert lower <= scaled <= simple
    return lower, high, simple, scaled, R, nodes


def analytic(t, k, lo, hi):
    x = 1-F(t, 5)
    if k <= 2:
        assert lo <= (1-x)/(1+x) <= hi
    elif k <= 4:
        # E = (M-m)/(M+m), m=x+x^2, M=2*((1+x+x^2)/3)^(3/2).
        m = x+x*x
        square = 4*((1+m)/3)**3
        assert (m*(1+lo))**2 <= square*(1-lo)**2
        assert (m*(1+hi))**2 >= square*(1-hi)**2


def limits():
    # Fixed rates, independent answers, versus shared randomness within a draw.
    e = F(1, 5)
    for k in range(1, 6):
        for u in (F(0), e, 1-e, F(1)):
            for i in range(k+1):
                mass = sum(prod(u if x else 1-u for x in word)
                           for word in product((0, 1), repeat=k) if sum(word) == i)
                assert mass == prob(k, i, u)
    assert (1-majority(3, e, 0)[0]) == 1-2*F(104, 1000)
    # Shared random outcome has the same one-answer marginals.
    assert e > F(104, 1000)
    print('probabilities verified for k=1..5, clean and affected extremes')
    print('three-vote majority error, independent vs copied', F(104, 1000), e)

def main():
    limits()
    cases = loads(Path(__file__).with_name('witnesses.json').read_text(encoding='utf-8'))
    pooled = {}
    for row in cases:
        key = tuple(row[:3])
        assert key not in pooled
        try:
            pooled[key] = verify(row)
        except Exception as exc:
            raise AssertionError(key) from exc
    groups = list(product((1, 2, 3), (0, 3000, 12000, 120000, 1200000)))
    assert set(pooled) == {(*g, k) for g in groups for k in range(1, 10)}
    print('verified', len(pooled), 'subintervals', sum(v[5] for v in pooled.values()))
    print('error_tenths paid k lower upper ordinary_lower scaled_lower R_upper')
    for key, (lo, hi, regular, scaled, r, _) in pooled.items():
        t, paid, k = key
        if not paid:
            analytic(t, k, lo, hi)
            if not k % 2:
                p, q = pooled[t, 0, k-1][:2]
                assert p <= hi and q >= lo
        print(t, paid, k, decimal(lo), decimal(hi, True), decimal(regular),
              decimal(scaled), decimal(r, True))
    print('error_tenths paid best_k upper best_scaled_k scaled_lower design_passes at 28/1, 0/1, 28/3, 0/3')
    targets = [F(count, 3109*cap) for cap in (1, 3) for count in (135, 211)]
    for t, paid in groups:
        a = {k: pooled[t, paid, k] for k in range(1, 10)}
        w = min(v[1] for v in a.values())
        ks = [k for k, v in a.items() if v[0] <= w]
        b = min(v[3] for v in a.values())
        js = [k for k, v in a.items() if v[3] <= b+F(2, SCALE)]
        status = ''.join('Y' if w+F(1, 100) < h else
                         'N' if w-TOL+F(1, 100) >= h else '?' for h in targets)
        print(t, paid, ','.join(map(str, ks)), decimal(w, True),
              ','.join(map(str, js)), decimal(b), status)
        if t == 2 and paid == 120000:
            print('planned 20% test', 'passed' if 5*w <= 4*b else
                  'failed' if 5*(w-TOL) > 4*(b+F(2, SCALE)) else 'unresolved')
            print('gain interval', decimal(1-w/b, digits=8),
                  decimal(1-(w-TOL)/(b+F(2, SCALE)), True, 8))


if __name__ == '__main__':
    main()
