"""Independently reconstruct the BRAHSS groups, counts, and date contrasts."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import mean


PIN = "c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b"
LABEL = re.compile(r"slap|throw|^(?:half\.breach|breach|inverted\.fluke\.s|inverted\.pec\.sla|inverted\.bilater)$")
UNNAMED = ("", "na", "none", "unknown", "surface.activity", "-")


def real(text):
    try:
        return math.isfinite(float(text))
    except ValueError:
        return False


def seconds(text):
    return sum(n * unit for n, unit in zip(map(int, text.split(":")), (3600, 60, 1)))


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected source digest")
    grouped = defaultdict(list)
    with path.open(encoding="latin-1", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        assert header[1] == "Date" and header[5] == "FocalID" and header[24] == "Behaviour"
        for row in reader:
            values = [field.strip() for field in row[:39]] + [row[106].strip(), row[114].strip()]
            grouped[(values[1], values[5])].append(values)
    return grouped


def check_protocol(arm, observed, located):
    if arm == "UE":
        return "outside_arms", None
    starts = {row[23] for _, row in observed}
    if len(starts) != 1 or re.fullmatch(r"\d{1,2}:\d{2}:\d{2}", next(iter(starts))) is None:
        return "invalid_phase_clock", None
    start = seconds(next(iter(starts)))
    phase_times = defaultdict(list)
    has_prior_shot = False
    for timestamp, row in observed:
        phase_times[row[16]].append(timestamp)
        if row[16] == "B":
            has_prior_shot |= any(real(value) and float(value) > 0 for value in row[39:])
    before = phase_times["B"]
    during = phase_times["D"]
    if not (before and during):
        return "missing_baseline_or_during", start
    if max(before) >= start:
        return "baseline_clock_conflict", start
    if has_prior_shot:
        return "baseline_firing_indication", start
    if not any(start <= timestamp < start + 600 for timestamp in during):
        return "no_recent_during_row", start
    if {row[9] for _, row in observed} != {"N"}:
        return "previous_exposure_flag", start
    for boundary in (start - 1200, start - 600):
        present = {row[16] for timestamp, row in observed if boundary <= timestamp < boundary + 600}
        if present != {"B"}:
            return "pre_windows_without_consistent_baseline_rows", start
    if not located or min(located) > start - 1200:
        return "located_record_less_than_twenty_minutes_before", start
    return "protocol_and_mark_screens_only", start


def check_marks(arm, observed, located):
    if arm == "FA":
        return {"composition": "outside_arms"}
    if {row[9] for _, row in observed} != {"N"}:
        return {"composition": "previous_exposure_flag"}
    if not located:
        return {"composition": "no_located_observation"}
    origin = min(located)
    phases = {row[16] for timestamp, row in observed if origin - 600 <= timestamp < origin + 1200}
    if phases != {"B"} and (arm != "FC" or phases != {"D"}):
        return {"composition": "mixed_or_unsupported_phase", "first_located": origin}
    context = f"{arm}:{next(iter(phases))}"
    windows = [(timestamp, row) for timestamp, row in observed if origin <= timestamp < origin + 1200]
    if any(not real(value) or float(value) != 0 for _, row in windows for value in row[39:]):
        return {"composition": "firing_fields_not_zero", "first_located": origin}
    witnessed = {(timestamp, row[24].lower()) for timestamp, row in windows if row[31] == "Behav.Obs"}
    ties = sum(timestamp == origin for timestamp, _ in witnessed)
    unnamed = Counter(label for timestamp, label in witnessed if timestamp > origin and label in UNNAMED)
    counts = []
    for start, end in ((origin, origin + 600), (origin + 600, origin + 1200)):
        selected = [(timestamp, label) for timestamp, label in witnessed
                    if start <= timestamp < end and timestamp > origin and label not in UNNAMED]
        counts.append((sum(LABEL.search(label) is not None for _, label in selected),
                       len(selected), len({timestamp for timestamp, _ in selected})))
    return {
        "composition": "included" if all(total for _, total, _ in counts) else "empty_classifiable_window",
        "context": context, "first_located": origin, "anchor_ties": ties,
        "methods": sorted({row[31] for _, row in windows}),
        "targets": [n for n, _, _ in counts],
        "totals": [total for _, total, _ in counts],
        "distinct_mark_times": [n for _, _, n in counts],
        "excluded_marks": dict(unnamed),
    }


def audit(groups):
    result = {}
    for (date, group), rows in groups.items():
        arms = {row[15] for row in rows}
        arm = next(iter(arms)) if len(arms) == 1 else "mixed"
        platform = {row[6] for row in rows}
        case = {"arm": arm, "date": date, "rows": len(rows)}
        result[f"{date}/{group}"] = case
        if arm == "AT":
            screen = "AT"
        elif {row[8] for row in rows} != {"Y"}:
            screen = "analysis_flag"
        elif platform not in ({"Boat"}, {"Land"}) or arm not in ("FA", "FC", "UE"):
            screen = "mixed_or_unknown_arm_or_platform"
        elif {row[7] for row in rows} != {"N"}:
            screen = "double_platform"
        else:
            screen = "eligible_metadata"
        case["screen"] = screen
        if screen != "eligible_metadata":
            continue
        case["platform"] = next(iter(platform))
        observed = [(seconds(row[22]), row) for row in rows]
        located = [timestamp for timestamp, row in observed
                   if row[31] in ("CSV.microtrack", "CSV - microtrack", "Leica")
                   and real(row[37]) and real(row[38])]
        case["primary"], case["protocol_start"] = check_protocol(arm, observed, located)
        case.update(check_marks(arm, observed, located))
    return result


def by_date(cases):
    differences = defaultdict(list)
    for case in cases:
        first, second = map(lambda x: Fraction(*x), zip(case["targets"], case["totals"]))
        differences[case["date"]].append(first - second)
    daily = {day: mean(values) for day, values in differences.items()}
    return daily


def review(cases):
    daily = by_date(cases)
    return {
        "group_dates": len(cases), "dates": len(daily),
        "targets": list(map(sum, zip(*(case["targets"] for case in cases)))),
        "totals": list(map(sum, zip(*(case["totals"] for case in cases)))),
        "difference": float(mean(daily.values())) if daily else None,
        "day_differences": {date: float(value) for date, value in daily.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="Compare every privately saved case against the reconstruction")
    args = parser.parse_args()
    output = audit(load(args.input))
    if args.cases:
        expected = json.loads(args.cases.read_text(encoding="utf8"))
        mismatches = sorted(key for key in expected.keys() | output.keys() if output.get(key) != expected.get(key))
        if mismatches:
            raise ValueError(f"{len(mismatches)} case discrepancies. First locator: {mismatches[0]}")
        print(f"Verified {len(output)} matching private cases.")
    counts = Counter((case["arm"], case.get("primary", case["screen"])) for case in output.values())
    print(json.dumps({"primary": {" ".join(key): value for key, value in sorted(counts.items())},
                      "verified_coverage": 0, "primary_estimate": None}, indent=2))
    included = [case for case in output.values() if case.get("composition") == "included"]
    sizes = Counter(case["date"] for case in included)
    largest = min(sizes, key=lambda day: (-sizes[day], datetime.strptime(day, "%d/%m/%y")), default=None)
    print(json.dumps({"all": review(included),
                      "largest_date": largest,
                      "without_largest": review([case for case in included if case["date"] != largest])}, indent=2))


if __name__ == "__main__":
    main()
