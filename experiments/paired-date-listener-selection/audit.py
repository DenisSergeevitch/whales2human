"""Exact passage rates for the complete-coverage listener-selection audit."""

from fractions import Fraction
from itertools import product
from math import comb


def tail(groups, cutoff, probability):
    return sum(
        comb(groups, wins) * probability**wins * (1 - probability)**(groups - wins)
        for wins in range(cutoff, groups + 1)
    )


def results():
    fair = Fraction(1, 2)
    signs = tuple(product((-1, 1), repeat=2))
    screen_positive = Fraction(sum(max(pair) > 0 for pair in signs), len(signs))
    rates = {("independent dates", 40, 29): tail(40, 29, fair)}
    for q in (fair, Fraction(3, 4), Fraction(1)):
        chosen_win = q * screen_positive + (1 - q) * (1 - screen_positive)
        for groups in (20, 19):
            rates[("paired screen", groups, q)] = tail(groups, 15, chosen_win)
            rates[("independent screen", groups, q)] = tail(groups, 15, fair)
            rates[("fixed candidate", groups, q)] = tail(groups, 15, fair)
    for probability in (Fraction(3, 5), Fraction(3, 4)):
        rates[("hypothetical fixed effect", 20, probability)] = tail(20, 15, probability)
    return rates


def main():
    for (rule, groups, parameter), rate in results().items():
        cutoff = 29 if groups == 40 else 15
        print(f"{rule:25} {cutoff}/{groups}  parameter={parameter}: {rate} ({float(rate):.6%})")


if __name__ == "__main__":
    main()
