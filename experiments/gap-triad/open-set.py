"""T-4444. Independent algebra checks. Exact arithmetic, no external inputs."""
from fractions import Fraction as F
from itertools import product
from math import prod

ST = (0, 1)
AXES = ((1, 0), (0, 1), (1, 1))
I = (1, 0, 0, 1)


def mat(f):
    return tuple(f(i, j) for i in ST for j in ST)


def plus(a, b):
    return tuple(x+y for x, y in zip(a, b))


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b))


def compose(a, b):
    return mat(lambda i, j: sum(a[i*2+k]*b[k*2+j] for k in ST))


def tensor(*ms):
    return tuple(map(prod, zip(*ms)))


def det(a):
    return a[0]*a[3]-a[1]*a[2]


def inverse(a):
    z = det(a)
    return tuple(x/z for x in (a[3], -a[1], -a[2], a[0]))


def q(n, *entries):
    return tuple(F(i, n) for i in entries)


def kernels(P, F0, prob):
    """First observation after each state. Return G, J, U, V, M0, M1."""
    d = minus(P, F0)
    d0 = tensor(d, prob)
    r = inverse(minus(I, F0))
    m, m0 = compose(r, d), compose(r, d0)
    m1 = minus(m, m0)
    w0, w1 = m[2]/(m[2]+m[1]), m[1]/(m[2]+m[1])
    u = tuple(w0*mx[i]+w1*mx[2+i] for mx in (m0, m1) for i in ST)
    v = mat(lambda i, j: sum((m0, m1)[j][2*i:2*i+2]))
    return compose(u, v), compose(compose(u, m), v), u, v, m0, m1


def solve(rows):
    """Return signed determinant and solution of a square augmented system."""
    rows = [list(row) for row in rows]
    n, answer = len(rows), F(1)
    for i in range(n):
        k = next(k for k in range(i, n) if rows[k][i])
        if i != k:
            rows[i], rows[k] = rows[k], rows[i]
            answer *= -1
        z = rows[i][i]
        answer *= z
        rows[i] = [v/z for v in rows[i]]
        for k in range(n):
            if k != i:
                rows[k] = [a-rows[k][i]*b for a, b in zip(rows[k], rows[i])]
    return answer, tuple(row[-1] for row in rows)


def eval_five(m, left, right):
    basis = tuple(F(x*y) for x in left for y in right)
    y = {k: sum(tensor(v, basis)) for k, v in m.items()}
    equations = [y[1]*y[6]-y[2]*y[5], y[1]*y[6]-y[4]*y[3]]
    for i, j, k in [(1, 2, 4), (2, 1, 4), (4, 1, 2)]:
        equations.append(y[i]*y[7]-y[i+j]*y[i+k])
    return tuple(x*y[3] for x in basis)+tuple(equations)+(y[1]*y[2],)


def triad():
    P = q(20, 8, 12, 11, 9)
    F0 = tensor(P, q(10, 1, 2, 3, 4))
    rates = (q(10, 2, 3, 4, 7), q(10, 4, 8, 2, 5), q(10, 8, 6, 3, 2))
    g, j, u, v, m0, m1 = kernels(P, F0, q(10, 8, 2, 7, 3))
    assert det(g) == F(-737737, 103886775)
    hidden, raw = {}, {}
    for mask in range(1, 8):
        search = [r for i, r in enumerate(rates) if mask & (1 << i)]
        hidden[mask] = tensor(F0, *search)
        silent = tensor(F0, *(tuple(1-x for x in r) for r in search))
        z = compose(inverse(minus(I, silent)), minus(I, F0))
        n = compose(compose(u, z), v)
        raw[mask] = minus(compose(inverse(n), g), I)
    # Evaluation on the three projective points in each variable is
    # invertible for degree two. Four hidden rows are forced zeros.
    rows = []
    for left, right in product(AXES, repeat=2):
        test = eval_five(hidden, left, right)[4:9]
        if 0 not in left or 0 not in right:
            rows.append(test+(0,))
        else:
            assert not any(test)
    h, _ = solve(rows)
    assert h
    # Choose another interpolation grid on measured tables.
    measured = {k: tuple(sum((-1)**(1+a.bit_count())*raw[a][i]
                              for a in raw if a & k == a) for i in range(4))
                for k in raw}
    rows = [eval_five(measured, l, r) for l, r in
            product(((1, 0), (1, 1), (1, -1)), ((0, 1), (2, 1), (-1, 3)))]
    _, value = solve(rows)
    W = value[:4]
    expected = plus(compose(compose(inverse(v), inverse(minus(I, F0))), v), (-1, 0, 0, -1))
    assert W == expected
    rec = minus(I, compose(inverse(plus(I, W)), minus(I, compose(inverse(g), j))))
    assert det(rec) == det(P) == F(-3, 20)
    print("three-channel evaluation minor", h)
    print("recovered operator", *W, "lambda", det(rec))


