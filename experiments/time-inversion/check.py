"""Construct, invert and compare two-state laws with exact rational arithmetic."""

from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import infer as z

E = z.matrix((F(1, 2), F(1, 3), F(1, 6)), (F(1, 6), F(1, 3), F(1, 2)))
SWAP = z.matrix((0, 1), (1, 0))


def physical(law):
    p, (d, e), times = law
    assert min(d, e) > 0 and max(d, e) <= 1 and d != e
    assert min(min(row) for row in times) > 0
    assert all(min(row) > 0 and sum(row) == 1 for row in p) and z.det(p)
    u, v = p[0][1], p[1][0]
    pi = v/(u+v), u/(u+v)
    coverage = pi[0]*d+pi[1]*e
    return pi, coverage, 2*u*v/(u+v)


def forward(law, emission):
    """True renewal equations, then the joint measurements available to an observer."""
    p, d, times = law
    pi, coverage, _ = physical(law)
    w = z.diag(*(t*r/coverage for t, r in zip(pi, d, strict=True)))
    seen = z.diag(*d)
    missed = z.add(z.I, z.mul(-1, seen))
    t = z.matrix(*([p[i][j]*times[i][j] for j in range(2)] for i in range(2)))
    start = z.inv(z.add(z.I, z.mul(-1, z.mm(p, missed))))
    q = z.mm(start, p, seen)
    h = z.mm(start, t, z.add(seen, z.mm(missed, q)))
    slices = tuple(z.mm(z.tr(emission), w, q, z.diag(*col), q, emission)
                   for col in z.tr(emission))
    weighted = z.mm(z.tr(emission), w, h, emission)
    return slices, weighted


def observed(law):
    arrays = forward(law, E)
    p, (d, e), times = law
    other = z.mm(SWAP, p, SWAP), (e, d), z.mm(SWAP, times, SWAP)
    assert forward(other, z.mm(SWAP, E)) == arrays
    emission, _, a, b, bounds = z.recover(*arrays)
    assert emission == E
    return a, b, bounds


def build(alpha, beta, big_u, big_v, u, v, x):
    """Artificial input. Both off-diagonal means and their sum are fixed."""
    y = u+v-x
    d = x/(alpha*(big_u-x))
    e = y/(beta*(big_v-y))
    change = z.inv(z.matrix((1+alpha*d, -alpha*d), (-beta*e, 1+beta*e)))
    law = change, (d, e), z.matrix((x, v), (u, y))
    physical(law)
    return law


def transforms(law, a, b):
    """Coefficient identity for EVERY nonnegative Laplace frequency."""
    p, d, mean = law
    total = mean[0][0]+mean[1][1]
    assert total == mean[0][1]+mean[1][0]
    observed_part = z.diag(*d)
    miss_part = z.add(z.I, z.mul(-1, observed_part))
    # True transition transform (P + s X)/(1 + s total + s^2 length).
    length = z.det(b)/z.det(z.add(a, z.mm(z.inv(observed_part), miss_part)))
    x = z.matrix(*([p[i][j]*(total-mean[i][j]) for j in range(2)] for i in range(2)))
    assert length > 0
    for row in mean:
        for t in row:
            assert 0 < t < total and length <= t*(total-t)
    c = z.add(z.mm(observed_part, a), miss_part)
    g = z.mm(observed_part, b)
    assert z.mm(p, c) == z.I
    assert z.add(z.mm(p, g), z.mm(x, c)) == z.mul(total, z.I)
    assert z.mm(x, g) == z.mul(length, z.I)
    return length


def report(label, law, direction=None):
    a, b, _ = observed(law)
    _, cov, rate = physical(law)
    assert law in z.additive(a, b, cov)
    if direction:
        assert z.one_end(a, b, direction) == law
    ell = transforms(law, a, b)
    p, d, _ = law
    print(label, "P01 P10", p[0][1], p[1][0], "d", *d, "coverage", cov,
          "change", rate, "length", ell)
    return cov, rate


def compare(name, first, second, equal=True, directions=(None, None)):
    assert observed(first) == observed(second)
    print(name)
    c, r = report("first", first, directions[0])
    d, s = report("second", second, directions[1])
    assert (c == d) == equal
    a, b, _ = observed(first)
    if equal:
        assert set(z.additive(a, b, c)) == {first, second}
    print("absolute separation", abs(r-s), f"{float(abs(r-s)):.8f}")
    assert F(1, 20) < abs(r-s) < F(2, 3)
    return r, s


def examples():
    # The first member has waiting means constant along each row.
    pair = [build(F(-4), F(-12), F(3, 20), F(1, 5), F(1, 4), F(3, 4), x)
            for x in (F(3, 4), F(1, 4))]
    compare("Unknown direction", *pair, equal=False, directions=("origin", "destination"))
    pair = [build(F(-3), F(-12), F(3, 20), F(9, 20), F(1, 5), F(4, 5), x)
            for x in (F(1, 4), F(1, 2))]
    r, s = compare("Known coverage, negative eigenvalue", *pair)
    assert (r, s) == (F(5, 8), F(35, 146))
    pair = [build(F(6), F(1), F(3, 5), F(12, 5), F(1, 2), F(1, 2), x)
            for x in (F(1, 5), F(1, 2))]
    compare("Known coverage, positive eigenvalue", *pair)
    for k in (10, 100, 1000):
        e = F(1, k)
        family = [build(-2/(1-4*e/3), -F(3, 2)/e, e/2, (1-e)/2, e, 1-e, x)
                  for x in (e, F(1, 2))]
        r, s = compare(f"Sharp family e={e}", *family, directions=("destination", None))
        assert r == F(2, 3) and s == 2*e*(1-e)/(1-e*(1-e))
        assert physical(family[0])[1] == F(1, 2)
        if k == 10:
            eta, size = F(1, 10**9), 10**6
            assert abs(r-s) > F(1, 5)
            tv = 4*eta*(size-1)
            success = (1+tv)/2
            print("Finite sample TV <=", tv, "smaller success <=", success, float(success))
            assert success < F(4, 5)


def ticks():
    # A positive second eigenvalue, asymmetric transitions and unequal retention.
    p = z.matrix((F(4, 5), F(1, 5)), (F(3, 10), F(7, 10)))
    d = F(1, 2), F(3, 4)
    for kind in ("origin", "destination"):
        mean = z.matrix((1, 1), (2, 2))
        if kind == "destination":
            mean = z.tr(mean)
        law = p, d, mean
        a, b, bounds = observed(law)
        assert z.one_end(a, b, kind) == law
        report("Clock example "+kind, law, kind)
        for k in (10000, 1000, 100):
            tick = F(1, k)
            interval = z.rounding(a, b, bounds, tick, kind)
            if interval is None:
                print(tick, "abstain")
            else:
                lo, hi = interval
                assert lo <= physical(law)[2] <= hi
                print(tick, "enclosure in millionths", lo*10**6//1, -(-hi*10**6//1))


if __name__ == "__main__":
    examples()
    ticks()
