"""Exact, synthetic calibration checks following T-4245. Standard library only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from math import prod, isqrt
from runpy import run_path


def calibration(t, f, s):
    """Moments of independent responses to one common truth."""
    return tuple((1-t)*f**j+t*s**j for j in (1, 2, 3))


def roots(total, pair):
    z = total**2 - 4*pair
    d = F(isqrt(z.numerator), isqrt(z.denominator))
    assert d*d == z and d > 0
    return (total-d)/2, (total+d)/2


def triple(m):
    a, b, c = m
    assert b > a*a
    total = (c-a*b)/(b-a*a)
    return roots(total, total*a-b)


def double(u, v):
    a, b, _ = u
    x, y, _ = v
    assert a != x
    total = (b-y)/(a-x)
    return roots(total, total*a-b)


def worlds():
    # Q diagonal 1/4, off-diagonal 3/4. Gaps follow independent
    # geometric laws. z is the true indicator of no missed start.
    for den in (100, 1000, 1000000):
        e = F(1, den)
        y = F(2, 3)-e/6
        for err in (F(0), e/4, e):
            laws = []
            for p in (F(1, 2), y):
                t = (p-err)/(1-2*err)
                assert 0 < t < 1
                lam = 1-F(3, 2)*t
                assert (1-t)+t*F(1, 4) + t*F(3, 4) == 1
                assert 2*((1-t)+t*F(1, 4))-1 == lam
                m = calibration(t, err, 1-err)
                assert m[0] == p and triple(m) == (err, 1-err)
                assert 2*(m[0]-m[1]) == 2*err*(1-err)
                # Duplicate the same erroneous answer, disagreement vanishes.
                assert sum(prob for (a, b), prob in
                           {(0, 0): 1-p, (1, 1): p}.items() if a != b) == 0
                laws.append((lam, m))
            assert laws[0][0] == F(1, 4)
            assert laws[1][0] != 0 and (laws[1][0] < 0) == (err == e)
            assert double(laws[0][1], laws[1][1]) == (err, 1-err)
            print("bound", e, "error", err, "same observed level", y,
                  "second lambda", laws[1][0])


def repeats():
    # Two independent answers per gap need not identify the two
    # error rates when all groups have the same mean.
    u = calibration(F(1, 2), F(1, 4), F(3, 4))
    v = calibration(F(1, 5), F(3, 8), F(1))
    assert u[:2] == v[:2] and u[2] != v[2]
    print("first two moments agree", *u[:2], "third moments", u[2], v[2])
    # Post hoc stronger example. Two unknown error rates and a common
    # prevalence within a world. No pair of answers separates the worlds.
    w = calibration(F(9, 13), F(1, 8), F(2, 3))
    assert u[:2] == w[:2] and w[2] == F(79, 384)
    print("two-level example, triple positive", u[2], w[2])
    for t, expect in [(F(1, 2), (F(1, 4), F(7, 16))),
                      (F(9, 13), (-F(1, 26), F(23, 104)))]:
        qs = (-F(1, 2), -F(1, 8))
        assert tuple(1-t*(1-q) for q in qs) == expect
        for q in qs:
            same = (1+q)/2
            assert same/2-F(1, 4) == q/4 != 0
        print("retention", t, "eigenvalues", *expect)
    for den in (100, 1000, 1000000):
        d = F(1, den)
        p, b = F(9, 13), 6*(1-d)/13
        for sign in (-1, 1):
            z = F(3, 2)+sign*d/2
            t, f, s = z*z/(1+z*z), p-z*b, p+b/z
            assert 0 < f < d and 0 < 1-s < d
            assert calibration(t, f, s) == (p, p*p+b*b,
                p**3+3*p*b*b+b**3*(1/z-z))
            assert sign*(1-t*(1+F(4, 9))) < 0 < 1-t*(1+F(1, 8))
        print("matched doubles with both errors below", d)
    count = 0
    for i in range(10):
        for j in range(i+1, 11):
            f, s = F(i, 10), F(j, 10)
            levels = [calibration(F(k, 10), f, s) for k in range(11)]
            for m in levels[1:-1]:
                assert triple(m) == (f, s)
            for x, u in enumerate(levels):
                for v in levels[x+1:]:
                    assert double(u, v) == (f, s)
                    count += 1
    print("two-group inversions", count, "three-answer inversions", 55*9)


def signal():
    file = Path(__file__).resolve().with_name("example.py")
    module = run_path(str(file))
    a, b = [module["mixture"](module[name], 6, (1, 3, 5)) for name in ("A", "B")]
    delta = {k: a[k]-b[k] for k in a}
    tv = sum(map(abs, delta.values()))/2
    assert tv == F(6561, 8192000000)
    print("exact total variation", tv)
    for f, s in ((F(1, 100), F(99, 100)), (F(1, 10), F(9, 10)),
                 (F(1, 20), F(4, 5)), (F(1, 2), F(1, 2))):
        out = {}
        for (word, answer), diff in delta.items():
            for obs in product((0, 1), repeat=3):
                p = prod(((f, s)[x] if y else 1-(f, s)[x])
                         for x, y in zip(answer, obs))
                k = word, obs
                out[k] = out.get(k, 0)+p*diff
        assert all(out[k] == d*(s-f)**3 for k, d in delta.items())
        new = sum(map(abs, out.values()))/2
        print("false positive", f, "sensitivity", s,
              "contrast ratio", new/tv, "outcomes", len(out))


if __name__ == "__main__":
    worlds()
    repeats()
    signal()
