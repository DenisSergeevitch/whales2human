"""Output and grouping for the two independently reconstructed case sets."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, fields
from datetime import date
import json
import math
from pathlib import Path
import random


@dataclass(frozen=True, order=True)
class Case:
    day: date
    target: date
    unit: str
    a: int
    b: int
    c: int
    history: int
    sb: int
    sc: int
    loci: int
    gb: int
    gc: int
    yb: int | None
    yc: int | None
    compact: bool

    def opposed(self):
        return (self.sb - self.sc) * (self.gb - self.gc) < 0


def compare_private(path, cases):
    with Path(path).open(encoding="utf-8", newline="") as file:
        expected = list(csv.reader(file))
    if expected != [list(map(str, row)) for row in private_rows(cases)]:
        raise ValueError("Case-by-case replay differs")


def private_rows(cases):
    columns = [f.name for f in fields(Case)]
    yield columns
    for case in sorted(cases):
        yield [getattr(case, col) for col in columns]


def weighted_interval(cases, values, weights, group):
    totals = defaultdict(lambda: [0, 0])
    for case, value, weight in zip(cases, values, weights):
        row = totals[group(case)]
        row[0] += value * weight
        row[1] += weight
    groups = [totals[key] for key in sorted(totals)]
    rng = random.Random(261226)
    draws = []
    for _ in range(10000):
        draw = rng.choices(groups, k=len(groups))
        draws.append(sum(a for a, _ in draw) / sum(b for _, b in draw))
    draws.sort()

    def percentile(fraction):
        position = fraction * (len(draws) - 1)
        lower = math.floor(position)
        return draws[lower] + (position - lower) * (draws[lower + 1] - draws[lower])

    return percentile(0.025), percentile(0.975)


def omissions(cases, values, group):
    grouped = defaultdict(list)
    for case, value in zip(cases, values):
        grouped[group(case)].append((case.day, value))
    results = []
    for removed in sorted(grouped):
        remaining = defaultdict(list)
        for key, rows in grouped.items():
            if key != removed:
                for day, value in rows:
                    remaining[day].append(value)
        if remaining:
            results.append(sum(sum(v) / len(v) for v in remaining.values()) / len(remaining))
    return [min(results), max(results)] if results else None


def unit(case):
    return case.unit


def season(case):
    return case.day.year


def target_day(case):
    return case.target


def difference(cases, values, weights, include_targets=False):
    groups = [unit, season]
    intervals = [weighted_interval(cases, values, weights, group) for group in groups]
    stats = {
        "mean": sum(v * w for v, w in zip(values, weights)) / sum(weights),
        "interval": [min(x[0] for x in intervals), max(x[1] for x in intervals)],
        "omit_unit": omissions(cases, values, unit),
        "omit_season": omissions(cases, values, season),
    }
    if include_targets:
        stats["omit_return_date"] = omissions(cases, values, target_day)
    return stats


def scope(cases):
    return {
        "cases": len(cases),
        "index_dates": len({case.day for case in cases}),
        "return_dates": len({case.target for case in cases}),
        "units": len({case.unit for case in cases}),
        "seasons": len({case.day.year for case in cases}),
        "distinct_trios": len({tuple(sorted((case.a, case.b, case.c))) for case in cases}),
        "repeated_trios": sum(count > 1 for count in Counter(
            tuple(sorted((case.a, case.b, case.c))) for case in cases).values()),
    }


def group_support(cases):
    return {key: {"cases": len(rows), "index_dates": len({case.day for case in rows})}
            for key, rows in sorted(bucket(cases, unit).items())}


def bucket(cases, keyer):
    result = defaultdict(list)
    for case in cases:
        result[keyer(case)].append(case)
    return result


def weights_for(cases):
    dates = Counter(case.day for case in cases)
    return [1 / dates[case.day] for case in cases]


def mean(values, weights):
    return sum(v * w for v, w in zip(values, weights)) / sum(weights)


def primary(cases):
    result = scope(cases)
    result["by_unit"] = group_support(cases)
    result["by_index_season"] = {key: len(value) for key, value in sorted(bucket(cases, season).items())}
    result["index_date_case_count_range"] = count_range(cases, lambda case: case.day)
    result["return_date_case_count_range"] = count_range(cases, target_day)
    result["verdict"] = "unresolved"
    if not cases:
        return result
    history = [case.yb if case.sb > case.sc else case.yc for case in cases]
    markers = [case.yb if case.gb > case.gc else case.yc for case in cases]
    counts = Counter(zip(history, markers))
    weights = weights_for(cases)
    result["matches"] = {key: counts[values] for key, values in
                         (("history_only", (1, 0)), ("markers_only", (0, 1)),
                          ("both", (1, 1)), ("neither", (0, 0)))}
    result["history"] = mean(history, weights)
    result["markers"] = mean(markers, weights)
    contrast = difference(cases, [h - g for h, g in zip(history, markers)], weights, True)
    result["contrast"] = contrast
    if result["index_dates"] >= 20 and result["units"] >= 4 and result["seasons"] >= 4:
        if min(contrast["interval"][0], contrast["omit_unit"][0], contrast["omit_season"][0]) > 0:
            result["verdict"] = "history"
        if max(contrast["interval"][1], contrast["omit_unit"][1], contrast["omit_season"][1]) < 0:
            result["verdict"] = "markers"
    return result


def count_range(cases, key):
    counts = Counter(key(case) for case in cases).values()
    return [min(counts), max(counts)] if counts else None


def probability_forecasts(case):
    p0 = (case.sb + case.sc + 2) / (2 * case.history + 4)
    history = [(s + 1) / (case.history + 2) for s in (case.sb, case.sc)]
    delta = 0.10 * ((case.gb > case.gc) - (case.gb < case.gc))
    return [(p0, p0), history,
            (clip(p0 + delta), clip(p0 - delta)),
            (clip(history[0] + delta), clip(history[1] - delta))]


def clip(value):
    return max(0, min(value, 1))


def calibration(cases, forecasts):
    result = scope(cases)
    if not cases:
        return result
    names = ("common", "history", "markers", "combined")
    losses = defaultdict(list)
    bias = defaultdict(list)
    for case in cases:
        for name, (b, c) in zip(names, forecasts(case)):
            losses[name].append(((case.yb - b) ** 2 + (case.yc - c) ** 2) / 2)
            bias[name].append((case.yb + case.yc - b - c) / 2)
    weights = weights_for(cases)
    result["loss"] = {name: mean(losses[name], weights) for name in names}
    result["observed_minus_predicted"] = {name: mean(bias[name], weights) for name in names}
    for before, after in (("markers", "history"), ("history", "combined")):
        result[f"{before}_minus_{after}"] = difference(
            cases, [b - a for b, a in zip(losses[before], losses[after])], weights)
    return result


def execute(coverage, cases, output=None, coverage_only=False, forecasts=probability_forecasts):
    cases = sorted(cases)
    opposed = [case for case in cases if case.opposed()]
    compact = [case for case in cases if case.compact]
    compact_opposed = [case for case in opposed if case.compact]
    print(json.dumps({"coverage": coverage, "opposed_scope": scope(opposed)}, sort_keys=True))
    if not coverage_only:
        if output:
            with Path(output).open("w", encoding="utf-8", newline="") as stream:
                csv.writer(stream).writerows(private_rows(cases))
        print(json.dumps({"primary": primary(opposed), "all": calibration(cases, forecasts),
                          "compact_primary": primary(compact_opposed),
                          "compact_all": calibration(compact, forecasts)}, sort_keys=True))
