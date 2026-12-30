"""Exact null passage with a persistent false label across redraws."""
from fractions import Fraction
from math import comb


def counts(pool, positive, size):
    return [comb(positive, hits) * comb(pool - positive, size - hits)
            for hits in range(size + 1)]


def subset_rates(visible, pool, positive):
    size = min(10, pool)
    reference = counts(pool, min(26 - visible, pool), size)
    threshold = next(
        (reported for reported in range(2, size + 1)
         if 40 * sum(reference[reported - 1:]) <= comb(pool, size)),
        size + 1,
    )
    actual = counts(pool, positive, size)
    clean = sum(actual[threshold:])
    negative = pool - positive
    rescued = 0
    adaptive = 0
    if 2 <= threshold <= size and negative:
        hits = threshold - 1
        misses = size - hits
        rescued = comb(positive, hits) * comb(negative - 1, misses - 1)
        adaptive = actual[hits]
    denominator = comb(pool, size)
    return tuple(Fraction(ways, denominator)
                 for ways in (clean, clean + rescued, clean + adaptive))


def ordered_counts(pool, positive, size):
    counts_by_hit = [1]
    for taken in range(size):
        extended = [0] * (taken + 2)
        for hits, ways in enumerate(counts_by_hit):
            if ways:
                extended[hits] += ways * (pool - positive - taken + hits)
                extended[hits + 1] += ways * (positive - hits)
        counts_by_hit = extended
    return counts_by_hit


def ordered_rates(visible, pool, positive):
    size = min(10, pool)
    if not size:
        return (Fraction(0),) * 3
    reference = ordered_counts(pool, min(26 - visible, pool), size)

    def passage(weights, extra):
        accepted = sum(ways for hits, ways in enumerate(weights)
                       if (adjusted := min(size, hits + extra) - 1) > 0
                       and 40 * sum(reference[adjusted:]) <= sum(reference))
        return Fraction(accepted, sum(weights))

    actual = ordered_counts(pool, positive, size)
    clean = passage(actual, 0)
    if positive == pool:
        return clean, clean, clean
    # Condition on whether a particular negative was sampled.
    included = Fraction(size, pool)
    persistent = included * passage(ordered_counts(pool - 1, positive, size - 1), 1)
    if size < pool:
        persistent += (1 - included) * passage(ordered_counts(pool - 1, positive, size), 0)
    return clean, persistent, passage(actual, 1)


def assess():
    contributions = [Fraction(0)] * 3
    for total in range(27):
        best = [Fraction(0)] * 3
        for visible in range(total + 1):
            for visible_negative in range(41 - total):
                pool = 40 - visible - visible_negative
                positive = total - visible
                rates = subset_rates(visible, pool, positive)
                assert rates == ordered_rates(visible, pool, positive)
                assert rates[0] <= rates[1] <= rates[2]
                best = [max(previous, current) for previous, current in zip(best, rates)]
        weight = Fraction(comb(40, total), 2**40)
        for index, rate in enumerate(best):
            contributions[index] += weight * (1 - (1 - rate)**40)
    immediate = Fraction(sum(comb(40, k) for k in range(27, 41)), 2**40)
    for label, below in zip(("Clean", "Persistent", "Adaptive"), contributions):
        print(f"{label:10} {float(immediate + below):.8%} overall  "
              f"{float(below):.8%} below 27")


if __name__ == "__main__":
    assess()
