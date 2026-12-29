"""Independently recount pinned ADEON opportunities, changes and reported contrasts."""

import argparse
import csv
import json
import math
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path

PINS = (
    "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e",
    "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
)


def load(path, expected):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != expected:
        raise ValueError(f"Wrong input bytes: {path}")
    return list(csv.DictReader(StringIO(blob.decode("utf-8"))))


def timestamp(basename):
    match = re.fullmatch(r"amar705\.(2019|2020)(\d\d\d\dT\d{6}Z)\.flac", basename, re.I)
    return datetime.strptime("".join(match.groups()), "%Y%m%dT%H%M%SZ") if match else None


def measurements(rows, clocks):
    ledger = {}
    for row in rows:
        rec = Path(row["recording"]).name
        clock = timestamp(rec)
        if clock is None or row["station_day"][:3].lower() != "ble":
            continue
        date_key = row["station_day"][3:]
        total, index, source = map(int, (row["windows"], row["window"], row["whale"]))
        expected = clock.strftime("%Y%m%d"), total
        if date_key != expected[0] or clocks.setdefault(rec, (clock, total)) != (clock, total):
            raise ValueError(f"Conflicting timing for {rec}")
        key = rec, index, source
        if key in ledger or index not in range(total):
            raise ValueError(f"Invalid observation key {key}")
        value = Decimal(row["range"]) if row["range"].strip() else Decimal("NaN")
        ledger[key] = value if value.is_finite() and value > 0 else None
    return ledger


def clusters(clocks):
    merged = defaultdict(set)
    for start, count in clocks.values():
        date = start.date()
        last = (start + timedelta(seconds=30 * count)).date()
        for delta in range((last - date).days):
            left = date + timedelta(days=delta)
            right = left + timedelta(days=1)
            merged[left].add(right)
            merged[right].add(left)
    mapping = {}
    for rec, (start, _) in clocks.items():
        connected, pending = {start.date()}, [start.date()]
        while pending:
            todo = pending.pop()
            found = merged[todo] - connected
            connected.update(found)
            pending.extend(found)
        mapping[rec] = start.date().isoformat(), min(connected).isoformat()
    return mapping


def mean_vector(rows):
    return [math.fsum(column) / len(column) for column in zip(*rows)]


def averages(values, dates):
    hierarchy = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (rec, _, _), numbers in values.items():
        date, group = dates[rec]
        hierarchy[group][date][rec].append(numbers)
    return {
        group: mean_vector([mean_vector([mean_vector(items) for items in files.values()])
                            for files in days.values()])
        for group, days in sorted(hierarchy.items())
    }


def differential(items):
    log = [value.ln() for value in items]
    ratio1, ratio2 = items[1] * items[2], items[0] * items[3]
    if ratio1 == ratio2:
        return 0.0
    return float(log[2] - log[3] - log[0] + log[1])


def rounding_class(items):
    delta = Decimal("0.5")
    adjusted_bounds = [-delta, delta]
    logs = [
        float(sum((items[i] + adjustment).ln() for i in (1, 2))
              - sum((items[i] - adjustment).ln() for i in (0, 3)))
        for adjustment in adjusted_bounds
    ]
    positive = (items[1] - delta) * (items[2] - delta) > (items[0] + delta) * (items[3] + delta)
    negative = (items[1] + delta) * (items[2] + delta) < (items[0] - delta) * (items[3] - delta)
    return positive - negative, logs[0] >= 0.05 or logs[1] <= -0.05


def from_pairs(rows):
    return {
        (Path(row["recording"]).name, *sorted((int(row["whale_a"]), int(row["whale_b"]))))
        for row in rows if timestamp(Path(row["recording"]).name)
    }


def available(pair, ledger, clocks):
    rec, a, b = pair
    windows = range(clocks[rec][1]) if rec in clocks else ()
    return {
        i: (ledger[rec, i, a], ledger[rec, i, b])
        for i in windows if ledger.get((rec, i, a)) and ledger.get((rec, i, b))
    }


def assert_equal(left, right):
    if left != right:
        raise ValueError(f"Independent recount differs: {left!r} vs {right!r}")


def assert_vector(left, right):
    if len(left) != len(right) or any(
        not math.isclose(a, b, rel_tol=0, abs_tol=2e-14) for a, b in zip(left, right)
    ):
        raise ValueError(f"Independent numeric recount differs: {left!r} vs {right!r}")


def expected_coverage(pairs, dates):
    files = {rec for rec, _, _ in pairs}
    seen = [dates[rec] for rec in files if rec in dates]
    return dict(pairs=len(pairs), recordings=len(files), utc_dates=len({d for d, _ in seen}),
                date_groups=len({g for _, g in seen}))


def bootstrap_check(groups):
    if not groups:
        return None
    rng = random.Random(6601)
    points = list(groups.values())
    size = len(points)
    results = [[], [], []]
    for _ in range(2000):
        selected = [points[rng.randrange(size)] for _ in points]
        means = mean_vector([(point[0] - 0.5, point[2] - point[1], point[3] - point[1])
                             for point in selected])
        for metric, mean in zip(results, means):
            metric.append(mean)
    return [[linear_percentile(metric, p) for p in (0.025, 0.975)] for metric in results]


def linear_percentile(values, p):
    ordered = sorted(values)
    index = p * (len(ordered) - 1)
    lo, hi = math.floor(index), math.ceil(index)
    return math.fsum((ordered[lo] * (hi - index), ordered[hi] * (index - lo)))


