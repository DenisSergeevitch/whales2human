"""Exact passage rates with a clean, preassigned, or adaptive error allowance."""
from fractions import Fraction
from math import comb


def subset_counts(pool, positives, draws):
    return [
        comb(positives, hits) * comb(pool - positives, draws - hits)
        for hits in range(draws + 1)
    ]


def ordered_counts(pool, positives, draws):
    counts = [1]
    for taken in range(draws):
        extended = [0] * (taken + 2)
        for hits, ways in enumerate(counts):
            if ways:
                extended[hits] += ways * (pool - positives - taken + hits)
                extended[hits + 1] += ways * (positives - hits)
        counts = extended
    return counts


def draw_rates(visible, pool, positives):
    draws = min(10, pool)
    reference = subset_counts(pool, min(26 - visible, pool), draws)
    threshold = next(
        (hits for hits in range(1, draws) if 40 * sum(reference[hits:]) <= sum(reference)),
        draws + 1,
    )
    actual = subset_counts(pool, positives, draws)
    return (
        Fraction(sum(actual[threshold + 1:]), sum(actual)),
        Fraction(sum(actual[threshold:]), sum(actual)),
    )


def closed_form(clean, allowed):
    return (
        1 - (1 - clean)**40,
        1 - (1 - allowed) * (1 - clean)**39,
        1 - (1 - allowed)**40,
    )


def recount_draw(visible, pool, positives):
    draws = min(10, pool)
    reference = ordered_counts(pool, min(26 - visible, pool), draws)
    actual = ordered_counts(pool, positives, draws)
    accepted = [0, 0]
    for hits, ways in enumerate(actual):
        for allowance in range(2):
            adjusted = min(draws, hits + allowance) - 1
            if adjusted > 0 and sum(reference[adjusted:]) * 40 <= sum(reference):
                accepted[allowance] += ways
    return tuple(Fraction(ways, sum(actual)) for ways in accepted)


def sequential(clean, allowed):
    clean_only = preassigned = adaptive = Fraction(0)
    rescued = allowed - clean
    for draw in range(40):
        clean_only += (1 - clean_only) * clean
        preassigned += (1 - preassigned) * (allowed if draw == 0 else clean)
        still_running = 1 - adaptive
        adaptive += still_running * clean + still_running * rescued
    return clean_only, preassigned, adaptive


def assess(draw_rate, combine):
    contributions = []
    for total in range(27):
        scenarios = [
            combine(*draw_rate(a, 40 - a - b, total - a))
            for a in range(total + 1)
            for b in range(41 - total)
        ]
        weight = Fraction(comb(40, total), 2**40)
        contributions.append(tuple(weight * max(rates) for rates in zip(*scenarios)))
    return contributions


if __name__ == "__main__":
    primary = assess(draw_rates, closed_form)
    assert primary == assess(recount_draw, sequential)
    immediate = Fraction(sum(comb(40, k) for k in range(27, 41)), 2**40)
    rates = [immediate + sum(column) for column in zip(*primary)]
    for label, rate in zip(("clean", "preassigned", "adaptive"), rates):
        print(f"{label:11} {float(rate):.8%} overall  "
              f"{float(rate - immediate):.8%} below 27")
    print(f"Adaptive minus preassigned: {float(rates[2] - rates[1]):.8%}")
