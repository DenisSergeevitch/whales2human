"""Audit mixed quotas using paired word enumeration and exact integer matrices.

Run with Python 3.12 from this directory. The local compact module supplies
laws, first-return probabilities, matrix operations and the two-piece join.
"""

from collections import Counter
from functools import cache
from itertools import product
from math import comb, lcm

from compact import (I, ZERO, SCORES, Z, add, det, first_returns, join, kron,
                     laws, mul)


def power_weight(a, k):
    return tuple(tuple(v*k for v in row) for row in a)


def basis(first, delta=None, keep=True):
    """det X, det(X+Y), or their difference. Y has rank at most one."""
    parts = [(first, first)] if keep else []
    if delta:
        parts.extend(((first, delta), (delta, first)))
    out = Counter()
    for a, b in parts:
        for x, u in a.items():
            for y, v in b.items():
                out[x, y] += u*v
    return {pair: v for pair, v in out.items() if v}


plain = {'': 1}
k = {'': 1, 'C': 1}
letters = {
    '1': basis(plain),
    'H': basis(k),
    'L': basis(k, {'C': -2, 'CQ': 2}),                   # H lambda
    's': basis(plain, {'': -2, 'Q': 2}),
    'W': basis(k, {'': -2, 'Q': 2, 'C': -2, 'CQ': 2}),  # H s
    'Z': basis(k, {'': 2, 'Q': -2}, False),              # H (lambda-s)
    'P': basis(plain, {'R': -1, 'RQ': 1}),                # lambda
}


def reduce_pair(word):
    if 'CR' in word:
        assert word.count('CR') == 1
        return [(word.replace('CR', 'C'), 2), (word.replace('CR', 'R'), -1)]
    return [(word, 1)]


@cache
def block(name):
    """Join up to two slots before inserting any separating mark."""
    pairs = letters[name[0]]
    if len(name) == 2:
        total = Counter()
        for (u, v), a in pairs.items():
            for (x, y), b in letters[name[1]].items():
                for p, r in reduce_pair(u+x):
                    for q, s in reduce_pair(v+y):
                        total[p, q] += a*b*r*s
        pairs = {key: c for key, c in total.items() if c}
    for words in pairs:
        for word in words:
            assert all(x == 'Q' or y == 'Q' for x, y in zip(word, word[1:]))
    use = [max((x+y).count(letter) for x, y in pairs) for letter in 'QRC']
    return pairs, use


def recipes(t, j):
    if not t:
        yield 1, '', 'P'*j
    elif j <= t:
        yield 1, 'L'*j+'H'*(t-j), ''
    else:
        for i in range(t):
            yield comb(j, i), 'Z'*i+'W'*(t-i), 's'*(j-t)
        for i in range(j-t+1):
            yield comb(j-i-1, t-1), 'Z'*t, 'P'*i+'s'*(j-t-i)


def groups(n, t, short):
    g = max(n-t, t) if short else n
    return g+(g % 2 == 0)


@cache
def schedule(n, t, j, short):
    g = groups(n, t, short)
    terms = []
    for coeff, left, right in recipes(t, j):
        if short:
            overlap = min(len(left), len(right))
            names = [x+y for x, y in zip(left, right)]
            names.extend(left[overlap:]+right[overlap:])
        else:
            names = list(left+right)
        names += ['1']*(g-len(names))
        assert len(names) == g
        counts = [sum(v) for v in zip(*(block(x)[1] for x in names))]
        q, adjacency, parity = counts
        assert (not adjacency and parity <= 2*t or adjacency <= n-t and parity <= t)
        assert q <= j
        terms.append((coeff, tuple(names), j-q))
    return terms


def scores(f, d0, d1, s0, s1):
    """Input laws are synthetic. Compute moments from permitted transfers."""
    direct = add(d0, d1)
    lam = det(add(f, direct))
    q, signed_q = first_returns(f, direct)
    scored = add(add(ZERO, d0, s0), d1, s1)
    a, signed_a = (add(add(ZERO, x, s0), y, s1)
                   for x, y in zip(first_returns(f, d0), first_returns(f, d1)))
    b = q[0][1]+q[1][0]
    w = Z(q[1][0], b), Z(q[0][1], b)

    def expectation(y):
        return sum(u*sum(row) for u, row in zip(w, y))

    h = expectation(mul(a, a))-expectation(a)**2
    determinant = det(a)
    denominator = Z(4, det(add(I, f)))

    # Scale each one-mark transfer by the same integer. Pad shorter terms
    # to the same length, then divide once after combining a whole score.
    matrices = (q, signed_q, direct, a, signed_a, scored)
    scale = lcm(*(x.denominator for m in matrices for row in m for x in row))
    q, cq, dq, a, ca, da = [tuple(tuple(int(v*scale) for v in row) for row in m)
                            for m in matrices]
    B = add(power_weight(I, scale), q, -1)
    ab, ba = mul(a, B), mul(B, a)
    cba, dba = (add(power_weight(x, scale), mul(y, a), -1)
                for x, y in ((ca, cq), (da, dq)))

    @cache
    def piece(word, end):
        # End in A or B A. A pending question uses a following mark.
        y, c, r = (ba, cba, dba) if end else (a, ca, da)
        for letter in reversed(word):
            if letter == 'Q':
                y, c, r = mul(q, y), mul(cq, y), mul(dq, y)
            else:
                y = c if letter == 'C' else r
                assert y is not None
                c = r = None
        return y

    @cache
    def tensor(name, side):
        pairs, (limit, _, _) = block(name)
        out = ((0,)*4,)*4
        for (x, y), coeff in pairs.items():
            factor = coeff*scale**(limit-(x+y).count('Q'))
            pair = kron(piece(x, side == 1), piece(y, side == -1))
            out = add(out, pair, factor)
        return out

    @cache
    def word(names):
        plus, minus = tensor(names[-1], 1), tensor(names[-1], -1)
        for item in reversed(names[:-1]):
            step = tensor(item, 0)
            plus, minus = mul(step, plus), mul(step, minus)
        diff = add(mul(join(plus, I), ba), join(minus, ba), -1)
        return expectation(mul(ab, diff))

    for n in (3, 5, 7):
        for t in range(n+1):
            for short in (False, True):
                g = groups(n, t, short)
                weight = b**3*h**2*determinant**(g-1)*denominator**t
                assert weight >= 0
                for j in range(n+1):
                    terms = schedule(n, t, j, short)
                    actual = sum(c*scale**pad*word(seq) for c, seq, pad in terms)
                    assert actual == scale**(2*g+5+j)*weight*lam**j
                    yield n, short, int(actual != 0)


def main():
    all_tests, nonzero = Counter(), Counter()
    for law in laws():
        for s in SCORES:
            for n, short, positive in scores(*law, *s):
                all_tests[n, short] += 1
                nonzero[n, short] += positive
    for (n, short), count in sorted(all_tests.items()):
        bounds = [n+2*groups(n, t, short)+5 for t in range(n+1)]
        print('n', n, 'short', short, 'checks', count, 'nonzero', nonzero[n, short])
        print('length by t', *bounds)
    print('Total exact checks', sum(all_tests.values()))


if __name__ == '__main__':
    main()