def recount(corrected, original, pairs, clocks, cases, report):
    counts, strong = Counter(), [0, 0]
    quartets, short, joined = {}, {}, {}
    magnitudes, primary = {}, {}
    dates = clusters(clocks)

    assert_equal(set(cases), pairs)
    no_common_windows = 0
    for pair in sorted(pairs):
        observed = available(pair, corrected, clocks)
        old = available(pair, original, clocks)
        dates_four = next((tuple(range(i, i + 16, 5)) for i in observed
                           if i + 5 in observed and i + 10 in observed and i + 15 in observed), ())
        dates_two = next(((i, i + 5) for i in observed if i + 5 in observed), ())
        case = cases[pair]
        assert_equal(len(observed), case["common_usable_windows"])
        no_common_windows += not observed
        assert_equal(dates_four, tuple(case["quartet"]))
        assert_equal(dates_two, tuple(case["two_windows"]))
        assert_equal(bool(dates_four), "primary" in case)
        assert_equal(bool(dates_two and all(i in old for i in dates_two)), "projection" in case)
        if dates_four:
            quartets[pair] = dates_four
            ranges = [value for i in dates_four for value in observed[i]]
            first, second = differential(ranges[:4]), differential(ranges[4:])
            same_direction = 0.5 if first * second == 0 else float(first * second > 0)
            primary[pair] = same_direction, abs(second - first), abs(second + first), abs(second)
            recorded = case["primary"]
            assert_vector((first, second), (recorded["early"], recorded["late"]))
            assert_vector(primary[pair], recorded["metrics"])
        if not dates_two:
            continue
        short[pair] = dates_two
        if any(i not in old for i in dates_two):
            continue
        joined[pair] = dates_two
        old_values = [value for i in dates_two for value in old[i]]
        new_values = [value for i in dates_two for value in observed[i]]
        old_sign, old_strong = rounding_class(old_values)
        new_sign, new_strong = rounding_class(new_values)
        counts[old_sign, new_sign] += 1
        strong[0] += old_strong
        strong[1] += new_strong
        magnitudes[pair] = abs(differential(old_values)), abs(differential(new_values))
        assert_equal(case["projection"]["signs"], [old_sign, new_sign])
        assert_equal(case["projection"]["substantial"], [old_strong, new_strong])
        assert_vector(case["projection"]["magnitudes"], magnitudes[pair])

    for code, records in (("catalogue", pairs), ("quartet", quartets),
                          ("two_windows", short), ("two_windows_joined", joined)):
        assert_equal(expected_coverage(records, dates), report[code])
    assert_equal(len(short) - len(joined), report["projection_missing_original"])
    assert_equal(no_common_windows, report["pairs_without_common_usable_window"])
    matrix = [[counts[a, b] for b in (-1, 0, 1)] for a in (-1, 0, 1)]
    assert_equal(matrix, report["projection_sign_matrix_original_by_corrected"])
    assert_equal(counts[1, -1] + counts[-1, 1], report["projection_reversals"])
    resolved = sum(counts[a, b] for a in (-1, 1) for b in (-1, 1))
    assert_equal(resolved, report["projection_both_resolved"])
    reversals = counts[1, -1] + counts[-1, 1]
    assert_vector((reversals / len(joined), reversals / resolved),
                  (report["projection_reversal_rate_all"], report["projection_reversal_rate_resolved"]))
    assert_equal(strong, report["projection_at_least_005_original_corrected"])

    groups = averages(primary, dates)
    assert_equal(set(groups), set(report["primary_group_metrics"]))
    for group, vector in groups.items():
        assert_vector(vector, report["primary_group_metrics"][group])
        leave_out = [row for date, row in groups.items() if date != group]
        assert_vector(mean_vector(leave_out), report["leave_one_group_out"][group])
    assert_vector(mean_vector(list(groups.values())), report["primary_metrics_concordance_actual_swap_zero"])
    for original_bounds, verified_bounds in zip(report["primary_contrast_intervals"], bootstrap_check(groups)):
        assert_vector(original_bounds, verified_bounds)
    projected = averages(magnitudes, dates)
    assert_equal(set(projected), set(report["projection_group_metrics"]))
    for group, vector in projected.items():
        assert_vector(vector, report["projection_group_metrics"][group])
    assert_vector(mean_vector(list(projected.values())), report["projection_mean_abs_original_corrected"])

    # A calibration draw only removes pairs. The observed masks already
    # contain fewer than eight groups, so no simulated draw can pass.
    if len(groups) >= 8:
        raise ValueError("Cannot certify the calibration by the structural coverage bound")
    for level in ("0.0", "0.02", "0.05"):
        assert_equal(report["calibration"][level],
                     dict(draws=400, null_support=0, planted_support=0, too_few_date_groups=400))
    assert_equal(report["primary_verdict"], "inconclusive")
    print(f"Independent recount: {len(quartets)} quartets on {len(groups)} date groups; "
          f"{report['projection_reversals']}/{len(joined)} robust reversals "
          f"({resolved} jointly resolved); intervals and calibration coverage bound agree.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corrected")
    parser.add_argument("original")
    parser.add_argument("pairs")
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    clocks = {}
    corrected = measurements(load(args.corrected, PINS[0]), clocks)
    original = measurements(load(args.original, PINS[1]), clocks)
    pair_list = from_pairs(load(args.pairs, PINS[2]))
    source = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = {tuple(row["pair"]): row for row in source["cases"]}
    assert_equal(len(cases), len(source["cases"]))
    recount(corrected, original, pair_list, clocks, cases, source["aggregate"])


if __name__ == "__main__":
    main()
