"""Independently enumerate possible transitions and compare with the replay."""

import itertools
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def verify_witnesses():
    for mask in itertools.product((False, True), repeat=3):
        identities = [("A", "B") if active else (None,) for active in mask]
        observed = {
            tuple(source is not None and source != destination
                  for source, destination in zip(path, path[1:]))
            for path in itertools.product(*identities)
        }
        possibilities = []
        for source_active, destination_active in zip(mask, mask[1:]):
            if source_active and destination_active:
                possibilities.append((False, True))
            else:
                possibilities.append((source_active,))
        assert observed == set(itertools.product(*possibilities))


def main():
    verify_witnesses()

    # Re-enter the published counts rather than importing the scorer's constants.
    bouts, groups, days = 66, 4, 5
    before_quiet, before_active = 8, 32
    after_quiet, after_active = 10, 31
    both_active = before_active - before_quiet
    ever_active = before_quiet + after_active
    assert 0 <= both_active <= after_active <= ever_active <= bouts
    assert 0 <= after_quiet <= after_active
    before_turnovers = range(both_active + 1)
    after_turnovers = range(after_active - after_quiet + 1)

    # Enumerate with a common integer denominator rather than arm-wise bounds.
    denominator = before_active * after_active
    contrast_numerators = {
        (x, y): before_active * (after_quiet + y) - after_active * (before_quiet + x)
        for x, y in itertools.product(before_turnovers, after_turnovers)
    }
    proxy = contrast_numerators[0, 0]
    smallest = min(contrast_numerators.values())
    largest = max(contrast_numerators.values())
    tipping = next((x for x in before_turnovers if contrast_numerators[x, 0] <= 0), None)
    path = Path(__file__).parent
    output = subprocess.check_output([sys.executable, "-I", str(path / "score.py")], text=True)
    result = json.loads(output)
    assert result == json.loads((path / "result.json").read_text(encoding="utf-8"))
    assert (result["bouts"], result["groups"], result["days"]) == (bouts, groups, days)
    for arm, active, quiet in (("before", before_active, before_quiet),
                               ("after", after_active, after_quiet)):
        assert result[arm] == {
            "active": active,
            "quiet": quiet,
            "ambiguous": active - quiet,
            "range": [str(Fraction(quiet, active)), "1"],
        }
    assert result["group_proxy"] == str(Fraction(proxy, denominator))
    assert result["individual_contrast_range"] == [str(Fraction(value, denominator))
                                                    for value in (smallest, largest)]
    expected_direction = "POSITIVE" if smallest > 0 else "NEGATIVE" if largest < 0 else "UNRESOLVED"
    assert result["direction"] == expected_direction
    assert tipping is not None
    assert result["turnover_tipping_point"] == {
        "before_turnovers": tipping,
        "after_turnovers": 0,
        "contrast": str(Fraction(contrast_numerators[tipping, 0], denominator)),
        "previous_contrast": (
            str(Fraction(contrast_numerators[tipping - 1, 0], denominator)) if tipping else None
        ),
    }
    interval = " to ".join(result["individual_contrast_range"])
    print(f"CHECK PASS | {len(contrast_numerators)} allocations | {interval} | {expected_direction}")


if __name__ == "__main__":
    main()
