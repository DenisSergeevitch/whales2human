"""Enumerate candidate signs and independently convolve the count law."""

from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from runpy import run_path


def state_law(copy_probability):
    rates = [Fraction(0)] * 3
    total = Fraction(0)
    for first_a, first_b, second_a, second_b, other_a, other_b in product((0, 1), repeat=6):
        transitions = (
            copy_probability if first == second else 1 - copy_probability
            for first, second in ((first_a, second_a), (first_b, second_b))
        )
        weight = Fraction(1, 16)
        for transition in transitions:
            weight *= transition
        paired = second_b if first_b > first_a else second_a
        independent = second_b if other_b > other_a else second_a
        for index, win in enumerate((paired, independent, second_a)):
            rates[index] += weight * win
        total += weight
    assert total == 1
    return rates


def convolve(groups, cutoff, probability):
    distribution = [Fraction(1)]
    for _ in range(groups):
        new = [Fraction(0)] * (len(distribution) + 1)
        for wins, weight in enumerate(distribution):
            new[wins] += weight * (1 - probability)
            new[wins + 1] += weight * probability
        distribution = new
    assert sum(distribution) == 1
    return sum(distribution[cutoff:])


def main():
    folder = Path(__file__).parent
    assert sha256((folder / "plan.md").read_bytes()).hexdigest() == (
        "044674695640587020136d29c5013d2a6ad2366ca01178b71ccca2b0a8e55aeb"
    )
    expected = {("independent dates", 40, 29): convolve(40, 29, Fraction(1, 2))}
    rules = ("paired screen", "independent screen", "fixed candidate")
    for q in (Fraction(1, 2), Fraction(3, 4), Fraction(1)):
        for rule, probability in zip(rules, state_law(q), strict=True):
            for groups in (20, 19):
                expected[(rule, groups, q)] = convolve(groups, 15, probability)
    for probability in (Fraction(3, 5), Fraction(3, 4)):
        expected[("hypothetical fixed effect", 20, probability)] = convolve(20, 15, probability)
    actual = run_path(str(folder / "audit.py"))["results"]()
    assert actual == expected

    fair = [expected[(rule, 20, Fraction(1, 2))] for rule in rules]
    assert fair[0] == fair[1] == fair[2]
    paired, independent, fixed = (expected[(rule, 20, Fraction(3, 4))] for rule in rules)
    assert independent <= Fraction(1, 20) and fixed <= Fraction(1, 20)
    verdict = "COUNTEREXAMPLE" if paired > Fraction(1, 20) else "NO COUNTEREXAMPLE"
    print(f"CHECK_PASS: {len(expected)} exact tails, {verdict}")
    print(f"q=3/4, 15/20: paired {float(paired):.6%}, independent {float(independent):.6%}, fixed {float(fixed):.6%}")


if __name__ == "__main__":
    main()
