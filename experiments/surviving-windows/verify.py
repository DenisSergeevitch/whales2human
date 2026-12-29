"""Physical-coordinate replay for T-4405. No field data or random sampling."""
from fractions import Fraction as R
from itertools import product
from math import lcm
from pathlib import Path
import runpy

api = runpy.run_path(str(Path(__file__).with_name("recover.py")))
I = (1, 0, 0, 1)
ZERO = (0, 0, 0, 0)
HALF = (R(1, 2), R(1, 2))


def mat(fn):
    return tuple(fn(i, j) for i in range(2) for j in range(2))


def mul(x, y):
    return mat(lambda i, j: sum(x[2*i+k]*y[2*k+j] for k in (0, 1)))


def inv(m):
    a, b, c, d = m
    return tuple(R(v)/(a*d-b*c) for v in (d, -b, -c, a))


def plus(x, y):
    return tuple(a+b for a, b in zip(x, y))


def minus(x, y):
    return tuple(a-b for a, b in zip(x, y))


def scale(a, x):
    return tuple(a*v for v in x)


def rows(m):
    return m[0]+m[1], m[2]+m[3]


def sym(total, q):
    return mat(lambda i, j: (total+(-1)**(i+j)*q)*R(1, 2))


def from_basis(a, b, c, d):
    return mat(lambda i, j: (a+(-1)**j*b+(-1)**i*c+(-1)**(i+j)*d)*R(1, 2))


def true_label(k):
    return (0, k[1], 0, k[3])


def mechanism(f, d1, d0, p, initial=HALF):
    k = plus(f, plus(d0, d1))
    assert min(*f, *d1, *d0) >= 0 and min(p) > 0
    assert sum(initial) == 1 and min(initial) >= 0 and rows(p) == (1, 1)
    survival = tuple(R(x)/y for x, y in zip(k, p))
    assert 0 < min(survival) and max(survival) <= 1
    assert max(rows(f)) < 1
    # Sum all hidden miss counts by first-step recurrence.
    free = tuple(mul(inv(minus(I, f)), d) for d in (d0, d1))
    op = {None: free, 1: (d0, d1), 0: tuple(mul(f, m) for m in free)}
    for y in (0, 1):
        assert plus(op[1][y], op[0][y]) == op[None][y]

    def word(bits, gaps):
        x, y = initial
        for bit, gap in zip(bits, (None,)+gaps, strict=True):
            a, b, c, d = op[gap][bit]
            x, y = x*a+y*c, x*b+y*d
        return x+y

    return word, k, p, survival


def tables(model):
    word = model[0]
    h = mat(lambda i, j: word((i, j), (None,)))
    g = mat(lambda i, j: word((i, j), (1,)))
    t = mat(lambda i, j: sum(word((i, u, j), (None, None)) for u in (0, 1)))
    return tuple(scale(1/sum(h), m) for m in (h, g, t))


def check(name, model, singular=False):
    _, k, p, survival = model
    h, g, t = tables(model)
    d, tr, de = api["invariants"](h, g, t)
    lam = p[0]+p[3]-1
    assert (d == 0) == singular
    if not singular:
        b = api["similar"](h, g, t)
        assert b[0]+b[3] == tr/(d*d) == k[0]+k[3]
        assert b[0]*b[3]-b[1]*b[2] == de/(d*d) == k[0]*k[3]-k[1]*k[2]
        if survival[0]*survival[3] == survival[1]*survival[2]:
            assert (de > 0)-(de < 0) == (lam > 0)-(lam < 0)
    print(name, "lambda", lam, "det H", d, "reach", sum(t),
          "det K from tables", de/(d*d) if d else "unknown")
    return h, g, t


def panel(tables, want):
    base = lcm(*(x.denominator for m in tables for x in m))
    first = None
    for j in range(11):
        n = base*10**j
        counts = tuple(tuple(int(x*n) for x in m) for m in tables)
        result = api["inspect"](*counts)
        assert result in ("abstain", want)
        if result != "abstain" and first is None:
            first = n
    print("base", base, "first direction on grid", first)


def lengths(a):
    f = scale(R(1, 5), I)
    d = scale(R(4, 5)*a, sym(1, R(-1, 2)))
    p = scale(1/(R(1, 5)+R(4, 5)*a), plus(f, d))
    return mechanism(f, true_label(d), minus(d, true_label(d)), p)


def same_pool(g):
    f = sym(R(1, 4), g)
    q = sym(R(1, 2), R(-1, 8))
    m = from_basis(R(1, 4), R(1, 32), R(1, 32), 0)
    d1, d0 = [mul(minus(I, f), a) for a in (m, minus(q, m))]
    p = scale(R(8, 5), plus(f, plus(d0, d1)))
    return mechanism(f, d1, d0, p)


def two_marks(q):
    p = sym(1, q)
    m = from_basis(R(1, 2), R(1, 16), R(1, 16), 0)
    return mechanism(ZERO, scale(R(3, 4), m), scale(R(3, 4), minus(p, m)), p)


def compare_words(models, limit, normalize=True):
    checked = 0
    for n in range(1, limit+1):
        outcomes = []
        for word, *_ in models:
            x = [word(bits, gaps) for bits in product(range(2), repeat=n)
                 for gaps in product(range(2), repeat=n-1)]
            if normalize:
                x = scale(R(1)/sum(x), x)
            outcomes.append(tuple(x))
        assert outcomes[0] == outcomes[1]
        checked += len(outcomes[0])
    print("joint word and full answer cells matched", checked)


def examples():
    length_pair = [lengths(a) for a in (R(1, 4), R(3, 4))]
    left, right = [check("denominator", m) for m in length_pair]
    assert left[:2] == right[:2] and scale(3, left[2]) == right[2]
    compare_words(length_pair, 5)
    panel(left, "positive")
    panel(right, "negative")
    pooled_pair = [same_pool(g) for g in (0, R(1, 4))]
    first, second = [check("pooled", m) for m in pooled_pair]
    assert first[0] == second[0] and first[2] == second[2]
    assert first[1] != second[1] and sum(first[1]) == sum(second[1])
    short = [two_marks(q) for q in (R(-1, 4), R(1, 4))]
    a, b = [check("two marks", m) for m in short]
    assert a[:2] == b[:2] and a[2] != b[2] and sum(a[2]) == sum(b[2])
    compare_words(short, 2, False)
    panel(check("neutral", two_marks(0)), "abstain")

    p = sym(1, R(1, 4))
    half = scale(R(3, 8), p)
    singular = mechanism(ZERO, half, half, p)
    panel(check("singular", singular, True), "abstain")
    # Directed transition-dependent continuation with row and column factors.
    p = (R(1, 4), R(3, 4), R(2, 3), R(1, 3))
    k = mat(lambda i, j: p[2*i+j]*(R(3, 4), R(2, 3))[i]*(R(4, 5), R(3, 5))[j])
    f = mat(lambda i, j: k[2*i+j]*R(1+i+j, 8))
    d = minus(k, f)
    d1 = mat(lambda i, j: d[2*i+j]*R(1+5*j+i, 8))
    check("separable", mechanism(f, d1, minus(d, d1), p, (R(1, 3), R(2, 3))))

    # K rows sum to 1/2. Keep the whole recording law unchanged.
    k = sym(R(1, 2), R(-1, 8))
    incompatible = [mechanism(ZERO, true_label(k), minus(k, true_label(k)),
                              sym(1, q)) for q in (R(-1, 4), R(1, 4))]
    a, b = [check("unrestricted", m) for m in incompatible]
    assert a == b
    compare_words(incompatible, 5, False)


if __name__ == "__main__":
    examples()
