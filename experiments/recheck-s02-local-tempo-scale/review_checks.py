"""Post hoc checks on the verified primary Pacific tempo-transfer ledger."""
import argparse
from collections import defaultdict
import json
from math import exp, log
from pathlib import Path
from random import Random
from statistics import mean

from score import means, profile, read_source, summarise, verdict


def case_changes(case):
    early = mean(case["forecasts"][2])
    return log(mean(case["forecasts"][0]) / early), log(mean(case["observed"]) / early)


def slope(moments):
    x, y, xx, xy = means(moments)
    return (xy - x*y) / (xx - x*x)


def slope_interval(cases):
    targets = defaultdict(list)
    for case in cases:
        x, y = case_changes(case)
        targets[case["block"], tuple(case["pair"]), tuple(case["target"])].append((x, y, x*x, x*y))
    pairs = defaultdict(list)
    for (block, pair, _), moments in targets.items():
        pairs[block, pair].append(means(moments))
    blocks = defaultdict(list)
    for (block, _), moments in pairs.items():
        blocks[block].append(means(moments))
    moments = [means(values) for values in blocks.values()]
    rng = Random(3960)
    draws = sorted(slope(rng.choices(moments, k=len(moments))) for _ in range(10_000))
    return [slope(moments), draws[249], draws[9749]]


def scaled_losses(case, donor, before, after):
    early_donor, late_donor = donor
    donor_ratio = late_donor * after / (early_donor * before)
    donor_increment = late_donor * after - early_donor * before
    target = [value * before for value in case["forecasts"][2]]
    outcome = [value * after for value in case["observed"]]
    forecasts = (
        [value * donor_ratio for value in target],
        [value + donor_increment for value in target],
        target,
    )
    return [mean(abs(prediction - observed) for prediction, observed in zip(forecast, outcome)) / mean(target)
            for forecast in forecasts]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    stored = json.loads(args.cases.read_text(encoding="utf-8"))["cases"]["primary"]
    cases = []
    for case in stored:
        first_day, campaigns = case["block"]
        cases.append(case | {"block": (first_day, tuple(map(tuple, campaigns))), "target": tuple(case["target"])})
    source, _, _, _ = read_source(args.csv)
    gaps = {line: values for line, _, _, values in source}
    donor_means = {}
    for case in cases:
        for rows in case["rows"][:2]:
            key = tuple(rows)
            if key not in donor_means:
                donor_means[key] = mean(profile([(line, gaps[line]) for line in rows], False))
    cells = sorted({(day, *case["pair"][2:]) for case in cases for day in case["pair"][:2]})
    world_cases = [
        (case, tuple(donor_means[tuple(rows)] for rows in case["rows"][:2]),
         (case["pair"][0], *case["pair"][2:]), (case["pair"][1], *case["pair"][2:]))
        for case in cases
    ]
    for case, donor, _, _ in world_cases:
        expected = scaled_losses(case, donor, 1, 1)
        if any(abs(a - b) > 1e-12 for a, b in zip(expected, case["losses"])):
            raise ValueError("Unscaled losses differ from the verified ledger")
    rng = Random(3960)
    counts = {}
    for spread in (.03, .05, .07, .10, .15):
        counts[spread] = defaultdict(int)
        for _ in range(12):
            factors = {cell: exp(rng.gauss(0, spread)) for cell in cells}
            planted = [
                case | {"losses": scaled_losses(case, donor, factors[before], factors[after])}
                for case, donor, before, after in world_cases
            ]
            counts[spread][verdict(summarise(planted))] += 1
        print(json.dumps({"log_sd": spread, "verdict_counts": counts[spread]}), flush=True)

    dense = [case for case in cases if min(map(len, case["rows"])) >= 10]
    partial = []
    for case, (early_donor, late_donor), _, _ in world_cases:
        ratio = late_donor / early_donor
        baseline = case["forecasts"][2]
        forecast = [value * (1 + .10 * (ratio - 1)) for value in baseline]
        error = mean(abs(a - b) for a, b in zip(forecast, case["observed"])) / mean(baseline)
        partial.append(case | {"losses": [error, *case["losses"][1:]]})
    dense_summary = summarise(dense)
    print(json.dumps({
        "observed_log_change_slope_and_95": slope_interval(cases),
        "ten_pct_carry_gain_over_unchanged": summarise(partial)["gains"][1],
        "ten_calls_per_form_day": {key: dense_summary[key] for key in ("cases", "blocks", "losses")},
        "ten_calls_log_change_slope_and_95": slope_interval(dense),
    }, indent=2))


if __name__ == "__main__":
    main()
