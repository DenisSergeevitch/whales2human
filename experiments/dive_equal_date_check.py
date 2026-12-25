"""Independent exact enumeration for the equal-date W02 sensitivity.

Run python3 -I experiments/dive_equal_date_check.py.  This deliberately does
not import dive_equal_date.py: every fast-label placement is enumerated here.
"""
import csv
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for field in ("fast", "descending", "away"):
            row[field] = int(row[field])

    by_date = defaultdict(list)
    by_tag = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
        by_tag[row["tag"]].append(row)

    expected_by_date = {date: Fraction(0) for date in by_date}
    for tag_group in by_tag.values():
        n = len(tag_group)
        fast = sum(row["fast"] for row in tag_group)
        denominator = comb(n, fast)
        for positions in combinations(range(n), fast):
            fast_positions = set(positions)
            correct_by_date = defaultdict(int)
            for i, row in enumerate(tag_group):
                if int(i in fast_positions) == row["away"]:
                    correct_by_date[row["date"]] += 1
            for date, count in correct_by_date.items():
                expected_by_date[date] += Fraction(count, denominator)

    days = []
    for date in sorted(by_date):
        group = by_date[date]
        n = len(group)
        observed = sum(row["fast"] == row["away"] for row in group)
        movement = sum(row["descending"] == row["away"] for row in group)
        expected = expected_by_date[date]
        days.append({
            "date": date, "n": n,
            "observed_rate": Fraction(observed, n),
            "movement_rate": Fraction(movement, n),
            "expected_count": expected, "expected": expected / n,
            "gain": Fraction(observed, n) - expected / n,
            "sound_minus_movement": Fraction(observed - movement, n),
        })

    def average(key):
        return sum((day[key] for day in days), Fraction(0)) / len(days)

    gains = [day["gain"] for day in days]
    observed_gain = average("gain")
    flipped = [sum((sign * gain for sign, gain in zip(signs, gains)), Fraction(0))
               / len(gains) for signs in product((-1, 1), repeat=len(gains))]
    favorable = sum(value >= observed_gain for value in flipped)
    nonzero_gains = [gain for gain in gains if gain]
    nonzero_observed = sum(nonzero_gains, Fraction(0)) / len(nonzero_gains)
    nonzero_flipped = [
        sum((sign * gain for sign, gain in zip(signs, nonzero_gains)), Fraction(0))
        / len(nonzero_gains)
        for signs in product((-1, 1), repeat=len(nonzero_gains))
    ]
    nonzero_favorable = sum(value >= nonzero_observed for value in nonzero_flipped)

    # Recount the published baseline and the key exact equal-date results.
    assert (len(rows), len(by_date), len(by_tag)) == (45, 7, 12)
    assert sum(row["fast"] == row["away"] for row in rows) == 42
    assert sum(row["descending"] == row["away"] for row in rows) == 43
    different = [row for row in rows if row["fast"] != row["descending"]]
    assert len(different) == 5
    assert sum(row["fast"] == row["away"] for row in different) == 2
    assert average("observed_rate") == Fraction(241, 252)
    assert average("expected") == Fraction(267161, 396900)
    assert observed_gain == Fraction(56207, 198450)
    assert average("movement_rate") == Fraction(35, 36)
    assert average("sound_minus_movement") == Fraction(-1, 63)
    assert (favorable, len(flipped)) == (4, 128)
    assert Fraction(favorable, len(flipped)) == Fraction(1, 32)
    assert (nonzero_favorable, len(nonzero_flipped)) == (1, 32)
    assert nonzero_observed == Fraction(56207, 141750)
    largest = max(days, key=lambda day: abs(day["gain"]))
    assert largest["date"] == "2015-03-19"
    assert largest["gain"] == Fraction(10, 21)
    assert largest["gain"] / len(days) == Fraction(10, 147)
    assert {day["date"]: day["gain"] for day in days} == {
        "2014-04-16": Fraction(0), "2014-04-24": Fraction(4, 9),
        "2014-04-29": Fraction(0), "2015-03-02": Fraction(22, 81),
        "2015-03-19": Fraction(10, 21), "2015-03-26": Fraction(21, 50),
        "2015-03-31": Fraction(10, 27),
    }
    leave_one_out = {
        omitted: sum((day["gain"] for day in days if day["date"] != omitted),
                     Fraction(0)) / (len(days) - 1)
        for omitted in by_date
    }
    assert min(leave_one_out, key=leave_one_out.get) == "2015-03-19"
    assert leave_one_out["2015-03-19"] == Fraction(6101, 24300)
    assert max(leave_one_out.values()) == Fraction(56207, 170100)
    assert all(value > 0 for value in leave_one_out.values())

    print("Independent enumeration passed: 45 events, 7 dates, 12 tags; "
          "42 sound hits, 43 movement hits, 5 disagreements (sound wins 2).")
    print(f"Equal-date observed={average('observed_rate')} "
          f"expected={average('expected')} gain={observed_gain} "
          f"({float(observed_gain):+.6f})")
    print(f"Movement={average('movement_rate')} sound-movement="
          f"{average('sound_minus_movement')}")
    print(f"Sign flips, all dates: {favorable}/{len(flipped)} = "
          f"{Fraction(favorable, len(flipped))}; nonzero-only: "
          f"{nonzero_favorable}/{len(nonzero_flipped)} = "
          f"{Fraction(nonzero_favorable, len(nonzero_flipped))}")
    print(f"Nonzero-only observed gain={nonzero_observed} "
          f"({float(nonzero_observed):.6f})")
    print(f"Largest date contribution: {largest['date']} gain/event="
          f"{largest['gain']}; equal-date mean contribution="
          f"{largest['gain'] / len(days)}")
    for day in days:
        print(f"{day['date']}: expected={day['expected_count']}, "
              f"gain/event={day['gain']}")


if __name__ == "__main__":
    main()
