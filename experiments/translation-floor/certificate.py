"""An exact upper bound for a necessary distance from a system of quadratic inequalities."""

import json
import sys
from fractions import Fraction as F
from math import isqrt, lcm
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import observations as obs

C, V = 1500, 5
EPS = F(13, 100000)


def ellipsoid(weights, scale=10**10):
    """The inverse projection matrix, rounded down in semidefinite order."""
    n = len(weights)
    assert n > 0 and all(type(w) is int and w > 0 for w in weights)
    # Exact integrals of 1, (1-2s) and (1-2s)^2 within each constant bin.
    k = F(sum(weights), n * n)
    a = b = d = F(0)
    for i, w in enumerate(weights):
        v = F(n - 2 * i - 1, n)
        a += k / w
        b += k * v / w
        d += k * (v * v + F(1, 3 * n * n)) / w
    det = a * d - b * b
    assert a > 0 and det > 0
    exact = d / det, -b / det, a / det
    small = tuple(F(round(scale * x) - q, scale) for x, q in zip(exact, [1, 0, 1], strict=True))
    u, v, w = (x - y for x, y in zip(exact, small, strict=True))
    assert u >= 0 and w >= 0 and u * w >= v * v
    return small


def pd(matrix):
    """Bareiss elimination. Check all leading minors of a common integer multiple."""
    n = len(matrix)
    assert n and (matrix == matrix.T).all()
    assert all(type(x) in (F, int) for x in matrix.flat)
    den = lcm(*(x.denominator for x in matrix.flat))
    a = [[x.numerator * (den // x.denominator) for x in row] for row in matrix]
    prev = 1
    for i in range(n):
        pivot = a[i][i]
        assert pivot > 0, ("nonpositive leading minor", i + 1)
        for j in range(i + 1, n):
            for k in range(i + 1, n):
                a[j][k], rem = divmod(pivot * a[j][k] - a[j][i] * a[i][k], prev)
                assert not rem
        prev = pivot
    return n


def events(pairs, pressure, proposal, r, error=obs.TOL):
    start = pairs[139].a.when()
    lo = max(x[0][0] for x in pressure) - start
    hi = min(x[-1][0] for x in pressure) - start
    ids = proposal["ids"]
    assert ids == sorted(set(ids)) and 139 in ids
    assert all(type(i) is int and 0 <= i < len(pairs) for i in ids)
    assert not pairs[139].credited and pairs[139].a.line == 2186 and pairs[139].b.line == 2473
    nodes = []
    for j in ids:
        pair = pairs[j]
        assert pair.credited == (j != 139)
        a, b = [t - start for t in pair.ends(error)]
        earliest = min(x.when(-error) - start for x in [pair.a, pair.b])
        latest = max(x.when(error) - start for x in [pair.a, pair.b])
        # A credited emission can precede its A arrival by at most R/(c-V).
        assert lo < earliest - r / (C - V) < latest < hi
        t = (a + b) / 2 if j == 139 else a - r / C
        nodes.append((t, j, b - a))
    nodes.extend((F(t), -i, F(0)) for i, t in enumerate(proposal["floors"], 1))
    nodes.sort()
    assert lo < nodes[0][0] and nodes[-1][0] < hi
    return nodes


def square(v):
    return np.outer(v, v)


def moment(m, n, kernel):
    a, b, d = kernel
    return a * square(m) + b * (np.outer(m, n) + np.outer(n, m)) + d * square(n)


def system(pairs, pressure, proposal, error=obs.TOL):
    r = F(proposal["radius"])
    assert 0 < r < 4 and C > V
    nodes = events(pairs, pressure, proposal, r, error)
    dim = 4 * len(nodes)
    basis = np.array([[F(i == j) for j in range(dim)] for i in range(dim)], dtype=object)
    x, d, u, w = (vec * scale for vec, scale in zip(basis[:4], (12, 3, 5, 5), strict=True))
    q = r / C
    rem = V**2 * r / (2 * C**2) + q**2
    terms = {"d": (square(d), r * r)}
    for i, (t, j, g) in enumerate(nodes):
        if i:
            dt = t - nodes[i - 1][0]
            assert dt > 0
            ma, mb, na, nb = basis[4 * i : 4 * i + 4]
            terms[f"a{i}"] = (moment(ma, na, (1, 0, 3)), 1)
            terms[f"b{i}"] = (moment(mb, nb, (1, 0, 3)), 1)
            x = x + dt * (w - u) + dt**2 * (mb - ma + nb - na)
            u = u + 2 * dt * ma
            w = w + 2 * dt * mb
        terms[f"vA{i}"] = (square(u), V**2)
        terms[f"vB{i}"] = (square(w), V**2)
        terms[f"X{i}"] = (square(x), 400)
        if j == 139:
            objective = square(x + g * (u + w) / 2)
            lower = -C * g - g * g / 2
            assert g < 0 and lower > 0
        elif j >= 0:
            h = q + g
            m = C * h + EPS
            assert rem + 2 * V * (V * q + rem) / (C - V) + h * h < EPS and m > V * q
            cross = np.outer(d, u) + np.outer(u, d)
            terms[f"p{j}"] = (square(x + h * w - d) + (m / C) * cross, m**2 + (V * q) ** 2)
        else:
            terms[f"floor{-j}"] = (-square(x), -16)
    for key, bins in proposal["bins"].items():
        label, interval, tag = key.split("_")
        i, s = int(interval), int(tag)
        assert label.startswith("M") and key not in terms
        assert 1 <= i < len(nodes) and s in (0, 1)
        m, n = basis[4 * i + s], basis[4 * i + 2 + s]
        terms[key] = (moment(m, n, ellipsoid(bins)), 1)
    return nodes, terms, objective, lower


def weighted(terms, objective, proposal):
    scale = proposal["scale"]
    assert type(scale) is int and scale > 0
    mat = -objective
    upper = F(0)
    for name, value in proposal["multipliers"].items():
        assert type(value) is int and value >= 0
        multiplier = F(value, scale)
        a, b = terms[name]
        mat = mat + multiplier * a
        upper += multiplier * b
    return mat, upper


def metres(nm):
    return f"{nm // 10**9}.{nm % 10**9:09d}"


def verify(pairs, pressure, proposal, show=False):
    if not __debug__:
        raise RuntimeError("Run without -O")
    nodes, terms, objective, lower = system(pairs, pressure, proposal)
    mat, upper = weighted(terms, objective, proposal)
    minors = pd(mat)
    assert 0 < upper < lower**2, "insufficient gap"
    if show:
        print("radius m", proposal["radius"], "pairs", *proposal["ids"])
        for t, j, _ in nodes:
            print("pair" if j >= 0 else "floor", abs(j), "seconds", t)
        print("multipliers", len(proposal["multipliers"]), "weighted moments", len(proposal["bins"]))
        print("positive leading minors", minors)
        print("objective upper m2", upper)
        print("required m", lower)
        hi = isqrt(upper * 10**18 // 1) + 1
        lo = lower * 10**9 // 1
        print("distance m strictly below", metres(hi), "at least", metres(lo))
        print("contradiction by at least", lo - hi, "nm")
    return upper, lower


def run(data, prh):
    pairs = obs.read(data)
    pressure = obs.depths(prh, pairs)
    for name, radius in [("candidate", "3.201"), ("tight", "3.2017")]:
        proposal = json.loads((BASE / f"{name}.json").read_text())
        assert proposal["radius"] == radius
        verify(pairs, pressure, proposal, True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
