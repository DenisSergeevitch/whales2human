"""Separate the empirical tail law from the choice of a decision rule."""
from dataclasses import dataclass
from fractions import Fraction
from count import nonpositive
from panel import observed


@dataclass(frozen=True)
class Tail:
    inclusive: int
    equal: int
    total: int

    @property
    def probability(self):
        return Fraction(self.inclusive, self.total)


@dataclass(frozen=True)
class Result:
    estimate: Fraction
    lower: Tail
    upper: Tail
    margin: Fraction
    alpha: Fraction

    @property
    def inside(self):
        return max(self.lower.probability, self.upper.probability) < self.alpha


def evaluate(rows, margin, alpha=Fraction(1, 40)):
    ratio = observed(rows)
    if not isinstance(margin, Fraction) or not 0 < margin <= 1:
        raise ValueError('margin must be a fraction in (0,1]')
    if not isinstance(alpha, Fraction) or not 0 < alpha < Fraction(1, 2):
        raise ValueError('alpha must be a fraction in (0,1/2)')
    p, q = margin.numerator, margin.denominator

    def tail(sign):
        scores = [p * c.size + sign * q * c.net for c in rows]
        return Tail(*nonpositive(scores), len(rows) ** len(rows))

    return Result(ratio, tail(1), tail(-1), margin, alpha)
