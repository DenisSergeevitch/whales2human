"""Direct stationary and transform checks of the fixed-coverage family."""
from fractions import Fraction as F

STATES = (0, 1)


def transforms(p, q, d, means, ell):
    # Solve G = L D + L (I-D) G for each destination separately.
    rows = []
    for s in map(F, (0, '1/17', '1/2', 1, 7, 1000)):
        tr = ((1-p, p), (q, 1-q))
        l = [[tr[i][j]*(1+s*(1-means[i][j]))/(1+s+s*s*ell)
              for j in STATES] for i in STATES]
        a, b = 1-l[0][0]*(1-d[0]), l[0][1]*(1-d[1])
        c, h = l[1][0]*(1-d[0]), 1-l[1][1]*(1-d[1])
        for j in STATES:
            u, v = l[0][j]*d[j], l[1][j]*d[j]
            y = (v+c*u/a)/(h-c*b/a)
            x = (u+b*y)/a
            assert x > 0 and y > 0
            rows.append((x, y))
    return rows


def f(x):
    return x*(1-x)


def check(C, n):
    p = min(F(1, 2), 1-C)
    e = min(p, C)/n
    values, kernels = [], []
    w = (e/(2*C), 1-e/(2*C))
    for x, y, ell in [(p, e, f(e)), (e, p, f(e)*(1-f(p))/(1-f(e)))]:
        d = C*w[0]/x, C*w[1]/(1-x)
        a, b = (1-x)/(1-f(x)), x/(1-f(x))
        assert all(0 < z < 1 for z in (*d, a, b)) and a+b > 1
        pi = b/(a+b)
        assert pi == x and pi*d[0]+(1-pi)*d[1] == C
        values.append(pi*a+(1-pi)*b)
        mu = ((1-y, 1-e), (e, y))
        assert all(0 < ell <= f(z) for row in mu for z in row)
        kernels.append(transforms(a, b, d, mu, ell))
    assert kernels[0] == kernels[1]
    return values[0] - values[1]


def main():
    grid = [F(i, 20) for i in range(1, 20)] + [F(1, 1000), F(999, 1000)]
    for C in grid:
        upper = F(2, 3) if C <= F(1, 2) else 2*f(C)/(1-f(C))
        prev = F(0)
        for n in (2, 10, 100, 10000):
            gap = check(C, n)
            assert prev < gap < upper
            e = min(C, 1-C)/n
            assert upper-gap == 2*f(e)/(1-f(e))
            prev = gap
    # C=1 and positive pi force both retentions to be one. Check this
    # on an illustrative transition law, so G at zero must equal P.
    k = transforms(F(1, 4), F(1, 3), (1, 1), ((F(1, 2),)*2,)*2, F(1, 4))
    assert k[:2] == [(F(3, 4), F(1, 3)), (F(1, 4), F(2, 3))]
    print('21 coverage values, 84 pairs, 6 transform arguments each. C=1 check passed.')


if __name__ == '__main__':
    main()
