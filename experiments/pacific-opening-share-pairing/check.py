#!/usr/bin/env python3
"""Independent row, Cartesian pairing and date-bootstrap recount."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
from itertools import groupby, product
import json
import math
from pathlib import Path
import random
from statistics import correlation, mean

EXPECTED_HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def numeric(text):
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def read_rows(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != EXPECTED_HASH:
        raise ValueError("unexpected input digest")
    panel = defaultdict(list)
    totals = dict.fromkeys(("not_panel", "bad_date", "bad_key", "bad_gaps", "coarse", "eligible"), 0)
    missing = ("", "na", "nan", "#n/a")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.reader(stream)
        columns = [column for column in next(table)]
        for fields in table:
            row = dict(zip(columns, map(str.strip, fields), strict=True))
            clan = row["clan_name"]
            count = numeric(row["nclicks"])
            if clan not in ("REG", "SH", "FP") or count is None or not count.is_finite() or count != 5:
                totals["not_panel"] += 1
                continue
            try:
                when = datetime.strptime(row["date"], "%Y-%m-%d").date()
                year = numeric(row["year"])
                assert when.isoformat() == row["date"]
                assert year is not None and year.is_finite() and when.year == year
            except (ValueError, AssertionError):
                totals["bad_date"] += 1
                continue
            label = row["coda_type"].lower()
            keys = row["loc"], row["grpvar"], row["coda_type"]
            if (
                any(value.lower() in missing for value in keys)
                or label in ("i", "noise", "-noise") or label.endswith("-noise")
            ):
                totals["bad_key"] += 1
                continue
            readings = [row["ICI" + str(i)] for i in range(1, 31)]
            start = [numeric(text) for text in readings[:4]]
            allowed = all(value is not None and value.is_finite() and value >= Decimal(".015") for value in start)
            for text in readings[4:]:
                if text.lower() not in missing:
                    value = numeric(text)
                    if value is None or not value.is_finite() or value != 0:
                        allowed = False
            if not allowed:
                totals["bad_gaps"] += 1
                continue
            if (1992, 6, 1) <= (when.year, when.month, when.day) <= (1993, 4, 30):
                millisecond_grid = Decimal(".005")
                errors = [abs(value - round(value / millisecond_grid) * millisecond_grid) for value in start]
                if max(errors) < Decimal(".000051"):
                    totals["coarse"] += 1
                    continue
            totals["eligible"] += 1
            panel[(when.isoformat(), *keys, clan)].append(tuple(map(Fraction, start)))
    if sum(totals.values()) != 24237:
        raise AssertionError("unexpected data row count")
    return totals, panel


def ranks(values):
    ranked = [0.0] * len(values)
    position = 0
    for _, tied in groupby(sorted(range(len(values)), key=values.__getitem__), key=values.__getitem__):
        members = list(tied)
        size = len(members)
        midpoint = position + (size + 1) / 2
        for i in members:
            ranked[i] = midpoint
        position += size
    return ranked


def rho(x, y):
    if min(x) == max(x) or min(y) == max(y):
        return None
    return correlation(ranks(x), ranks(y))


def compare(rows):
    first = [row[0] for row in rows]
    rest = [row[1] + row[2] + row[3] for row in rows]
    real_spans = [a + b for a, b in zip(first, rest)]
    real_rho = rho([a / span for a, span in zip(first, real_spans)], real_spans)
    synthetic_shares = []
    synthetic_spans = []
    for a, b in product(first, rest):
        duration = a + b
        synthetic_shares.append(a / duration)
        synthetic_spans.append(duration)
    return real_rho, rho(synthetic_shares, synthetic_spans), rho(first, rest)


def recount(panel, sensitivity):
    flow = dict.fromkeys(
        ("removed_duplicates", "sparse_strata", "sparse_marks", "degenerate_strata", "degenerate_marks"),
        0,
    )
    dates = defaultdict(list)
    for key, marks in panel.items():
        subset = []
        for mark in marks:
            if sensitivity and any(max(map(abs, (u - v for u, v in zip(mark, earlier)))) <= Fraction(1, 500)
                                   for earlier in subset):
                flow["removed_duplicates"] += 1
            else:
                subset.append(mark)
        n = len(subset)
        if n < 6:
            flow["sparse_marks"] += n
            flow["sparse_strata"] += 1
            continue
        real, synthetic, disjoint = compare(subset)
        if real is None or synthetic is None:
            flow["degenerate_marks"] += n
            flow["degenerate_strata"] += 1
            continue
        dates[key[0]].append((n, real, synthetic, disjoint))

    daily = {}
    for date, cells in sorted(dates.items()):
        marks = sum(row[0] for row in cells)
        actual = math.fsum(row[0] * row[1] for row in cells) / marks
        control = math.fsum(row[0] * row[2] for row in cells) / marks
        excluded = [row for row in cells if row[3] is None]
        missing_marks = sum(row[0] for row in excluded)
        diagnostic = None
        if marks != missing_marks:
            diagnostic = math.fsum(row[0] * row[3] for row in cells if row[3] is not None) / (marks - missing_marks)
        daily[date] = dict(
            marks=marks, strata=len(cells), observed=actual, control=control,
            contrast=actual - control, disjoint=diagnostic,
            disjoint_missing_strata=len(excluded), disjoint_missing_marks=missing_marks,
        )

    contrasts = [day["contrast"] for day in daily.values()]
    n_days = len(daily)
    largest = None
    omitted = None
    deletion = None
    bounds = None
    if n_days > 0:
        generator = random.Random(20261229)
        samples = []
        for _ in range(10000):
            samples.append(math.fsum(contrasts[generator.randrange(n_days)] for _ in daily) / n_days)
        samples.sort()
        bounds = []
        for quantile in (0.025, 0.975):
            index = (len(samples) - 1) * quantile
            down, up = math.floor(index), math.ceil(index)
            bounds.append((up - index) * samples[down] + (index - down) * samples[up])
    if n_days > 1:
        largest = sorted(daily, key=lambda day: (-daily[day]["marks"], day))[0]
        without = {
            day: math.fsum(daily[other]["contrast"] for other in daily if other != day) / (n_days - 1)
            for day in daily
        }
        deletion = [min(without.values()), max(without.values())]
        omitted = without[largest]

    verdict = "inconclusive"
    if n_days >= 12:
        minimum = min(bounds[0], deletion[0])
        maximum = max(bounds[1], deletion[1])
        if maximum < -0.05:
            verdict = "extra_negative"
        elif minimum > 0.05:
            verdict = "attenuation"
        elif -0.05 <= minimum <= maximum <= 0.05:
            verdict = "within_margin"

    disjoint_values = [row["disjoint"] for row in daily.values() if row["disjoint"] is not None]
    return dict(
        flow=flow, dates=daily, n_dates=n_days, decision=verdict, largest_date=largest,
        n_marks=sum(row["marks"] for row in daily.values()), n_strata=sum(row["strata"] for row in daily.values()),
        observed=mean(row["observed"] for row in daily.values()) if daily else None,
        control=mean(row["control"] for row in daily.values()) if daily else None,
        contrast=mean(contrasts) if daily else None, interval=bounds, leave_one_out=deletion,
        without_largest=omitted,
        positive_dates=sum(value > 0 for value in contrasts), negative_dates=sum(value < 0 for value in contrasts),
        zero_dates=sum(value == 0 for value in contrasts),
        disjoint=mean(disjoint_values) if disjoint_values else None,
        disjoint_missing_dates=n_days - len(disjoint_values),
        disjoint_missing_strata=sum(row["disjoint_missing_strata"] for row in daily.values()),
        disjoint_missing_marks=sum(row["disjoint_missing_marks"] for row in daily.values()),
    )


def verify(rebuilt, recorded, path=""):
    if type(rebuilt) is not type(recorded):
        raise AssertionError(f"{path}: mismatched types for {rebuilt!r} and {recorded!r}")
    if isinstance(rebuilt, dict):
        assert rebuilt.keys() == recorded.keys(), path
        return max((verify(value, recorded[key], f"{path}/{key}") for key, value in rebuilt.items()), default=0.0)
    if isinstance(rebuilt, list):
        assert len(rebuilt) == len(recorded), path
        return max((verify(a, b, f"{path}/{i}") for i, (a, b) in enumerate(zip(rebuilt, recorded))), default=0.0)
    if isinstance(rebuilt, float):
        error = abs(rebuilt - recorded)
        assert error <= 1e-10, (path, rebuilt, recorded)
        return error
    assert rebuilt == recorded, (path, rebuilt, recorded)
    return 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--expected", type=Path, required=True)
    args = parser.parse_args()
    flow, panel = read_rows(args.data)
    result = {
        "sha256": EXPECTED_HASH, "flow": flow,
        "primary": recount(panel, False), "deduplicate": recount(panel, True),
    }
    discrepancy = verify(result, json.loads(args.expected.read_text(encoding="utf-8")))
    print(f"INDEPENDENT_CHECK_PASS max_abs_diff={discrepancy:.3g}")


if __name__ == "__main__":
    main()
