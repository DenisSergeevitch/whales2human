"""Exact null passage after fresh redraws in a synthetic listener audit."""
from fractions import Fraction
from functools import cache
from math import comb, perm


RULES = ((1, 40), (10, 40), (40, 40), (40, 1600))


def choose(total, count):
    return comb(total, count) if 0 <= count <= total else 0


def subset_counts(pool, positive, draws):
    return [
        choose(positive, count) * choose(pool - positive, draws - count)
        for count in range(draws + 1)
    ]


@cache
def ordered_counts(pool, positive, draws):
    """Independent recount by extending ordered sequences one draw at a time."""
    counts = [1]
    for taken in range(draws):
        next_counts = [0] * (taken + 2)
        for hits, ways in enumerate(counts):
            if ways:
                next_counts[hits] += ways * (pool - positive - (taken - hits))
                next_counts[hits + 1] += ways * (positive - hits)
        counts = next_counts
    assert sum(counts) == perm(pool, draws)
    return counts


@cache
def subset_rate(visible, pool, positive, divisor):
    if pool == 0:
        return Fraction(0)
    draws = min(10, pool)
    denominator = comb(pool, draws)
    reference = subset_counts(pool, min(26 - visible, pool), draws)
    sample = subset_counts(pool, positive, draws)
    accepted = 0
    for hits, ways in enumerate(sample):
        adjusted = min(hits, draws - 1)
        if adjusted > 0 and divisor * sum(reference[adjusted:]) <= denominator:
            accepted += ways
    return Fraction(accepted, denominator)


@cache
def ordered_rate(visible, pool, positive, divisor):
    draws = min(10, pool)
    denominator = perm(pool, draws)
    reference = ordered_counts(pool, min(26 - visible, pool), draws)
    for adjusted in range(1, draws):
        if divisor * sum(reference[adjusted:]) <= denominator:
            return Fraction(sum(ordered_counts(pool, positive, draws)[adjusted:]), denominator)
    return Fraction(0)


def assess(attempts, divisor, one_draw):
    contributions = {}
    for total in range(27):
        # Ever passing is monotone in the conditional one-draw probability.
        best = max(
            one_draw(a, 40 - a - b, total - a, divisor)
            for a in range(total + 1)
            for b in range(41 - total)
        )
        contributions[total] = Fraction(comb(40, total), 2**40) * (
            1 - (1 - best)**attempts
        )
    immediate = Fraction(sum(comb(40, k) for k in range(27, 41)), 2**40)
    return immediate + sum(contributions.values()), contributions


if __name__ == "__main__":
    for attempts, divisor in RULES:
        rate, contributions = assess(attempts, divisor, subset_rate)
        assert (rate, contributions) == assess(attempts, divisor, ordered_rate)
        largest = max(contributions, key=contributions.__getitem__)
        print(
            f"{attempts:2} at 1/{divisor:<4}  {float(rate):.8%} total  "
            f"{float(sum(contributions.values())):.8%} below 27  "
            f"largest K={largest} ({float(contributions[largest]):.8%})"
        )
