"""Post hoc magnitude and sign checks on the verified ADEON case ledger."""
import argparse
from itertools import product
import json
from pathlib import Path
from statistics import mean, median

from score import PINS, RECORDING, change, endpoint_values, indexed_ranges, read_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corrected", "original", "cases"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    corrected, _ = indexed_ranges(read_rows(args.corrected, PINS[0]))
    original, _ = indexed_ranges(read_rows(args.original, PINS[1]))
    ledger = json.loads(args.cases.read_text(encoding="utf-8"))
    reversals, shifts = [], []
    original_large = 0
    for case in ledger["cases"]:
        if "projection" not in case:
            continue
        pair, windows = case["pair"], case["two_windows"]
        old = endpoint_values(original, pair, windows)
        new = endpoint_values(corrected, pair, windows)
        before, after = change(old), change(new)
        original_large += abs(before) >= .05
        shifts.append(abs(after - before))
        first, second = case["projection"]["signs"]
        if first * second == -1:
            date = RECORDING.search(pair[0]).group(1)[:8]
            reversals.append([date, before, after, min(a / b for a, b in zip(old, new))])
    primary = [case["primary"] for case in ledger["cases"] if "primary" in case]
    subset = [row for row in primary if min(abs(row["early"]), abs(row["late"])) >= .02]
    groups = [row[0] - .5 for row in ledger["aggregate"]["primary_group_metrics"].values()]
    exact = [mean(sign * value for sign, value in zip(signs, groups))
             for signs in product((-1, 1), repeat=len(groups))]
    print(json.dumps({
        "reversals": reversals,
        "original_point_change_at_least_005": original_large,
        "median_absolute_projection_shift": median(shifts),
        "absolute_projection_shift_above_005": sum(shift > .05 for shift in shifts),
        "quartet_sign_agreement": [sum(row["metrics"][0] == 1 for row in primary), len(primary)],
        "quartet_sign_agreement_both_at_least_002": [sum(row["metrics"][0] == 1 for row in subset), len(subset)],
        "whole_group_swaps_at_least_observed": [sum(value >= mean(groups) - 1e-12 for value in exact), len(exact)],
    }, indent=2))


if __name__ == "__main__":
    main()
