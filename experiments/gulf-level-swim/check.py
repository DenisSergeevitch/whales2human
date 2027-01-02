"""Independent geometry and aggregation check on the pinned tables."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path

METHOD = run_path(str(Path(__file__).with_name("score.py")))


def check_geometry():
    for height, depth, radius in ((675, 530, 410), (600, 360, 480), (430, 20, 1500)):
        direct_sq = radius**2 + (height - depth)**2
        surface_sq = radius**2 + (height + depth)**2
        derivative_bound = direct_sq * surface_sq - 4 * height**2 * radius**2
        assert derivative_bound == (radius**2 + depth**2 - height**2)**2
    assert 360**2 + 480**2 == 600**2  # witness attaining the derivative bound


def recount(tables, encounters):
    counts = {(int(r["encounter"]), int(r["moment"])): [Counter() for _ in range(4)]
              for r in tables["moments"]}
    moments = defaultdict(list)
    for key, moment in counts:
        moments[key].append(moment)

    ratios = {height: (Decimal(43500) / (724 * height)).exp()
              for _, height, _ in encounters.values()}
    for row in tables["pieces"]:
        key, at = int(row["encounter"]), int(row["at"])
        height = encounters[key][1]
        delay, slope = Decimal(row["ms"]), Decimal(row["way"])
        direction = int(slope >= Decimal("0.3")) - int(slope <= Decimal("-0.3"))
        strict = abs(slope) + Decimal("0.000001") >= delay / 500
        votes = [direction, direction * strict]
        for pad in (3, 0):
            start, end = delay - 30 * slope, delay + 30 * slope
            low, high = min(start, end), max(start, end)
            if direction == 0:
                votes.append(0)
            elif low <= pad or 1450 * (high + pad) >= 2000 * height:
                votes.append(None)
            elif high - pad > ratios[height] * (low + pad):
                votes.append(direction)
            else:
                votes.append(0)
        for moment in moments[key]:
            if at - 1080 <= moment < at - 360:
                for tally, vote in zip(counts[key, moment], votes):
                    tally[vote] += 1

    return {key: tuple(tallies) for key, tallies in counts.items()}


def check():
    check_geometry()
    tables = METHOD["read_tables"]()
    encounters = METHOD["load_encounters"](tables)
    trial = METHOD["score"](tables, encounters)
    independent = recount(tables, encounters)
    assert trial == independent, "One or more moment tallies differ"
    # Exact weighted difference from the independent tallies, with a 26-way average.
    for mode in range(4):
        result = Fraction()
        for (key, moment), tally in independent.items():
            column = tally[mode]
            value = Fraction(column[1] - column[-1], 3 + sum(tally[0].values()))
            result += value if moment == 0 else -value / 26
        print(f"Independent {METHOD['NAMES'][mode]} difference: {float(result / 73):+.6f}")
    METHOD["summarize"](encounters, trial)
    print(f"Independent geometry and all {len(independent)} moment tallies matched.")


if __name__ == "__main__":
    check()
