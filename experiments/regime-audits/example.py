"""Exact constructions for the linked-gap test. No external inputs."""
from fractions import Fraction as F
from itertools import combinations, product
from math import log

I = (1, 0, 0, 1)
Q = (F(1, 2),)*4
H = (F(2, 5), F(1, 4), F(1, 4), F(1, 10))
A = ((-1, F(1, 3)), (2, F(2, 3)))
B = ((F(1, 2), F(8, 9)), (5, F(1, 9)))


def sub(x, y):
    return tuple(a-b for a, b in zip(x, y))


def prod(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h)


def components(theta, signal=H):
    lam = F(theta, 32)
    a, b = (F(1, 4)+lam)/2, (F(1, 4)-lam)/2
    miss = (a, b, b, a)
    r = sub(I, miss)
    marks = (sub(Q, signal), signal)
    direct = [prod(r, m) for m in marks]
    assert min(*miss, *direct[0], *direct[1]) >= 0
    p = tuple(sum(z) for z in zip(miss, *direct))
    assert p[0]+p[1] == p[2]+p[3] == 1
    assert min(p[1:3]) > 0 and p[0]+p[3]-1 == lam
    # Second summand means at least one missed start.
    for d, m in zip(direct, marks):
        assert sub(m, d) == prod(miss, m)
    return r, p, marks, direct


def events(theta, length, inspected):
    r, p, marks, direct = components(theta)
    out = {}
    total = 0
    for answers in product((0, 1), repeat=len(inspected)):
        checks = dict(zip(inspected, answers))
        for word in product((0, 1), repeat=length):
            u = v = F(1, 2)
            for i, x in enumerate(word):
                z = checks.get(i)
                op = marks[x]
                if z == 1:
                    op = direct[x]
                elif z == 0:
                    op = sub(op, direct[x])
                a, b, c, d = op
                u, v = u*a+v*c, u*b+v*d
            out[word, answers] = u+v
            total += u+v
    assert total == 1
    return out


def mixture(mix, n, inspected):
    out = {}
    for theta, weight in mix:
        for key, p in events(theta, n, inspected).items():
            out[key] = out.get(key, 0)+p*weight
    return out


def word_check():
    count = 0
    for n in range(1, 7):
        for k in range(min(n-1, 2)+1):
            for ix in combinations(range(1, n), k):
                a, b = (mixture(mix, n, ix) for mix in (A, B))
                assert a == b
                count += len(a)
    print('identical word and answer probabilities', count)
    a, b = (mixture(mix, 4, (1, 2, 3)) for mix in (A, B))
    assert a == b
    print('all three consecutive gaps on four marks still agree', len(a))
    a, b = (mixture(mix, 6, (1, 3, 5)) for mix in (A, B))
    key = max(a, key=lambda x: abs(a[x]-b[x]))
    assert a[key] != b[key]
    print('three checks, synthetic marks and answers', key)
    print('probabilities', a[key], b[key], 'difference', a[key]-b[key])


def bridge(theta):
    r, p, marks, direct = components(theta)
    for n in range(1, 10):
        total = mass = 0
        for seq in product((0, 1), repeat=n):
            chance = F(1, 2)
            for i, j in zip(seq, seq[1:]):
                chance *= p[2*i+j]
            v = sum(seq)
            score = sum(i != j for i, j in zip(seq, seq[1:]))-F(2*v*(n-v), n)
            mass += chance
            total += chance*score
        assert mass == 1
        assert total == 0 if n <= 2 else theta*total < 0
    return total


def powers(theta, mark=H):
    r, p, marks, direct = components(theta, mark)
    c = sub(prod(mark, Q), prod(Q, mark))
    u = prod(c, c)
    v = sub(u, prod(prod(c, sub(I, Q)), prod(r, c)))
    k = (sum(mark)/2)**2-sum(prod(mark, mark))/2
    for j in range(4):
        op = I
        for part in [u]*(4-j)+[v]*j:
            op = prod(op, part)
        assert sum(op)/2 == k**4*F(theta, 32)**j
    return k


def moments(mix, mark=H):
    values = [(F(theta, 32), w*powers(theta, mark)**4) for theta, w in mix]
    return [sum(w*x**j for x, w in values) for j in range(4)]


def report(label, mix):
    m0, m1, m2, m3 = moments(mix)
    det = m1*m3-m2*m2
    print(label, 'm0', m0, 'normalized', m1/m0, m2/m0, m3/m0,
          'normalized determinant', det/(m0*m0))
    if len(mix) == 2:
        h = m0*m2-m1*m1
        assert h > 0
        s, t = (m0*m3-m1*m2)/h, det/h
        for theta, w in mix:
            x = F(theta, 32)
            assert x*x-s*x+t == 0
        print('root sum and product', s, t)
    return det


def cost():
    _, m1, m2, m3 = moments(A)
    budgets = []
    for z in (F(-1, 32), F(2, 32)):
        test = m3-2*z*m2+z*z*m1
        scale = 27+18*abs(z)+3*z*z
        epsilon = abs(test)/(2*scale)
        budgets.append(2*log(120)/float(epsilon**2))
        print('vanish at', z, 'form %.8g, normalized half margin %.8g' %
              (test, epsilon))
    print('sufficient scale of independent windows per moment',
          '%.3g' % max(budgets))


if __name__ == '__main__':
    word_check()
    for theta, weight in A+B:
        print('lambda', F(theta, 32), 'k', powers(theta),
              'expected n=9 score %.9f' % bridge(theta))
    assert report('A', A) < 0 < report('B', B)
    mixed = tuple((x, w*F(999, 1000)) for x, w in B)+((-1, F(1, 1000)),)
    assert report('three values', mixed) > 0
    assert moments(A, (F(1, 4),)*4) == [0]*4
    print('invisible regime contributes zero')
    cost()
