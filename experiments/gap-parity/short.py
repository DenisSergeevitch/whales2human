"""T-4317. Independent r=2 audit of the short parity-heavy construction.

Run here with python -B short.py. Read the ten words as printed in the
proof. Reuse the physical input laws, but none of the slot evaluators.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from compact import laws


def plus(a, b, scale=1):
    return tuple(x+scale*y for x, y in zip(a, b))


def times(a, b):
    x, y, z, t = a
    u, v, w, h = b
    return (x*u+y*w, x*v+y*h, z*u+t*w, z*v+t*h)


def det(a):
    x, y, z, t = a
    return x*t-y*z


def inverse(a):
    x, y, z, t = a
    return tuple(F(v, det(a)) for v in (t, -y, -z, x))


I = (1, 0, 0, 1)
NODES = (0, 1, -1, 2, -2)
# Recover the constant, linear and quadratic coefficients of a quartic.
WEIGHTS = [(1, 0, 0, 0, 0),
           (0, F(2, 3), -F(2, 3), -F(1, 12), F(1, 12)),
           (-F(5, 4), F(2, 3), F(2, 3), -F(1, 24), -F(1, 24))]


def read_words():
    words = []
    for line in Path(__file__).with_name('mixed-length.md').read_text(encoding='utf8').splitlines():
        if line.startswith('| AB'):
            a, b = [v.strip() for v in line.strip('|').split('|')]
            words.extend([(1, a), (-1, b)])
    assert len(words) == 10 and all(s.startswith('AB') and s.count('X') == 4 for _, s in words)
    return words


def placements(words):
    # Characters a,p request adjacency or parity. A and Q consume marks.
    # θ^i φ^d comes from K, 2B, -2CB or -2BRB. B can consume 0 or 1.
    variants = [(0, 0, ''), (0, 0, 'p'), (1, 0, ''), (1, 0, 'Q'),
                (0, 1, 'p'), (0, 1, 'pQ'),
                (1, 1, 'a'), (1, 1, 'aQ'), (1, 1, 'Qa'), (1, 1, 'QaQ')]
    checked = longest = 0
    seen = set()
    for ch in product(variants, repeat=4):
        i, d = (sum(x[k] for x in ch) for k in (0, 1))
        if (i, d) not in [(0, 0), (1, 0), (2, 0), (2, 1)]:
            continue
        # The largest exponent of s supplied by the initial B.
        extra = 3-i-d
        for _, seq in words:
            for pre in range(extra+2):
                replacements = iter(x[2] for x in ch)
                v = ''.join(next(replacements) if z == 'X' else z
                            for z in seq.replace('B', 'Q'*pre))
                gaps, marks = {}, 0
                for c in v:
                    if c in 'AQ':
                        marks += 1
                    else:
                        assert marks > 0 and marks not in gaps
                        gaps[marks] = c
                assert not gaps or max(gaps) < marks
                a, p = v.count('a'), v.count('p')
                assert (a == 0 and p <= 4) or (a == 1 and p <= 2)
                assert marks <= 11
                checked += 1
                seen.add((a, p))
                longest = max(marks, longest)
    assert longest == 11 and {(0, 4), (1, 2)} <= seen
    print('placements checked', checked, 'largest length', longest, 'checks', sorted(seen))


def audit(words, inputs):
    f, d0, d1 = (a[0]+a[1] for a in inputs)
    p = plus(plus(f, d0), d1)
    lam = det(p)
    r = plus(I, f, -1)
    q = times(inverse(r), plus(d0, d1))
    b = q[1]+q[2]
    w = F(q[2], b), F(q[1], b)
    M = times(inverse(r), d1)
    B = plus(I, q, -1)
    s = 2*det(q)-1
    C = times(inverse(plus(I, f)), r)
    K = plus(I, C)
    two = lambda v: plus(v, v)
    Y = {(x, y): times(plus(K, two(B), x), plus(I, times(r, B), -y))
         for x, y in product(NODES, repeat=2)}

    def mean(a):
        return w[0]*(a[0]+a[1])+w[1]*(a[2]+a[3])

    h = mean(times(M, M))-mean(M)**2
    # Within a regime the observed prefix B(I-2B)^p
    # equals s^p B. Check its physical matrix before scalar evaluation.
    prefix = B
    for degree in range(4):
        assert prefix == tuple(s**degree*c for c in B)
        prefix = times(prefix, plus(I, B, -2))

    # Scores are linear combinations of marks. No per-regime fit.
    for A in [M, plus(q, M, -1), plus(two(M), q, -1)]:
        expected = b**3*(mean(times(A, A))-mean(A)**2)**2*det(K)**2
        table = {}
        for (x, y), X in Y.items():
            L = dict(A=A, Q=q, B=B, X=X)
            total = 0
            for sign, seq in words:
                out = I
                for letter in seq:
                    out = times(out, L[letter])
                total += sign*mean(out)
            table[x, y] = total

        def coefficient(i, d):
            return sum(c*k*table[x, y]
                       for x, c in zip(NODES, WEIGHTS[i]) if c
                       for y, k in zip(NODES, WEIGHTS[d]) if k)

        v0, v1, v2 = coefficient(0, 0), coefficient(1, 0)/2, coefficient(2, 0)
        v3 = coefficient(2, 1)/2
        values = [v0, v0*s+v1, v0*s*s+2*s*v1+v2,
                  v0*s**3+3*s*s*v1+(2*s+1)*v2+v3]
        assert all(t == expected*lam**j for j, t in enumerate(values))
        if A == M:
            first = (lam, s, h, tuple(values))
    return first


def contrast(rows):
    x, y = next((x, y) for x, y in product(rows, repeat=2)
                if x[0] < 0 < y[0] and x[2] and y[2] and
                x[1] != y[1] and x[3][0] != y[3][0])
    # Choose mixture proportions to give a strictly positive first moment.
    a = y[3][1]/(y[3][1]-2*x[3][1])
    average = lambda l, r: a*l+(1-a)*r
    m = [average(l, r) for l, r in zip(x[3], y[3])]
    assert m[1] > 0 and m[0]*m[2] > m[1]**2
    # Recover the constant coefficient of the quadratic. It is the root product.
    root_product = (m[1]*m[3]-m[2]**2)/(m[0]*m[2]-m[1]**2)
    assert root_product == x[0]*y[0] < 0
    true = average(x[1]*x[3][0], y[1]*y[3][0])
    independent = average(x[1], y[1])*m[0]
    assert true != independent
    print('mean positive, root product', root_product, 'independent prefix fails')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    words = read_words()
    for i, weights in enumerate(WEIGHTS):
        for j in range(5):
            assert sum(x**j*w for x, w in zip(NODES, weights)) == (i == j)
    placements(words)
    rows = [audit(words, obj) for obj in laws()]
    sign = lambda a: (a > 0)-(a < 0)
    assert {sign(x[0]) for x in rows} == {sign(x[2]) for x in rows} == {-1, 0, 1}
    print('physical laws', len(rows), 'moment comparisons', 12*len(rows))
    contrast(rows)
