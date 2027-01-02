"""Exact two-copy scores from marked even/odd first returns.

Standard library only. Each 4 by 4 tensor product keeps two pieces of
the SAME word. Contract the middle indices to join them in time order.
No witness labels or hidden parameters enter the word expansion.
"""

from collections import Counter
from fractions import Fraction as Z
from itertools import product


def matrix(a, b, c, d):
    return ((a, b), (c, d))


I = matrix(1, 0, 0, 1)
ZERO = matrix(0, 0, 0, 0)
D = (0, 1)
SCORES = ((0, 1), (1, 0), (-1, 1))


def add(a, b, k=1):
    return tuple(tuple(x+k*y for x, y in zip(u, v)) for u, v in zip(a, b))


def mul(a, b):
    cols = list(zip(*b))
    return tuple(tuple(sum(x*y for x, y in zip(row, col)) for col in cols) for row in a)


def det(a):
    return a[0][0]*a[1][1]-a[0][1]*a[1][0]


def inv(a):
    (p, q), (r, s) = a
    return matrix(*(Z(x, det(a)) for x in (s, -q, -r, p)))


def weight(a, fractions):
    return matrix(*(a[i][j]*x for (i, j), x in zip(product(D, repeat=2), fractions)))


def kron(a, b):
    return tuple(tuple(a[i][j]*b[k][l] for j, l in product(D, repeat=2))
                 for i, k in product(D, repeat=2))


def join(tensor, bridge):
    return matrix(*(sum(tensor[2*i+k][2*j+l]*bridge[j][k]
                         for j, k in product(D, repeat=2))
                    for i, l in product(D, repeat=2)))


def laws():
    for a, b in product((Z(1, 5), Z(1, 2), Z(4, 5)), repeat=2):
        p = matrix(1-a, a, b, 1-b)
        for missing in ((1, 2, 0, 3), (3, 1, 2, 0), (1, 1, 1, 1)):
            f = weight(p, [Z(s, 4) for s in missing])
            retained = add(p, f, -1)
            for label in ((1, 3, 4, 2), (0, 5, 0, 5), (2, 2, 2, 2)):
                one = weight(retained, [Z(s, 5) for s in label])
                yield f, add(retained, one, -1), one

    # q = 0 with nonzero covariance. Two singular marks in the next case.
    for u, v in [((10, 10, 10, 10), (8, 5, 5, 2)), ((11, 9, 9, 11), (9, 6, 3, 2))]:
        p, one = (matrix(*(Z(x, 20) for x in entries)) for entries in (u, v))
        yield ZERO, add(p, one, -1), one
    # True period two. Then the same chain with one forced miss before a mark.
    yield ZERO, matrix(0, 1, 0, 0), matrix(0, 0, 1, 0)
    yield matrix(0, 1, 0, 0), ZERO, matrix(0, 0, 1, 0)


def first_returns(f, direct):
    even = mul(inv(add(I, mul(f, f), -1)), direct)
    odd = mul(f, even)
    assert min(min(row) for row in even+odd) >= 0
    return add(even, odd), add(even, odd, -1)


def paired(left, right, numerator):
    """Either K on both sides or K on both plus one Delta on either side."""
    k, diff = left
    h, delta = right
    t = kron(k, h)
    return add(add(t, kron(k, delta)), kron(diff, h)) if numerator else t


