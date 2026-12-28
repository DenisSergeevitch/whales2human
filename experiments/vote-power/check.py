"""Finite-rank calibration, including exact certificates and an independent LP."""
from fractions import Fraction as F
from statistics import NormalDist

import numpy as np
from scipy.optimize import linprog


N = 200
RANKS = range(1, N+1)
TENTH = F(1, 10)
LIMIT = F(533, 1000)
CEILINGS = [LIMIT, F(622, 1000), F(1)]
ENDS = [F(x, 1000) for x in (622, 533, 646, 552)]


def summary(k):
    """Power, median win, single win and joint win for uniform ranks 1..k."""
    m = F(min(k, 100), k)
    return (F(min(k, 10), k), m, F(399-k, 398), m * F(399-min(k, 100), 398))


def blend(law):
    assert sum(law.values()) == 1 and min(law.values()) >= 0
    return tuple(sum(w * summary(k)[j] for k, w in law.items()) for j in range(4))


def marginal_bounds(power):
    # A slice of the mixture simplex by one power constraint has vertices
    # supported on one or two prefixes.
    cases = []
    items = [summary(k) for k in RANKS]
    for p, m, w, _ in items:
        if p == power:
            cases.append((m, w))
        if p > power:
            for q, n, v, _ in items:
                if q < power:
                    t = (power-q)/(p-q)
                    cases.append((t*m + (1-t)*n, t*w + (1-t)*v))
    return [(min(c), max(c)) for c in zip(*cases)]


def paired_certificate(ceiling, joint):
    """Feasible A, B and a supporting line bounding every other B."""
    if not joint:
        a = {10: F(1, 19), 200: F(18, 19)}
        b = {190: F(1)}
        s = d = F(0)
    elif ceiling == LIMIT:
        a = {10: F(467, 9000), 100: F(127, 9000), 200: F(467, 500)}
        b = {29: F(1, 20), 30: F(2, 125), 200: F(467, 500)}
        s, d = F(1, 87), F(497, 870)
    else:
        a = {10: F(19, 387), 100: F(26, 387), 200: F(38, 43)}
        b = {62: F(5, 43), 200: F(38, 43)}
        s = F(69, 26660)
        d = 38*s - (F(10, 62)-TENTH)

    pa, m, w, j = blend(a)
    pb, mb, wb, jb = blend(b)
    assert pa == TENTH and (m, w) == (mb, wb) and max(m, w) <= ceiling
    assert not joint or j == jb
    for k in RANKS:
        p, mk, _, jk = summary(k)
        u, inside = max(100-k, 0), int(k <= 100)
        extra = p - mk/10
        assert 398*jk-299*mk == u
        assert inside <= 2*mk - 1
        assert s*u - d*inside <= extra <= min(F(9, 10)*inside, F(u, 100))
    if not joint:
        lower = F(1, 19)  # m >= 10/19 and p_B >= m/10
    else:
        assert min(s, d) >= 0 and TENTH - 10*s - 2*d <= 0
        lower = ceiling/10 + 10*s*(1-ceiling) - d*(2*ceiling-1)
    assert pb == lower
    return pb, m, w, j, jb


def rank_lp():
    """Independent parameterization. Each variable is a single rank mass."""
    i = np.arange(1, N+1)
    p = (i <= 10).astype(float)
    m = (i <= 100).astype(float)
    w = (N-i)/(N-1)
    one, zero = np.ones(N), np.zeros(N)
    increasing = np.diff(np.eye(N), axis=0)

    def solve(cost, eq, rhs, ineq, bound):
        opt = linprog(cost, ineq, bound, eq, rhs, method="highs")
        if not opt.success:
            raise ArithmeticError(opt.message)
        return opt.fun

    for power in (TENTH, 2*TENTH):
        for v, (lo, hi), name in zip((m, w), marginal_bounds(power), ("M", "W")):
            for sign, want in ((1, lo), (-1, hi)):
                actual = solve(sign*v, [one, p], [1, float(power)], increasing, zero[1:])
                assert abs(sign * actual - float(want)) < 1e-8
            print("power", power, name, lo, hi, "min above endpoints", [lo > x for x in ENDS])

    # Match M and W, optionally their intersection, the tail bit or every rank.
    eq = [np.r_[one, zero], np.r_[zero, one], np.r_[p, zero],
          np.r_[m, -m], np.r_[w, -w]]
    rhs = [1, 1, .1, 0, 0]
    ineq = np.vstack([np.kron(np.eye(2), increasing), np.r_[m, zero], np.r_[w, zero]])
    for ceiling in CEILINGS:
        bound = [0]*(2*N-2) + [float(ceiling)]*2
        for label, extra in (("marginal", []), ("paired", [m*w]),
                             ("tail", [m*w, p]), ("all ranks", np.eye(N))):
            equations = eq + [np.r_[x, -x] for x in extra]
            actual = solve(np.r_[zero, p], equations, rhs + [0]*len(extra), ineq, bound)
            if label in ("marginal", "paired"):
                want, mv, wv, ja, jb = paired_certificate(ceiling, label == "paired")
                print(label, "ceiling", ceiling, "min p_B", want, "gap", f"{float(TENTH-want):.9f}",
                      "M, W, both A, both B", mv, wv, ja, jb)
            else:
                want = TENTH
            assert abs(actual - float(want)) < 1e-8
    print("Rank LP agrees. Tail and full-rank gaps are zero.")


def continuous():
    normal = NormalDist()
    for power in (.10, .20):
        shift = normal.inv_cdf(.95) + normal.inv_cdf(power)
        win = normal.cdf(shift)
        assert abs(normal.cdf(shift-normal.inv_cdf(.95))-power) < 1e-12
        # Uniform[-.5,.5] shifted so exactly power lands above .45.
        uniform = .5 + (power-.05)
        assert uniform <= win < .95
        print(f"p {power:.2f} normal shift {shift:.6f} vs zero {win:.6f}",
              f"vs independent {normal.cdf(shift/2**.5):.6f} uniform vs zero {uniform:.6f}")


if __name__ == "__main__":
    continuous()
    rank_lp()
