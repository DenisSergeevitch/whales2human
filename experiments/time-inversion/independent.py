"""Independent forward audit of the half-coverage family, with no imported solver."""

from fractions import Fraction as F
from itertools import product

STATES = range(2)


def value(p, d, mean, degree, freq):
    """Sum paths through any number of missed starts by two scalar equations."""
    u, v = p
    denom = 1+freq+degree*freq*freq
    entry = [[t*(1+freq*(1-m))/denom for t, m in zip(row, mu)]
             for row, mu in zip(((1-u, u), (v, 1-v)), mean)]
    for i, j in product(STATES, repeat=2):
        assert degree <= mean[i][j]*(1-mean[i][j])
    # Solve separately for the next observed state 0 and state 1.
    a, b = entry[0]
    c, e = entry[1]
    result = []
    for k in STATES:
        # x and y are transformed probabilities starting at true states 0 and 1.
        ax = 1-(1-d[0])*a
        by = 1-(1-d[1])*e
        ay = (1-d[1])*b
        bx = (1-d[0])*c
        rhs0, rhs1 = d[k]*entry[0][k], d[k]*entry[1][k]
        y = (rhs1+bx*rhs0/ax)/(by-bx*ay/ax)
        x = (rhs0+ay*y)/ax
        assert x > 0 and y > 0
        result.extend((x, y))
    return tuple(result)


def run(k):
    e = F(1, k)
    z = e*(1-e)
    left = ((F(2, 3), F(2, 3)), (1-4*e/3, 4*e/3),
            ((e, 1-e), (e, 1-e)), z)
    right = ((e/(1-z), (1-e)/(1-z)), ((1-4*e/3)/(2-2*e), F(2, 3)),
             ((F(1, 2), 1-e), (e, F(1, 2))), 3*z/(4*(1-z)))
    stats = []
    for (a, b), (d, f), _, _ in (left, right):
        assert min(a, b, d, f) > 0 and max(a, b, d, f) < 1
        mass = b/(a+b)
        kept = d*mass + f*(1-mass)
        assert kept == F(1, 2)
        stats.append((d*mass/kept, a*mass+b*(1-mass)))
    assert stats[0][0] == stats[1][0]
    assert stats[0][1] == F(2, 3)
    assert stats[1][1] == 2*z/(1-z)
    # Both sides have rational functions of degree <= 4 after cancelling the
    # common true-time denominator in the two scalar equations. Nine points
    # therefore check all coefficients by interpolation.
    for i in range(9):
        assert value(*left, F(i, 3)) == value(*right, F(i, 3))
    return stats[0][1]-stats[1][1]


if __name__ == "__main__":
    gaps = [run(k) for k in (10, 100, 1000)]
    print("Scalar renewal check at nine frequencies for three families")
    print("Rate separations", *gaps)
