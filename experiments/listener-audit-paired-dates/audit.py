from fractions import Fraction
from math import comb


def tail(groups, signs_per_group, threshold, positive):
    minimum = (threshold + signs_per_group - 1) // signs_per_group
    return sum(
        comb(groups, count) * positive**count * (1 - positive)**(groups - count)
        for count in range(minimum, groups + 1)
    )


if __name__ == "__main__":
    fair = Fraction(1, 2)
    allowance = Fraction(1, 40)
    alternative = Fraction(3, 4)
    qualifying = next(
        limit for limit in range(27, 41)
        if tail(20, 2, limit, fair) + allowance <= Fraction(1, 20)
    )
    for threshold in sorted({27, qualifying - 1, qualifying}):
        paired = tail(20, 2, threshold, fair)
        recount = sum(
            2 * assignment.bit_count() >= threshold
            for assignment in range(1 << 20)
        )
        assert paired == Fraction(recount, 1 << 20)
        scores = (
            tail(40, 1, threshold, fair),
            paired,
            paired + allowance,
            tail(20, 2, threshold, alternative),
        )
        print(threshold, *(f"{float(score):.6%}" for score in scores))
