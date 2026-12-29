"""Exact endpoint constructions. Standard library only, no data inputs."""

from fractions import Fraction as R
from itertools import product
from math import comb

STATES = range(2)
CELLS = tuple(product(STATES, repeat=2))


def mat(f):
    return tuple(tuple(R(f(i, j)) for j in STATES) for i in STATES)


I = mat(lambda i, j: i == j)


def mul(a, b):
    return mat(lambda i, j: sum(a[i][k] * b[k][j] for k in STATES))


def diff(a, b):
    return mat(lambda i, j: a[i][j] - b[i][j])


def inv(a):
    d = a[0][0]*a[1][1] - a[0][1]*a[1][0]
    return mat(lambda i, j: (-1 if i != j else 1) * a[1-j][1-i] / d)


def diag(x, y):
    return mat(lambda i, j: (x, y)[i] if i == j else 0)


def Q(s):
    return mat(lambda i, j: 1 - s if i == j else s)


def tail(m, e):
    if m == 0:  # unlimited
        return R(0)
    assert m % 2 == 1
    return sum(comb(m, i)*e**i*(1-e)**(m-i) for i in range(m//2+1, m+1))


def limits(p, b):
    return max(R(0), (p-b)/(1-b)), min(R(1), p/(1-b))


def radius(s, p, b, perfect):
    lo, hi = limits(p, b)
    t, c = 2*s-1, 1/(2*s)
    if p < c:
        v = t*c - s*hi + (1-s)*lo
    elif perfect:
        v = lo-c
    else:
        v = t*(lo-c) - max(0, 2-3*s)*(hi-lo)/2
    return max(R(0), v)


def witness(s, p, b, perfect, baseline=False, step=R(0)):
    """Return miss matrix, two direct outcomes and posterior.
    step is the displacement beyond a zero true eigenvalue in rate units.
    """
    t, c, h = 2*s-1, 1/(2*s), 1-s
    lo, hi = limits(p, b)
    post, k = I, Q(s)
    if baseline:
        f = diag(1-p, 1-p)
    elif p < c:
        f = mat(lambda i, j: 1-s*(c+step)-h*lo if i == j else h*(c+step-lo))
    elif perfect or lo <= c:
        f = diag(1-c+step, 1-c+step)
    else:
        v = lo if 3*s >= 2 else hi
        f = diag(t*v+2*s*step, 1-v)
        post = ((t/s, h/s), (R(0), R(1)))
        k = ((R(0), R(1)), (s, h))
    rate = mul(diff(I, f), k)
    d = tuple(mat(lambda i, j: rate[i][a]*post[a][j]) for a in STATES)
    return f, d, post


def policy(x, p, b):
    """For each truth (no, yes), probabilities of blind error and
    of independent errors at the ceiling. The rest always tell truth.
    """
    lo, hi = limits(p, b)
    z = max(R(0), lo-x, x-hi)
    y = (abs(p-x)-z)/b if b else R(0)
    weights = ((z/(1-x), y/(1-x)), (R(0), R(0))) if x < p else (
        (R(0), R(0)), (z/x, y/x))
    assert all(min(w) >= 0 and sum(w) <= 1 for w in weights)
    no, yes = (a + b*g for a, g in weights)
    assert (1-x)*no + x*(1-yes) == p
    return weights


def verify(s, p, b, perfect, baseline=False, step=R(0)):
    f, d, post = witness(s, p, b, perfect, baseline, step)
    assert all(z >= 0 for a in (f, *d) for row in a for z in row)
    assert max(map(sum, f)) < 1
    z = mat(lambda i, j: d[0][i][j]+d[1][i][j])
    true = mat(lambda i, j: f[i][j]+z[i][j])
    assert all(sum(row) == 1 for row in true)
    assert min(true[0][1], true[1][0]) > 0
    eig = 1-true[0][1]-true[1][0]
    c, t = 1/(2*s), 2*s-1
    assert eig == (1-2*s*p if baseline else (2*s*step if p > c else -2*s*step))
    assert all(post[i][i] > post[1-i][i] for i in STATES)
    if perfect:
        assert post == I
    rate = mat(lambda i, a: sum(d[a][i]))
    k = mul(inv(diff(I, f)), rate)
    assert mul(post, k) == Q(s)
    for a in STATES:
        assert mul(inv(diff(I, f)), d[a]) == mat(lambda i, j: k[i][a]*post[a][j])
    direct = mul(post, rate)
    diff_sum = sum((1 if i != j else -1)*direct[i][j] for i, j in CELLS)
    assert 1-s*diff_sum/t == eig
    cost = R(0)
    for i, j in CELLS:
        w = Q(s)[i][j]
        x = direct[i][j]/w
        assert 0 <= x <= 1
        (a, _), (b1, _) = policy(x, p, b)
        cost += w*((1-x)*a+x*b1)/2
    bound = radius(s, p, b, perfect)
    if baseline:
        assert cost == 0
    elif step:
        assert bound <= cost <= bound+step
        assert eig*(1-2*s*p) < 0
    else:
        assert cost == bound
    return cost


def main():
    e = R(1, 5)
    sizes = 1, 3, 7, 15, 0
    params = [(R(j, 20), R(i, 24)) for j in range(11, 20)
              for i in range(1, 24) if 2*j*i != 20*24]
    print('s,p pairs', len(params))
    count, zero = 0, 0
    for s, p in params:
        for m in sizes:
            b = tail(m, e)
            verify(s, p, b, True, baseline=True)
            for perfect in (True, False):
                d = verify(s, p, b, perfect)
                count += 1
                zero += d == 0
                verify(s, p, b, perfect, step=R(1, 1000))
    print('equality checks', count, 'zero-cost ties', zero)
    print('strict reversals within an extra 1/1000', count)
    print('s=3/5 e=1/5, shares of all retained gaps')
    print('votes  tail      low both  high uncertain  high perfect')
    for m in sizes:
        s, b = R(3, 5), tail(m, e)
        z = b, radius(s, R(3, 4), b, True), radius(s, R(11, 12), b, False), radius(s, R(11, 12), b, True)
        print(f'{m or "inf":>5}', ' '.join(f'{float(v):.7f}' for v in z))
        if not m:
            print('exact unlimited', *(str(v) for v in z[1:]))


if __name__ == '__main__':
    main()
