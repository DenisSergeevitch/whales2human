"""Bound individual recorded cessation using the frozen group totals."""

import json
from fractions import Fraction
from math import ceil


BOUTS = 66
GROUPS = 4
DAYS = 5
BEFORE_ACTIVE, BEFORE_QUIET = 32, 8
AFTER_ACTIVE, AFTER_QUIET = 31, 10


def score():
    before_ambiguous = BEFORE_ACTIVE - BEFORE_QUIET
    after_ambiguous = AFTER_ACTIVE - AFTER_QUIET
    if not (
        0 <= BEFORE_QUIET <= BEFORE_ACTIVE <= BOUTS
        and 0 <= AFTER_QUIET <= AFTER_ACTIVE <= BOUTS
        and 0 <= before_ambiguous <= AFTER_ACTIVE
        and BEFORE_ACTIVE + AFTER_ACTIVE - before_ambiguous <= BOUTS
    ):
        raise ValueError("Inconsistent transition counts")

    before = Fraction(BEFORE_QUIET, BEFORE_ACTIVE)
    after = Fraction(AFTER_QUIET, AFTER_ACTIVE)
    proxy = after - before
    lower = after - 1
    upper = 1 - before
    if lower > 0:
        direction = "POSITIVE"
    elif upper < 0:
        direction = "NEGATIVE"
    else:
        direction = "UNRESOLVED"

    required = max(0, ceil(proxy * BEFORE_ACTIVE))
    tipping_point = None
    if 0 <= required <= before_ambiguous:
        tipping_point = {
            "before_turnovers": required,
            "after_turnovers": 0,
            "contrast": str(proxy - Fraction(required, BEFORE_ACTIVE)),
            "previous_contrast": (
                str(proxy - Fraction(required - 1, BEFORE_ACTIVE)) if required else None
            ),
        }

    return {
        "bouts": BOUTS,
        "groups": GROUPS,
        "days": DAYS,
        "before": {
            "active": BEFORE_ACTIVE,
            "quiet": BEFORE_QUIET,
            "ambiguous": before_ambiguous,
            "range": [str(before), "1"],
        },
        "after": {
            "active": AFTER_ACTIVE,
            "quiet": AFTER_QUIET,
            "ambiguous": after_ambiguous,
            "range": [str(after), "1"],
        },
        "group_proxy": str(proxy),
        "individual_contrast_range": [str(lower), str(upper)],
        "turnover_tipping_point": tipping_point,
        "direction": direction,
    }


if __name__ == "__main__":
    print(json.dumps(score(), indent=2, sort_keys=True))
