"""T-3064 conditional whole-profile simulations for the pinned S03 catalogue."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import log, prod, sqrt
from pathlib import Path
from random import Random
from statistics import mean, pstdev, quantiles, stdev

DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
FLOOR = Fraction("0.005")
BAD_DATES = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}
DRAWS = 9999


def number(value):
    try:
        return Fraction(value)
    except ValueError:
        return None


def metrics(log_gaps):
    return round(mean(log_gaps), 12), round(stdev(log_gaps), 12)


def centered_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0] * len(order)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[start]] == values[order[end]]:
            end += 1
        for index in order[start:end]:
            ranks[index] = start + end - len(order)
        start = end
    return ranks


def association(pairs):
    x, y = map(centered_ranks, zip(*pairs))
    denominator = sqrt(sum(v * v for v in x) * sum(v * v for v in y))
    return sum(a * b for a, b in zip(x, y)) / denominator if denominator else None


def read_cells(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S03 input digest mismatch")
    cells = defaultdict(list)
    excluded = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        columns = sorted(
            (key for key in reader.fieldnames if key.startswith("ICI") and key[3:].isdigit()),
            key=lambda key: int(key[3:]),
        )
        for row in reader:
            date = row["date"].strip().removesuffix(".0")
            gaps = tuple(number(row[key]) for key in columns)
            count = sum(gap is not None for gap in gaps)
            if date.upper() in BAD_DATES:
                excluded["date"].append(reader.line_num)
            elif not 3 <= count <= 39:
                excluded["click_count"].append(reader.line_num)
            elif any(gap is None or gap <= FLOOR for gap in gaps[:count]):
                excluded["support_or_contiguity"].append(reader.line_num)
            else:
                cells[date, count + 1].append((reader.line_num, gaps[:count]))
    panel = {}
    observed = defaultdict(list)
    for key, rows in sorted(cells.items()):
        values = [metrics([log(gap) for gap in gaps]) for _, gaps in rows]
        rho = association(values)
        if len(rows) < 8 or rho is None:
            excluded["small_or_constant_cell"].extend(line for line, _ in rows)
        else:
            panel[key] = rows
            observed[key[0]].append(rho)
    counts = (sum(map(len, cells.values())), sum(map(len, panel.values())), len(panel), len(observed))
    date_values = {date: mean(values) for date, values in observed.items()}
    if counts != (563, 291, 25, 17) or round(mean(date_values.values()), 4) != -0.4088:
        raise ValueError(f"T-2462 reconstruction mismatch: {counts}, {mean(date_values.values())}")
    return panel, date_values, excluded, counts


def prepare(rows, additive):
    gaps = [gaps for _, gaps in rows]
    m = len(gaps[0])
    sizes = list(map(sum if additive else prod, gaps))
    minima = list(map(min, gaps))
    logged = [list(map(log, row)) for row in gaps]
    log_means = list(map(mean, logged))
    pairs = []
    remaining_counts = []
    for step, recipient in enumerate(sorted(range(len(rows)), key=sizes.__getitem__)):
        choices = {}
        for donor, shape in enumerate(gaps):
            if additive:
                shift = (sizes[recipient] - sizes[donor]) / m
                if minima[donor] + shift > FLOOR:
                    choices[donor] = metrics([log(gap + shift) for gap in shape])
            elif minima[donor] ** m * sizes[recipient] > FLOOR ** m * sizes[donor]:
                shift = log_means[recipient] - log_means[donor]
                choices[donor] = metrics([gap + shift for gap in logged[donor]])
        if recipient not in choices:
            raise AssertionError("Identity match lost")
        pairs.append(choices)
        remaining_counts.append(len(choices) - step)
    return pairs, remaining_counts


def draw_cell(pairs, random):
    used = set()
    chosen = []
    for options in pairs:
        donor = random.choice([index for index in options if index not in used])
        used.add(donor)
        chosen.append(options[donor])
    return association(chosen)


def wilson(count):
    fraction = count / DRAWS
    z = 1.959963984540054
    denominator = 1 + z * z / DRAWS
    center = (fraction + z * z / (2 * DRAWS)) / denominator
    width = z * sqrt((fraction * (1 - fraction) + z * z / (4 * DRAWS)) / DRAWS) / denominator
    return [max(0, center - width), min(1, center + width)]


def compare(observed, simulation):
    lower = sum(value <= observed for value in simulation)
    upper = sum(value >= observed for value in simulation)
    bounds = (wilson(lower), wilson(upper))
    tails = [(1 + count) / (DRAWS + 1) for count in (lower, upper)]
    if any(lo <= 0.025 <= hi for lo, hi in bounds):
        verdict = "unresolved Monte Carlo cutoff"
    else:
        verdict = "incompatible" if min(tails) <= 0.025 else "compatible"
    cuts = quantiles(simulation, n=40, method="inclusive")
    return {
        "observed": observed, "mean": mean(simulation), "sd": pstdev(simulation),
        "central_95": [cuts[0], cuts[-1]], "counts": [lower, upper],
        "tails": tails, "wilson": bounds, "verdict": verdict,
    }


def simulate(panel, observed, additive, seed):
    dates = sorted(observed)
    prepared = defaultdict(list)
    matching = []
    for (date, _), rows in panel.items():
        pairs, counts = prepare(rows, additive)
        prepared[date].append(pairs)
        matching.append(counts)
    random = Random(seed)
    daily = {date: [] for date in dates}
    pooled = []
    constant = 0
    for _ in range(DRAWS):
        daily_values = []
        for date in dates:
            rhos = [draw_cell(pairs, random) for pairs in prepared[date]]
            constant += sum(rho is None for rho in rhos)
            daily_values.append(mean([0 if rho is None else rho for rho in rhos]))
            daily[date].append(daily_values[-1])
        pooled.append(mean(daily_values))
    observed_mean = mean(observed.values())
    overall = compare(observed_mean, pooled)
    omitted = {}
    factor = len(dates) - 1
    for date in dates:
        reduced_observed = mean([score for other, score in observed.items() if other != date])
        reduced_draws = [(total * len(dates) - one) / factor for total, one in zip(pooled, daily[date])]
        omitted[date] = compare(reduced_observed, reduced_draws)
    log_counts = sorted(sum(map(log, counts)) for counts in matching)
    largest = max(dates, key=lambda date: (sum(len(rows) for key, rows in panel.items() if key[0] == date), date))
    return {
        "overall": overall, "constant_cell_draws": constant,
        "minimum_log_matchings": log_counts[0], "median_log_matchings": log_counts[len(log_counts) // 2],
        "cells_with_forced_steps": sum(1 in counts for counts in matching),
        "cells_with_one_matching": sum(all(count == 1 for count in counts) for counts in matching),
        "largest_date_omitted": omitted[largest],
        "omit_observed_range": [min(result["observed"] for result in omitted.values()), max(result["observed"] for result in omitted.values())],
        "omit_difference_range": [min(result["observed"] - result["mean"] for result in omitted.values()), max(result["observed"] - result["mean"] for result in omitted.values())],
        "omit_lower_tail_range": [min(result["tails"][0] for result in omitted.values()), max(result["tails"][0] for result in omitted.values())],
        "omit_upper_tail_range": [min(result["tails"][1] for result in omitted.values()), max(result["tails"][1] for result in omitted.values())],
        "omit_verdict_changes": sum(result["verdict"] != overall["verdict"] for result in omitted.values()),
    }, {
        "largest_date": largest, "omissions": omitted,
        "daily": {date: {"observed": observed[date], "null_mean": mean(daily[date]),
                         "difference": observed[date] - mean(daily[date])} for date in dates},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("--private-details", type=Path)
    args = parser.parse_args()
    panel, observed, excluded, counts = read_cells(args.catalogue)
    additive, additive_details = simulate(panel, observed, True, 246254)
    proportional, proportional_details = simulate(panel, observed, False, 246255)
    if args.private_details:
        args.private_details.write_text(json.dumps({
            "cells": [[date, clicks, [line for line, _ in rows]] for (date, clicks), rows in panel.items()],
            "excluded": excluded, "additive": additive_details, "proportional": proportional_details,
        }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "counts_eligible_codas_cells_dates": counts,
        "excluded_by_rule": {reason: len(lines) for reason, lines in excluded.items()},
        "additive": additive, "proportional": proportional,
    }, indent=2))


if __name__ == "__main__":
    main()
