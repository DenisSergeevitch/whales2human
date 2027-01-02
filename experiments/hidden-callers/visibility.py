"""Exact checks for visibility.md. Kernels count omissions before the next report."""
from fractions import Fraction as Q


def mul(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def scale(a, v):
    return [[x*y for x, y in zip(row, v)] for row in a]


def ranks(mat):
    a = [list(row) for row in mat]
    r = 0
    for j in range(len(a[0])):
        i = next((i for i in range(r, len(a)) if a[i][j]), None)
        if i is None:
            continue
        a[r], a[i] = a[i], a[r]
        for i in range(r+1, len(a)):
            ratio = Q(a[i][j], a[r][j])
            a[i] = [x-ratio*y for x, y in zip(a[i], a[r])]
        r += 1
    return r


def verify(pi, t, capture, sign):
    n = len(pi)
    assert sum(pi) == 1 and all(0 < x <= 1 for x in capture)
    assert all(min(row) > 0 and sum(row) == 1 for row in t)
    assert mul([pi], t)[0] == pi
    assert all(pi[i]*row[j] == pi[j]*t[j][i] for i, row in enumerate(t) for j in range(n))
    v = scale(t, capture)
    missed = scale(t, [1-x for x in capture])
    gaps = [v]
    q = []
    power = t
    for _ in range(10):
        q.append(sum(pi[i]*row[i] for i, row in enumerate(power)))
        power = mul(power, t)
        gaps.append(mul(missed, gaps[-1]))
    a = sum(x*x for x in pi)
    assert sign*(a-q[0]) > 0 and all(sign*(b-q[0]) > 0 for b in q[1:])
    mass = [x*y for x, y in zip(pi, capture)]
    columns = [[v[i][k]*v[k][j] for k in range(n)] for i in range(n) for j in range(n)]
    print(n, 'states | transition rank', ranks(t), '| inverse-rate map rank', ranks(columns),
          '| coverage', sum(mass), '| true switch', 1-q[0], '| excess', a-q[0])
    return mass, gaps


def run():
    pi = [Q(1, 3)]*3
    b = [[1, 0], [Q(1, 2), Q(1, 2)], [0, 1]]
    assert ranks(b) == 2 and len(set(map(tuple, b))) == 3
    for sign in (-1, 1):
        u = (1, -2, 1)
        t = [[Q(1, 3)-Q(sign*x*y, 24) for y in u] for x in u]
        assert mul(t, b) == [mul([pi], b)[0]]*3
        verify(pi, t, [Q(1, 2)]*3, sign)
    for u in ((-1, 0, 1), (-1, -1, 2)):
        t = [[Q(1, 3)+Q(x*y, 12) for y in u] for x in u]
        verify(pi, t, [Q(1, 2)]*3, -1)
    u = (1, 1, -1, -1)
    w = (0, 0, 1, -1)
    seen = []
    for delta in (0, 2, 3):
        pi = [Q(4-delta, 16), Q(4+delta, 16), Q(1, 4), Q(1, 4)]
        sign = 1 if delta == 0 else -1
        t = [[p*(1+Q(u[i]*u[j], 64)-Q(17*w[i]*w[j], 512))
              for j, p in enumerate(pi)] for i in range(4)]
        capture = [1/(16*p) for p in pi]
        assert sum(p*(p-row[i]) for i, (p, row) in enumerate(zip(pi, t))) == Q(2-delta**2, 8192)
        seen.append(verify(pi, t, capture, sign))
    assert seen[0] == seen[1] == seen[2]
    print('Four states | identical report masses and gap kernels for 0 to 10 omissions')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run()
