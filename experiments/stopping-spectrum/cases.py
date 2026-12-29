"""Reconstruct joint tables, check the spectral formula and test ideal panels."""
from fractions import Fraction as R
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard import classify, det, mix


def q(*values):
    return tuple(R(x, 100) for x in values)


def mul(a, b):
    return tuple(a[i]*b[j]+a[i+1]*b[j+2] for i in (0, 2) for j in (0, 1))


def inv(a):
    return tuple(x/det(a) for x in (a[3], -a[1], -a[2], a[0]))


def subtract(a, b):
    return tuple(x-y for x, y in zip(a, b))


def div(a, z):
    return tuple(x/z for x in a)


def direct(k):
    # First method. A report occurs only on a diagonal transition.
    eye, diag = q(100, 0, 0, 100), q(10, 0, 0, 10)
    f = subtract(k, diag)
    assert min(f) > 0
    r = subtract(eye, f)
    a = mul(inv(r), diag)
    start = ((a[0]+a[2])/2, (a[1]+a[3])/2)
    u = (start[0], 0, 0, start[1])
    h = mul(u, a)
    g = mul(u, diag)
    t = mul(h, a)
    return tuple(div(v, sum(h)) for v in (h, g, t))


def recursive(k):
    # Second method. Work backwards through the selected and unselected
    # marks. Solve for each starting state by scalar substitution.
    a, c, e, b = k
    r = R(1, 10)
    left, right = 1-a+r, 1-b+r

    def step(v, mark=None, gap=False):
        x, y = [r*t if mark is None or mark == i else R(0)
                for i, t in enumerate(v)]
        if gap:
            return x, y
        y = (y+e*x/left)/(right-e*c/left)
        return (x+c*y)/left, y

    def prob(marks, empty=False):
        v = (R(1), R(1))
        for i in reversed(range(len(marks))):
            v = step(v, marks[i], empty and i == 1)
        return sum(v)/2

    z = prob([None, None])
    return tuple(tuple(prob([i, j] if mode < 2 else [i, None, j], mode == 1)/z
                       for i, j in product(range(2), repeat=2)) for mode in range(3))


def test(name, k, goal):
    assert max(k[0]+k[1], k[2]+k[3]) <= 1
    h, g, t = direct(k)
    assert (h, g, t) == recursive(k)
    d = det(h)
    assert d != 0
    a, b, c = mix(g, h), mix(t, h), mix(g, t)
    tr = 2+(a*(b-d)-c*d)/(d*d)
    delta = tr-1+det(g)*det(subtract(h, t))/(d*d)
    assert (tr, delta) == (k[0]+k[3], det(k))
    unit = lcm(*(x.denominator for x in h+g+t))
    first = None
    for j in range(15):
        n = unit*10**j
        counts = [tuple(int(x*n) for x in row) for row in (h, g, t)]
        call = classify(*counts)
        if call != "abstain":
            assert call == goal
            if first is None:
                first = (n, call)
    if goal is not None:
        assert first
    print(name, "trace", tr, "det", delta, "unit", unit, "first", first)
    if name == "ambiguous":
        # Identical continued outcomes. Only the hidden destinations of
        # stopped steps differ. All three live completions dominate K.
        for cross in [35, 50, 60]:
            p = q(100-cross, cross, cross, 100-cross)
            s = tuple(x/y for x, y in zip(k, p))
            assert 0 < min(s) <= max(s) <= 1
            assert tuple(x*y for x, y in zip(p, s)) == k
            print("  det(P)", det(p), "same tables and continued steps")
    if name == "trace":
        print("  unit counts", *[tuple(int(x*unit) for x in row) for row in (h, g, t)])


if __name__ == "__main__":
    test("ambiguous", q(40, 20, 20, 40), None)
    test("trace", q(60, 15, 15, 60), "persistence")
    test("balanced", q(20, 70, 70, 20), "excess")
    test("capped", q(40, 58, 58, 40), "excess")
    test("open zero endpoint", q(20, 50, 58, 20), None)
    test("stochastic", q(60, 40, 40, 60), "persistence")
    for j in range(15):
        n = 10**j
        assert classify((n,)*4, (0,)*4, (n,)*4) == "abstain"
    print("singular control abstained throughout")
