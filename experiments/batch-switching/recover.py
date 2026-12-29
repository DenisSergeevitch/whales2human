"""Count-only recovery on the rational fixtures in whole-plan.md."""
from collections import defaultdict
from fractions import Fraction as R
from itertools import product
from math import isqrt
from batches import L, examples, matrix, model, paths


def histogram(M, n):
    """Count all state-weighted paths without keeping their order."""
    w, _ = model(M)
    H = {(0,)*len(M): w}
    for _ in range(n):
        G = defaultdict(lambda: [R(0), R(0)])
        for c, row in H.items():
            for i, A in enumerate(M.values()):
                key = c[:i]+(c[i]+1,)+c[i+1:]
                for j in (0, 1):
                    G[key][j] += row[0]*A[0][j]+row[1]*A[1][j]
        H = G
    return {c: sum(v) for c, v in H.items()}


def means(H):
    n = sum(next(iter(H)))
    return tuple(sum(p*c[i] for c, p in H.items())/n
                 for i in range(len(next(iter(H)))))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def coefficient(H, f, order):
    """Elementary symmetric functions of centred values via Newton's identities."""
    mu = dot(f, means(H))
    z = [x-mu for x in f]
    acc = R(0)
    for c, p in H.items():
        a = dot(c, z)
        b = dot(c, [x*x for x in z])
        if order == 2:
            acc += p*(a*a-b)/2
        else:
            acc += p*(a**3-3*a*b+2*dot(c, [x**3 for x in z]))/6
    return acc


def rational_root(n, m, ratio):
    # The denominator of a rational root divides that of ratio.
    d = ratio.denominator
    lo, hi = R(-1), R(1)
    assert L(m, lo)/L(n, lo) <= ratio < L(m, hi)/L(n, hi)
    while (hi-lo)*d*d >= 1:
        x = (lo+hi)/2
        if L(m, x) < ratio*L(n, x):
            lo = x
        else:
            hi = x
    x = ((lo+hi)/2).limit_denominator(d)
    if L(m, x) != ratio*L(n, x):
        raise ValueError('This fixture check needs a rational eigenvalue')
    return x


def add(a, b, t=1):
    return tuple(x+t*y for x, y in zip(a, b))


def recover(H, G):
    """Use only the two histogram distributions. No known marks or hidden rows."""
    n, m = (sum(next(iter(A))) for A in (H, G))
    mu = means(H)
    assert means(G) == mu and n % 2 == 0 and n < m
    d = len(mu)
    E = [tuple(int(i == j) for j in range(d)) for i in range(d)]
    probes = E+[add(a, b) for i, a in enumerate(E) for b in E[:i]]
    pivot = next((f for f in probes if coefficient(H, f, 2)), None)
    if pivot is None:
        return None, None, [((p, R(0)), (R(0), R(0))) for p in mu]

    ratio = coefficient(G, pivot, 2)/coefficient(H, pivot, 2)
    k = rational_root(n, m, ratio)
    deriv = sum((m-j)*(j-1)*k**(j-2) for j in range(2, m))

    def g(f):
        return coefficient(H, f, 2)/L(n, k)

    def h(f):
        return coefficient(G, f, 3)/(g(f)*deriv)

    def diagonal(e, mean):
        if not deriv:
            assert k == -1
            return -mean
        t = next(t for t in (1, 2, 3) if g(add(pivot, e, t)))
        return k*mean + (h(add(pivot, e, t))-h(pivot))/t

    roots = []
    r = g(pivot)
    for e in E:
        b = g(add(e, pivot))-g(e)-r
        D = b*b-4*r*g(e)
        sq = R(isqrt(D.numerator), isqrt(D.denominator))
        assert sq*sq == D
        roots.append(sorted({(b-sq)/(2*r), (b+sq)/(2*r)}))
    for u in product(*roots):
        v = tuple(g(add(e, pivot))-g(e)-r-r*x for e, x in zip(E, u))
        if dot(u, pivot) == 1 and all(dot(f, u)*dot(f, v) == g(f) for f in probes):
            ops = [((p, x), (y, diagonal(e, p))) for e, p, x, y in zip(E, mu, u, v)]
            return k, pivot, ops
    raise ValueError('No real linear factorization on these fixtures')


def prediction(ops, word):
    p, q = R(1), R(0)
    for symbol in word:
        ((a, b), (c, d)) = ops[symbol]
        p, q = p*a+q*c, p*b+q*d
    return p


def reverse(M):
    w, _ = model(M)
    return {x: matrix(lambda i, j: w[j]*T[j][i]/w[i]) for x, T in M.items()}


def witness(M, pivot, ops):
    """Use the generating model only to supply endpoints for a feasibility check."""
    if pivot is None:
        return True
    mean = dot(pivot, (A[0][0] for A in ops))
    v = dot(pivot, (A[1][0] for A in ops))
    xs = sorted((dot(pivot, (sum(T[i]) for T in M.values()))-mean)/v for i in (0, 1))
    a, b = xs
    for x in xs:
        for ((p, u), (v, d)) in ops:
            mass, coord = p+x*v, u+x*d
            if mass < 0 or not a*mass <= coord <= b*mass:
                return False
    return a < 0 < b


def ternary():
    P = ((R(3, 4), R(1, 4)), (R(1, 2), R(1, 2)))
    return {x: matrix(lambda i, j: P[i][j] if (2 if i else j) == x else R(0))
            for x in range(3)}


def fixtures():
    total = 0
    for name, M0 in [*examples(), ('abc', ternary()), ('cba', reverse(ternary()))]:
        M = dict(enumerate(M0.values()))
        truth = {w: p for m in range(1, 8) for w, p in paths(M, m).items()}
        rev = {w[::-1]: p for w, p in truth.items()}
        answers = []
        for n, m in ((2, 3), (2, 4), (4, 7), (4, 8)):
            H, G = histogram(M, n), histogram(M, m)
            assert H == histogram(reverse(M), n) and G == histogram(reverse(M), m)
            k, pivot, ops = recover(H, G)
            assert k == model(M)[1] or (k is None and name == '0')
            predicted = {word: prediction(ops, word) for word in truth}
            assert predicted in (truth, rev)
            assert witness(M if predicted == truth else reverse(M), pivot, ops)
            answers.append('same' if predicted == truth else 'reversed')
            total += len(truth)
        assert (truth == rev) == (len(M) == 2)
        print(name, len(truth), *answers)
        if name == 'abc':
            print('a,b and b,a', truth[0, 1], truth[1, 0])
    print('ordered cell comparisons', total)


def invalid():
    """Valid short count tables with no nonnegative chronological law."""
    ops = [((R(1, 2), R(y, 2)), (R(y, 6), R(0))) for y in (-1, 1)]
    tables = {}
    for m in range(1, 5):
        H = defaultdict(R)
        for word in product((0, 1), repeat=m):
            p = prediction(ops, word)
            assert p >= 0
            H[m-sum(word), sum(word)] += p
        assert sum(H.values()) == 1
        tables[m] = H
    k, _, op = recover(tables[2], tables[4])
    impossible = prediction(op, (0, 1)*3)
    assert k == 0 and impossible < 0
    print('invalid model, length-six alternating word', impossible)


if __name__ == '__main__':
    fixtures()
    invalid()
