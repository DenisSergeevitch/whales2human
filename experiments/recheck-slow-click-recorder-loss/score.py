"""Audit short hunting-click detection counts by slow-tick provenance."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from fractions import Fraction
import gzip
from hashlib import sha1
import io
import json
from math import isfinite, sqrt
import re
import subprocess


REV = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
BLOBS = {
    "2022": "59a408ef163af985558acaaf8cde454271fc2638",
    "2023": "acabb3cc29c1ec02b9f23cab0111a1387c591061",
    "2024": "f5a046ad3c739bfe9f8ec57d5780e022498413d3",
}
LABELS = ("detector_backed", "interpolation_compatible")
REASONS = ("edge", "competing_tick", "prior_marks", "prior_pace", "qualified")
FIELDS = ("season", "recording", "case", "tick", "label", "status",
          "before", "after", "recovery_1", "recovery_2", "recovery_3")


def ticks(source):
    tokens = source.split()
    if not all(re.fullmatch(r"-?\d+\.\d{4}", token) for token in tokens):
        raise ValueError("Unexpected timestamp precision")
    values = tuple(int(token.replace(".", "")) for token in tokens)
    if not values or any(left >= right for left, right in zip(values, values[1:])):
        raise ValueError("Empty or unordered timestamps")
    return values


def load():
    cases = {}
    for season, digest in BLOBS.items():
        path = f"{REV}:experiments/slow-click-beat/trains-{season}.csv.gz"
        raw = subprocess.check_output(["git", "show", path])
        if sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != digest:
            raise ValueError(f"Git blob mismatch for {path}")
        reader = csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf-8")))
        fields = ["recording", "case", "caller", "listener", "snr", "slow_clicks", "hunting_clicks"]
        if reader.fieldnames != fields:
            raise ValueError(f"Unexpected columns in {path}")
        for row in reader:
            key = season, row["recording"], row["case"]
            if key in cases or set(row) != set(fields):
                raise ValueError(f"Invalid row {key}")
            if not all(isfinite(float(row[field])) for field in ("caller", "listener", "snr")):
                raise ValueError(f"Nonfinite metadata in {key}")
            day = date.fromisoformat(row["recording"].split(".")[1][:8])
            slow = ticks(row["slow_clicks"])
            hunt = ticks(row["hunting_clicks"])
            cases[key] = (day, (season, row["recording"], Fraction(row["caller"]), slow), hunt)
    return cases


def hunt_gate(hunt, center):
    left = bisect_left(hunt, center - 20000)
    right = bisect_left(hunt, center - 2500)
    if right - left < 3:
        return "prior_marks"
    first, middle, last = hunt[right - 3:right]
    smaller, larger = sorted((middle - first, last - middle))
    if not (2500 < smaller and larger < 16000 and 4 * larger <= 5 * smaller):
        return "prior_pace"
    return "qualified"


def opportunities(cases):
    clocks = defaultdict(set)
    for _, bout, _ in cases.values():
        for mark in bout[-1]:
            clocks[bout[:2]].add((mark, bout))
    clocks = {key: sorted(mark for mark, _ in values) for key, values in clocks.items()}
    for key, (_, bout, hunt) in cases.items():
        slow = bout[-1]
        clock = clocks[bout[:2]]
        for before, center, after in zip(slow, slow[1:], slow[2:]):
            label = LABELS[abs(2 * center - before - after) <= 2]
            if center - 20000 < slow[0] or center + 10000 > slow[-1]:
                status = "edge"
            elif bisect_left(clock, center + 10000) - bisect_right(clock, center - 10000) > 1:
                status = "competing_tick"
            else:
                status = hunt_gate(hunt, center)
            counts = [""] * 5
            if status == "qualified":
                cuts = [bisect_left(hunt, center + offset) for offset in
                        (-2500, 0, 2500, 5000, 7500, 10000)]
                counts = [right - left for left, right in zip(cuts, cuts[1:])]
            yield (*key, center, label, status, *counts)


def mean(values):
    values = list(values)
    return sum(values, Fraction()) / len(values)


def rounded(value):
    return round(float(value), 9)


def panel(events, cases, keys, labels):
    weeks = defaultdict(list)
    counts = [0] * 5
    selected = {}
    for key in keys:
        rows = [item for label in labels for item in events[key].get(label, [])]
        if not rows:
            continue
        selected[key] = rows
        day = cases[key][0]
        counts = [previous + sum(row[index] for row in rows)
                  for index, previous in enumerate(counts)]
        weeks[day - timedelta(days=day.weekday())].append(
            mean(row[0] - row[1] for row in rows))
    tick_count = sum(map(len, selected.values()))
    measure = mean(map(mean, weeks.values())) if weeks else None
    return {
        "cases": len(selected),
        "bouts": len({cases[key][1] for key in selected}),
        "recordings": len({key[:2] for key in selected}),
        "dates": len({cases[key][0] for key in selected}),
        "weeks": len(weeks),
        "deployments": len({key[0] for key in selected}),
        "case_ticks": tick_count,
        "counts": counts,
        "after_before": rounded(Fraction(counts[1], counts[0])) if counts[0] else None,
        "loss": rounded(measure) if measure is not None else None,
    }


def summarize(rows, cases):
    events = defaultdict(lambda: defaultdict(list))
    tally = Counter()
    for row in rows:
        label, status = row[4:6]
        tally[label, status] += 1
        if status == "qualified":
            events[row[:3]][label].append(row[6:])
    common = {key for key in events if all(events[key].get(label) for label in LABELS)}
    paired = defaultdict(list)
    by_season = defaultdict(lambda: defaultdict(list))
    for key in common:
        day = cases[key][0]
        week = day - timedelta(days=day.weekday())
        detector, compatible = [events[key][label] for label in LABELS]
        difference = mean(b - a for b, a, *_ in detector) - mean(b - a for b, a, *_ in compatible)
        paired[week].append((difference, len(detector) + len(compatible)))
        by_season[key[0]][week].append(difference)
    week_means = {week: mean(value for value, _ in items) for week, items in paired.items()}
    point = mean(week_means.values()) if week_means else None
    sizes = {week: sum(count for _, count in items) for week, items in paired.items()}
    largest = min(sizes, key=lambda item: (-sizes[item], item)) if sizes else None
    reduced = mean(value for week, value in week_means.items() if week != largest) if len(sizes) > 1 else None
    stderr = interval = None
    if len(week_means) >= 3:
        n = len(week_means)
        leave = [(point * n - value) / (n - 1) for value in week_means.values()]
        stderr = sqrt(float(Fraction(n - 1, n) * sum((value - point)**2 for value in leave)))
        interval = [rounded(float(point) + sign * 1.96 * stderr) for sign in (-1, 1)]
    return {
        "input_cases": len(cases),
        "eligibility": {label: {reason: tally[label, reason] for reason in REASONS} for label in LABELS},
        "panels": {
            "all_native": panel(events, cases, events, LABELS),
            "detector_native": panel(events, cases, events, LABELS[:1]),
            "all_common": panel(events, cases, common, LABELS),
            "detector_common": panel(events, cases, common, LABELS[:1]),
            "compatible_common": panel(events, cases, common, LABELS[1:]),
        },
        "paired": {
            "difference": rounded(point) if point is not None else None,
            "stderr": rounded(stderr) if stderr is not None else None,
            "interval": interval,
            "largest_week": largest.isoformat() if largest else None,
            "without_largest_week": rounded(reduced) if reduced is not None else None,
            "deployment": {season: rounded(mean(map(mean, weeks.values())))
                           for season, weeks in sorted(by_season.items())},
            "weekly_case_means": {week.isoformat(): rounded(value)
                                  for week, value in sorted(week_means.items())},
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", help="Optional path outside the repository for the per-tick CSV")
    args = parser.parse_args()
    cases = load()
    rows = list(opportunities(cases))
    if args.audit:
        with open(args.audit, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(FIELDS)
            writer.writerows(rows)
    print(json.dumps(summarize(rows, cases), indent=2))


if __name__ == "__main__":
    main()
