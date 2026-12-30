"""Exact passage under positive-prioritized second review."""
from fractions import Fraction
from math import comb

N, LIMIT = 40, 27
WEIGHTS = (1, 2, 4)


def masses(positive, negative, draws):
    return [
        comb(positive, k) * comb(negative, draws - k)
        for k in range(draws + 1)
    ]


def worst_coverage(total):
    worst = dict.fromkeys(WEIGHTS, Fraction(0))
    for exposed_positive in range(total + 1):
        positive = total - exposed_positive
        for negative in range(N - total + 1):
            missing = positive + negative
            draws = min(10, missing)
            null_positive = min(LIMIT - 1 - exposed_positive, missing)
            null = masses(null_positive, missing - null_positive, draws)
            true = masses(positive, negative, draws)
            for weight in WEIGHTS:
                weighted = [mass * weight**k for k, mass in enumerate(true)]
                passing = 0
                for k, mass in enumerate(weighted):
                    adjusted = k if k < draws else k - 1
                    if adjusted > 0 and 40 * sum(null[adjusted:]) <= sum(null):
                        passing += mass
                worst[weight] = max(worst[weight], Fraction(passing, sum(weighted)))
    return worst


if __name__ == "__main__":
    floor = Fraction(sum(comb(N, t) for t in range(LIMIT, N + 1)), 2**N)
    excess = dict.fromkeys(WEIGHTS, Fraction(0))
    for total in range(LIMIT):
        for weight, probability in worst_coverage(total).items():
            excess[weight] += Fraction(comb(N, total), 2**N) * probability
    for weight in WEIGHTS:
        print(f"w={weight}: passage={float(floor + excess[weight]):.8%}, "
              f"below 27={float(excess[weight]):.8%}")