class Band:
    """Closed rational enclosures."""
    def __init__(self, lo, hi=None):
        self.lo, self.hi = F(lo), F(lo if hi is None else hi)

    def wrap(self, v):
        return v if isinstance(v, Band) else Band(v)

    def __neg__(self):
        return Band(-self.hi, -self.lo)

    def __add__(self, other):
        b = self.wrap(other)
        return Band(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self+(-other)

    def __rsub__(self, other):
        return -self+other

    def __mul__(self, other):
        b = self.wrap(other)
        vals = [x*y for x in (self.lo, self.hi) for y in (b.lo, b.hi)]
        return Band(min(vals), max(vals))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = self.wrap(other)
        if b.lo <= 0 <= b.hi:
            raise ZeroDivisionError
        return self*Band(1/b.hi, 1/b.lo)


def transform(F0, a, b):
    data = []
    for j in ST:
        x, y = F0[j], F0[2+j]
        delta = x*y*(a[j]-a[2+j])*(b[j]-b[2+j])
        data.append((x*a[j]*b[j], y*a[2+j]*b[2+j], delta))
    (h, k, d), (r, s, e) = data
    t = (e-r)/s
    u = (h+t*k)/(h+t*k-t*d)
    return (u, u*t, 0, 1)


def pair(radius):
    def widen(seq):
        return tuple(Band(v-radius, v+radius) for v in seq) if radius else seq

    x, y = widen(q(1000, 503, 500))
    P = (1-x, x, y, 1-y)
    F0 = widen(q(40, 4, 8, 8, 5))
    p = widen(q(10, 8, 2, 7, 3))
    a, b = widen(q(10, 4, 2, 4, 8)), widen(q(10, 7, 2, 3, 8))
    B = transform(F0, a, b)
    F1 = minus(I, compose(B, minus(I, F0)))
    P1 = minus(I, compose(B, minus(I, P)))
    d, d1 = minus(P, F0), minus(P1, F1)

    def update(v, before, after):
        return tuple(z/w for z, w in zip(compose(B, tensor(v, before)), after))

    p1, a1, b1 = update(p, d, d1), update(a, F0, F1), update(b, F0, F1)
    tables = kernels(P, F0, p)
    if radius:
        probs = P+P1+F0+F1+d+d1+p+p1+a+b+a1+b1
        if not all(q.lo > 0 and q.hi < 1 for q in probs):
            return False
        if not all((r.lo > F(2, 3) if j % 2 == 0 else r.hi < F(1, 3))
                   for j, r in enumerate(p+p1)):
            return False
        if det(P).hi >= 0 or det(P1).lo <= 0 or det(tables[0]).lo <= 0:
            return False
        return B[0].lo > 0 and B[1].lo > 0

    assert det(P) == F(-3, 1000) and det(P1) == F(13, 4000)
    assert compose(B, tensor(a, b, F0)) == tensor(a1, b1, F1)
    backwards = transform(F1, a1, b1)
    assert compose(B, backwards) == I
    assert kernels(P1, F1, p1) == tables
    assert det(tables[0]) == F(281554845363, 56863189184750)
    # Derive four exact answer-pattern operators by solving first-step
    # recursions in increasing subset order, without inverting silence tables.
    def exact(bits1, bits2, f, d):
        step = {}
        for mask in range(4):
            step[mask] = tensor(f, *(tuple(v if mask & k else 1-v for v in values)
                                      for k, values in ((1, bits1), (2, bits2))))
        # Let phi[m] be the matrix summed over missed paths with exact OR m,
        # followed by any retained state transition d. First miss ORs bits.
        phi = {}
        for m in range(4):
            rhs = d if not m else (0,)*4
            stay = (0,)*4
            for hit, tail in product(range(4), repeat=2):
                if hit | tail != m:
                    continue
                if tail == m:
                    stay = plus(stay, step[hit])
                else:
                    rhs = plus(rhs, compose(step[hit], phi[tail]))
            phi[m] = compose(inverse(minus(I, stay)), rhs)
        return phi
    for v in [p, tuple(1-z for z in p)]:
        z = tensor(v, d)
        assert exact(a, b, F0, z) == exact(a1, b1, F1, compose(B, z))
    print("two-channel exact bit-pattern operators, both marks and inverse verified")
    return True


if __name__ == "__main__":
    triad()
    pair(F(0))
    for k in (3, 4):
        ok = False
        try:
            ok = pair(F(1, 10**k))
        except ZeroDivisionError:
            pass
        print("simultaneous radius", F(1, 10**k), "certified" if ok else "inconclusive")
        if ok:
            break
    assert ok