def audit(f, d0, d1):
    direct = add(d0, d1)
    p = add(f, direct)
    assert all(sum(row) == 1 for row in p) and p[0][1] > 0 and p[1][0] > 0
    assert min(min(row) for row in f+d0+d1) >= 0
    lam = det(p)
    q, signed_q = first_returns(f, direct)
    assert all(sum(row) == 1 for row in q)
    b = q[0][1]+q[1][0]
    assert b > 0
    w = Z(q[1][0], b), Z(q[0][1], b)
    B = add(I, q, -1)

    def expectation(y):
        return sum(u*sum(row) for u, row in zip(w, y))

    actual = [first_returns(f, d) for d in (d0, d1)]
    weights = []
    nonzero = 0
    for s0, s1 in SCORES:
        a, signed_a = (add(add(ZERO, u, s0), v, s1) for u, v in zip(*actual))
        ab, ba = mul(a, B), mul(B, a)
        h = expectation(mul(a, a))-expectation(a)**2
        if not weights:
            orientation = (h > 0)-(h < 0)

        def at(y, signed_y):
            # (I+C)Y and -2C(I-Q)Y. A check acts on an actual mark.
            diff = add(mul(signed_q, y), signed_y, -1)
            return add(y, signed_y), add(diff, diff)

        plain = at(a, signed_a)
        edge = at(ba, add(signed_a, mul(signed_q, a), -1))
        interior = [paired(plain, plain, yes) for yes in D]
        plus = [paired(edge, plain, yes) for yes in D]
        minus = [paired(plain, edge, yes) for yes in D]
        weights.append(h*h*det(a)**2)
        for n in (3, 5, 7):
            # det(I+C) = 4 / det(I+F) in two states.
            target = b**3*h**2*det(a)**(n-1)*(Z(4, det(add(I, f))))**n
            assert target >= 0
            for j in range(n+1):
                u, v = plus[j == n], minus[j == n]
                for i in reversed(range(n-1)):
                    t = interior[i < j]
                    u, v = mul(t, u), mul(t, v)
                first = mul(join(u, I), ba)
                second = join(v, ba)
                score = expectation(mul(ab, add(first, second, -1)))
                assert score == target*lam**j
                nonzero += score != 0
    assert bool(sum(weights)) == bool(orientation)
    return orientation, (lam > 0)-(lam < 0), nonzero, sum(weights[:2]) == 0 < weights[2]

def placements(n, j):
    """Expand literal paired slots, collecting their integer coefficients."""
    k = {'': 1, 'C': 1}
    delta = {'C': -2, 'CQ': 2}

    def slot(yes):
        counts = Counter()
        for u, v in ([(k, k), (k, delta), (delta, k)] if yes else [(k, k)]):
            for x, a in u.items():
                for y, b in v.items():
                    counts[x, y] += a*b
        return list(counts.items())

    seen = set()
    size, cost = set(), 0
    for blocks in product(*(slot(i < j) for i in range(n))):
        x = 'A'.join(pair[0] for pair, c in blocks)
        y = 'A'.join(pair[1] for pair, c in blocks)
        scale = 1
        for pair, c in blocks:
            scale *= abs(c)
        for a, b, d in product(('', 'Q'), repeat=3):
            for middle in (x+b+'A'+y+'A', x+'A'+b+'A'+y):
                word = 'A'+a+middle+d+'A'
                marks, gaps = 0, []
                for letter in word:
                    if letter == 'C':
                        gaps.append(marks)
                    else:
                        marks += 1
                assert len(gaps) == len(set(gaps)) <= 2*n
                assert not gaps or 0 < gaps[0] and gaps[-1] < marks
                seen.add(tuple(gaps))
                size.add(marks)
                cost += scale
    assert (min(size), max(size)) == (2*n+2, 2*n+5+j)
    assert cost == 16*14**j*4**(n-j)
    print('n', n, 'j', j, 'marks', min(size), max(size), 'distinct gap sets', len(seen),
          'score bound for three choices', len(SCORES)*cost)


if __name__ == '__main__':
    tests = [audit(*law) for law in laws()]
    print('laws', len(tests), 'covariance signs', sorted(Counter(t[0] for t in tests).items()))
    print('eigenvalue signs', sorted(Counter(t[1] for t in tests).items()))
    print('only third score', sum(t[3] for t in tests))
    print('checks', len(tests)*len(SCORES)*(4+6+8), 'nonzero', sum(t[2] for t in tests))
    for n in (3, 5):
        for j in range(n+1):
            placements(n, j)
