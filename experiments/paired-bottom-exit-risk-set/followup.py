"""Enumerate the score-only gate for the eight fixed matches."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb, prod

GROUP_SIZES = (1, 4, 2, 1)


def differences(size, exposed_rate):
    weights = defaultdict(Fraction)
    for exposed, control in product(range(size + 1), repeat=2):
        exposed_mass = (comb(size, exposed) * exposed_rate ** exposed
                        * (1 - exposed_rate) ** (size - exposed))
        control_mass = Fraction(comb(size, control), 2 ** size)
        weights[Fraction(exposed - control, size)] += exposed_mass * control_mass
    return weights.items()


def score_only(exposed_rate):
    probability = Fraction()
    for groups in product(*(differences(n, exposed_rate) for n in GROUP_SIZES)):
        scores, weights = zip(*groups)
        total = sum(scores)
        if total / len(scores) >= Fraction(1, 10) and all(total - score > 0 for score in scores):
            probability += prod(weights)
    return probability


for rate in (Fraction(1, 2), Fraction(4, 5)):
    probability = score_only(rate)
    print(f'Exposed {rate}, control 1/2: {probability} ({float(probability):.6%})')
