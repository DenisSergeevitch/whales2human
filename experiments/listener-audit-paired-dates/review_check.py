"""Check the block configurations identified in the review of #4253."""
from fractions import Fraction
from math import comb

N = 40


def review_passage(total, limit):
    if total >= limit:
        return Fraction(1)
    maximum = Fraction(0)
    for known in range(total + 1):
        positives = total - known
        for negatives in range(N - total + 1):
            missing = positives + negatives
            draws = min(10, missing)
            null = min(limit - 1 - known, missing)
            denominator = comb(missing, draws)
            tail = sum(
                comb(null, count) * comb(missing - null, draws - count)
                for count in range(1, min(draws, null) + 1)
            )
            for cutoff in range(1, draws):
                if 40 * tail <= denominator:
                    passing = sum(
                        comb(positives, count) * comb(negatives, draws - count)
                        for count in range(cutoff, min(draws, positives) + 1)
                    )
                    maximum = max(maximum, Fraction(passing, denominator))
                    break
                tail -= comb(null, cutoff) * comb(missing - null, draws - cutoff)
    return maximum


def block_rate(blocks, fixed_positive, passage):
    counts = [1]
    for size in blocks:
        updated = [0] * (len(counts) + size)
        for total, multiplicity in enumerate(counts):
            updated[total] += multiplicity
            updated[total + size] += multiplicity
        counts = updated
    return sum(
        count * passage[total + fixed_positive]
        for total, count in enumerate(counts)
    ) / 2 ** len(blocks)


if __name__ == "__main__":
    for limit in (29, 30):
        passage = [review_passage(total, limit) for total in range(N + 1)]
        for label, blocks, fixed in (
            ("19 concordant pairs and one discordant pair", [2] * 19, 1),
            ("nine triples, six pairs and one singleton", [3] * 9 + [2] * 6 + [1], 0),
            ("13 triples and one singleton", [3] * 13 + [1], 0),
        ):
            print(limit, label, f"{float(block_rate(blocks, fixed, passage)):.8%}")
