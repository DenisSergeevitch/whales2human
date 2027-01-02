"""Post hoc check of the span obstruction for the example in plan.md.

Generate full laws from the state matrices, then compare their differences
with the leading-coefficient formula. Standard library only.
"""
from fractions import Fraction as F
from itertools import product, combinations
from math import comb


I = (1, 0, 0, 1)
Q = (F(1, 2),)*4
M = (F(2, 5), F(1, 4), F(1, 4), F(1, 10))
A = ((F(-1, 32), F(1, 3)), (F(1, 16), F(2, 3)))
B = ((F(1, 64), F(8, 9)), (F(5, 32), F(1, 9)))


def subtract(u, v):
    return tuple(i-j for i, j in zip(u, v))


def evolve(row, matrix):
    a, b = row
    c, d, e, f = matrix
    return a*c+b*e, a*d+b*f


def law(lam, length, checked):
    """Outcome keys contain every mark and the ordered answers, 1 adjacent."""
    same = (F(1, 4)+lam)/2
    other = F(1, 4)-same
    miss = (same, other, other, same)
    operators = miss, subtract(I, miss)

    def extend(x, g, row):
        if len(x) == length:
            yield (x, g), sum(row)
            return
        candidates = ((g, row),)
        if len(x) in checked:
            candidates = [(g+(j,), evolve(row, d)) for j, d in enumerate(operators)]
        for answers, initial in candidates:
            for i, mark in enumerate((subtract(Q, M), M)):
                yield from extend(x+(i,), answers, evolve(initial, mark))

    out = dict(extend((), (), (F(1, 2), F(1, 2))))
    assert sum(out.values()) == 1 and min(out.values()) >= 0
    return out


def difference(length, checked):
    values = {}
    for sign, mix in ((1, A), (-1, B)):
        for lam, p in mix:
            for key, prob in law(lam, length, checked).items():
                values[key] = values.get(key, 0)+sign*p*prob
    return values


def moment(group, degree):
    return sum(weight*x**degree for x, weight in group)


def parity(n, odd):
    return [(F(2*j-1, 8*n+8), F(comb(n, j), 2**(n-1)))
            for j in range(odd, n+1, 2)]


def main():
    count = 0
    for length in range(1, 7):
        for k in range(3):
            for checked in combinations(range(1, length), k):
                result = difference(length, checked)
                assert not any(result.values())
                count += len(result)
    print('up to two checks, length <= 6, equal', count)
    for gaps in range(1, 5):
        result = difference(gaps+1, tuple(range(1, gaps+1)))
        assert not any(result.values())
        print('consecutive', gaps, 'equal', len(result))

    n = 3
    delta = moment(A, n)-moment(B, n)
    scale = delta * F(3, 20)**(2*n)
    tv = 2**(3*n-1) * abs(scale)
    for marks in ((1, 3, 5), (1, 2, 3, 5), (1, 3, 4, 5), (1, 2, 3, 4, 5)):
        result = difference(2*n, marks)
        for (x, g), actual in result.items():
            predicted = scale*(-1)**sum(x)
            for position, answer in zip(marks, g):
                if position % 2:
                    predicted *= (-1)**answer
                else:
                    predicted *= F(3 if answer else 1, 4)
            assert actual == predicted != 0
        assert sum(map(abs, result.values()))/2 == tv
        print('gaps', marks, 'different', len(result), 'TV', tv,
              'max abs', max(map(abs, result.values())))

    for r in range(2, 9):
        n = 2*r-1
        a, b = parity(n, 0), parity(n, 1)
        assert len(a) == len(b) == r
        assert min(x for x, _ in a) < 0 < min(x for x, _ in b)
        assert all(moment(a, j) == moment(b, j) for j in range(n))
        assert moment(a, n) != moment(b, n)
        print('parity r', r, 'first difference', n, 'minimum marks for this pair', 2*n)


if __name__ == '__main__':
    main()
