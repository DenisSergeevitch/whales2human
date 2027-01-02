"""Check the pooled and B10 limits from surviving hit margins inward."""

from itertools import product
from math import log
from pathlib import Path
from runpy import run_path


def possible_both(files):
    # Transcribed (pairs, E, C) from the perfect grouping table, nonempty files.
    totals = {0}
    for n, e, c in files:
        choices = {b for b in range(n + 1) if b <= min(e, c) and e + c - b <= n}
        totals = {old + b for old in totals for b in choices}
    return totals


def feasible():
    outside = possible_both([(28, 25, 10), (2, 0, 1), (1, 0, 0)])
    inside = possible_both(
        [
            (16, 11, 8),
            (2, 2, 2),
            (17, 13, 12),
            (15, 4, 10),
            (3, 2, 1),
            (14, 6, 11),
        ]
    )
    for a in outside:
        if 32 - a not in inside:
            continue
        # The 31 training pairs start with 25 E and 11 C hits.
        for u, v, w in product(range(a + 1), range(26 - a), range(12 - a)):
            # u, v, w = kept training both, E only, C only.
            # B10 starts with 38 E and 44 C hits.
            for x in range(33 - a):
                for y in range(7 + a):
                    # x, y = kept B10 both and E only. Of 43 C misses,
                    # 20 overlap. Up to 3 extra E hits may be removed.
                    # At most 12 neither can fill the remaining slots.
                    extra_min = max(0, 23 - (v + y) - 12)
                    if v + y > 23 or extra_min > 3:
                        continue
                    # 41 C hits survived control screening. Any extra
                    # C hit removed must be a both-hit pair. At least
                    # 23 - 14 = 9 control-only hits must therefore remain.
                    for c in range(38 + extra_min, 42):
                        z = c - u - w - x
                        if 0 <= z <= 12 + a and w + z >= 9:
                            yield u + v, u + w, x + y, x + z


if __name__ == "__main__":
    cases = set(feasible())
    pooled = [(E + e + 0.5) / (C + c + 0.5) for E, C, e, c in cases]
    assert min(pooled) == 53 / 83 and max(pooled) == 15 / 11
    gains = []
    for E, C, e, c in cases:
        if C == 0:
            continue
        p = (E + 0.5) / (E + C + 1)
        gain = e * log(p) + c * log(1 - p) + (e + c) * log(2)
        gains.append(gain)
    # Compare the complete sets only after the independent calculation.
    main = run_path(str(Path(__file__).with_name("bounds.py")))
    other = main["margins"]()
    test = other.pop("10")
    train = [row for group in other.values() for row in group]
    replay = dict(main["splits"](test, train, set(main["retained"]())))
    assert cases == replay.keys()
    print("B10 distinct hit tables", len(cases))
    print("pooled", min(pooled), max(pooled))
    print("B10 gains", min(gains), max(gains))
