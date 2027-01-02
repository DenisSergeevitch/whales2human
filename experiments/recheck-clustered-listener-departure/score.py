"""Exact one-sided exclusion probabilities on the frozen synthetic grid."""

import argparse
import json
from fractions import Fraction
from itertools import accumulate
from math import comb

ENCOUNTERS = (14, 27, 28, 45, 90)
RATIOS = (1, 2, 5)
DEPENDENCE = (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1))
ACTS_PER_ENCOUNTER = 4


def count_cdf(encounters, ratio, rho):
    """Convolve integer probability weights with a common denominator."""
    exposed, unexposed = 9 * ratio, 551
    base = exposed + unexposed
    independent_weight = rho.denominator - rho.numerator
    weights = [
        independent_weight * comb(4, k) * exposed**k * unexposed**(4 - k)
        for k in range(5)
    ]
    weights[0] += rho.numerator * unexposed * base**3
    weights[4] += rho.numerator * exposed * base**3
    block_total = rho.denominator * base**4

    distribution = [1]
    for _ in range(encounters):
        next_distribution = [0] * (len(distribution) + ACTS_PER_ENCOUNTER)
        for count, weight in enumerate(distribution):
            for increment, block_weight in enumerate(weights):
                next_distribution[count + increment] += weight * block_weight
        distribution = next_distribution
    total = block_total**encounters
    assert sum(distribution) == total
    assert sum(k * weight for k, weight in enumerate(distribution)) * base == (
        ACTS_PER_ENCOUNTER * encounters * exposed * total
    )
    return list(accumulate(distribution)), total


def rejection_boundary(cdf):
    cumulative, total = cdf
    return max((-1, *(k for k, weight in enumerate(cumulative) if 40 * weight < total)))


def probability(cdf, boundary):
    weights, total = cdf
    return Fraction(weights[boundary], total) if boundary >= 0 else Fraction(0)


def rows():
    for encounters in ENCOUNTERS:
        independent = {
            ratio: rejection_boundary(count_cdf(encounters, ratio, Fraction(0)))
            for ratio in RATIOS
        }
        for rho in DEPENDENCE:
            truth = {ratio: count_cdf(encounters, ratio, rho) for ratio in RATIOS}
            calibrated = {ratio: rejection_boundary(truth[ratio]) for ratio in RATIOS}
            for reference, boundaries in (
                ("independent", independent),
                ("calibrated", calibrated),
            ):
                for ratio in RATIOS:
                    boundary = boundaries[ratio]
                    yield {
                        "encounters": encounters,
                        "rho": str(rho),
                        "reference": reference,
                        "tested_ratio": ratio,
                        "max_reject_count": boundary,
                        "jackknife_count_region": boundary >= 10,
                        "normal_count_region": encounters * ACTS_PER_ENCOUNTER > 300
                        and boundary > 30,
                        "zero_at_truth": probability(truth[ratio], 0),
                        "false_exclusion": probability(truth[ratio], boundary),
                        "exclusion_at_one": probability(truth[1], boundary),
                    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact-json", action="store_true")
    args = parser.parse_args()
    results = list(rows())
    if args.exact_json:
        print(json.dumps(results, default=str))
        return

    keys = list(results[0])
    print("\t".join(keys))
    for row in results:
        values = [
            f"{float(value):.9f}" if isinstance(value, Fraction) else str(value)
            for value in row.values()
        ]
        print("\t".join(values))


if __name__ == "__main__":
    main()
