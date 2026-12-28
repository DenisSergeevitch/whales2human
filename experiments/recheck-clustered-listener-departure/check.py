"""Independently verify the calibration by conditioning on shared encounters."""

import json
import subprocess
import sys
from fractions import Fraction
from functools import cache
from math import comb
from pathlib import Path


@cache
def conditional_cdf(encounters, true_ratio, shared_chance, cutoff):
    if cutoff < 0:
        return Fraction(0)

    exposed, remaining = 9 * true_ratio, 551
    base = exposed + remaining
    shared_weight = shared_chance.numerator
    separate_weight = shared_chance.denominator - shared_weight
    numerator = 0
    for shared in range(encounters + 1):
        mode_weight = (
            comb(encounters, shared)
            * shared_weight**shared
            * separate_weight**(encounters - shared)
        )
        if mode_weight == 0:
            continue
        separate_trials = 4 * (encounters - shared)
        for shared_hits in range(min(shared, cutoff // 4) + 1):
            separate_max = min(separate_trials, cutoff - 4 * shared_hits)
            for separate_hits in range(separate_max + 1):
                hits = shared_hits + separate_hits
                trials = shared + separate_trials
                numerator += (
                    mode_weight
                    * comb(shared, shared_hits)
                    * comb(separate_trials, separate_hits)
                    * exposed**hits
                    * remaining**(trials - hits)
                    * base**(3 * shared)
                )
    denominator = shared_chance.denominator**encounters * base**(4 * encounters)
    return Fraction(numerator, denominator)


def main():
    q = Fraction(9, 560)
    assert conditional_cdf(1, 1, Fraction(1), 3) == 1 - q
    assert conditional_cdf(2, 1, Fraction(1), 4) == 1 - q**2
    scorer = Path(__file__).with_name("score.py")
    output = subprocess.check_output([sys.executable, "-I", str(scorer), "--exact-json"])
    results = json.loads(output)
    expected = {
        (encounters, rho, reference, ratio)
        for encounters in (14, 27, 28, 45, 90)
        for rho in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1))
        for reference in ("independent", "calibrated")
        for ratio in (1, 2, 5)
    }
    for row in results:
        encounters = row["encounters"]
        rho = Fraction(row["rho"])
        reference = row["reference"]
        ratio = row["tested_ratio"]
        cutoff = row["max_reject_count"]
        expected.remove((encounters, rho, reference, ratio))
        reference_rho = Fraction(0) if reference == "independent" else rho
        alpha = Fraction(1, 40)
        assert conditional_cdf(encounters, ratio, reference_rho, cutoff) < alpha, row
        assert conditional_cdf(encounters, ratio, reference_rho, cutoff + 1) >= alpha, row
        assert conditional_cdf(encounters, ratio, rho, 0) == Fraction(row["zero_at_truth"]), row
        assert conditional_cdf(encounters, ratio, rho, cutoff) == Fraction(row["false_exclusion"]), row
        assert conditional_cdf(encounters, 1, rho, cutoff) == Fraction(row["exclusion_at_one"]), row
        assert row["jackknife_count_region"] == (cutoff >= 10), row
        assert row["normal_count_region"] == (4 * encounters > 300 and cutoff > 30), row
    assert not expected, expected
    print(f"Verified {len(results)} scenario/reference rows exactly and two hand-check cases.")


if __name__ == "__main__":
    main()
