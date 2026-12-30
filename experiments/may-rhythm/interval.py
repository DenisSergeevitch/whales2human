"""Conditional test on two measured intervals. Times are seconds, not UTC."""

from fractions import Fraction as F


def edge(b, minimum=F(10), ppm=F(20), error_ms=F(1, 2)):
    """Outermost possible reported C for B-near first and C-near first."""
    if not all(isinstance(v, (int, F)) for v in (b, minimum, ppm, error_ms)):
        raise TypeError("Pass exact seconds and budgets as integers or Fractions")
    r, e = F(ppm, 10**6), F(error_ms, 1000)
    if not 0 <= r < 1 or minimum < 0 or e < 0 or b <= 2 * e:
        raise ValueError("Check positive durations, nonnegative budgets and recorder rates")
    gap = 2 * minimum * (F(2, 1555) - F(1, 1445))
    left = (1 + r) * ((b + 2 * e) / (1 - r) - gap) + 2 * e
    right = (1 - r) * ((b - 2 * e) / (1 + r) + gap) - 2 * e
    assert right - left == 2 * gap - (4 * b * r + 8 * e) / (1 - r * r)
    return left, right


def possible(b, c, minimum=F(10), ppm=F(20), error_ms=F(1, 2)):
    if not isinstance(c, (int, F)) or c <= F(2 * error_ms, 1000):
        raise ValueError("Supply the positive C duration as an exact decimal")
    left, right = edge(b, minimum, ppm, error_ms)
    allowed = []
    if c <= left:
        allowed.append("B then C")
    if c >= right:
        allowed.append("C then B")
    return allowed
