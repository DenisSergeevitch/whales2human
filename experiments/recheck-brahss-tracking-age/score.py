"""Audit BRAHSS protocol coverage and compare positive marks by follow age."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean, stdev


DIGEST = "c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b"
LOCATORS = {"CSV.microtrack", "CSV - microtrack", "Leica"}
UNCLASSIFIED = {"", "na", "none", "unknown", "surface.activity", "-"}
TARGETS = {
    "breach", "half.breach", "inverted.fluke.s", "inverted.pec.sla",
    "inverted.bilater",
}


def number(value):
    try:
        return float(value)
    except ValueError:
        return math.nan


def clock(value):
    try:
        parts = value.split(":")
        if len(parts) != 3:
            return None
        hours, minutes, seconds = map(int, parts)
        if 0 <= hours < 24 and 0 <= minutes < 60 and 0 <= seconds < 60:
            return hours * 3600 + minutes * 60 + seconds
    except ValueError:
        return None
    return None


def read_groups(path):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected source digest")
    groups = defaultdict(list)
    with path.open(encoding="latin-1", newline="") as file:
        rows = csv.reader(file)
        names = next(rows)
        first = {name: names.index(name) for name in set(names)}
        needed = (
            "Date", "FocalID", "Dataset", "Treatment", "Analysis",
            "DoublePlat", "Time", "SrtDuringPhs", "PrevExposed", "Phse",
            "Array", "Shot.time", "Method", "Latitude", "Longitude",
            "Behaviour",
        )
        for values in rows:
            row = {name: values[first[name]].strip() for name in needed}
            row["seconds"] = clock(row["Time"])
            if row["seconds"] is None:
                raise ValueError("Invalid first Time")
            groups[(row["Date"], row["FocalID"])].append(row)
    return groups


def earliest_located(rows):
    times = [
        row["seconds"] for row in rows
        if row["Method"] in LOCATORS
        and math.isfinite(number(row["Latitude"]))
        and math.isfinite(number(row["Longitude"]))
    ]
    return min(times, default=None)


def firing_indication(row):
    return any(number(row[field]) > 0 for field in ("Shot.time", "Array"))


def primary(rows, treatment):
    if treatment not in {"FA", "FC"}:
        return "outside_arms", None
    anchors = {clock(row["SrtDuringPhs"]) for row in rows}
    if len(anchors) != 1 or None in anchors:
        return "invalid_phase_clock", None
    anchor = anchors.pop()
    baseline = [row for row in rows if row["Phse"] == "B"]
    during = [row for row in rows if row["Phse"] == "D"]
    if not baseline or not during:
        return "missing_baseline_or_during", anchor
    if any(row["seconds"] >= anchor for row in baseline):
        return "baseline_clock_conflict", anchor
    if any(firing_indication(row) for row in baseline):
        return "baseline_firing_indication", anchor
    if not any(0 <= row["seconds"] - anchor < 600 for row in during):
        return "no_recent_during_row", anchor
    if any(row["PrevExposed"] != "N" for row in rows):
        return "previous_exposure_flag", anchor
    pre = [{row["Phse"] for row in rows if lower <= row["seconds"] - anchor < upper}
           for lower, upper in ((-1200, -600), (-600, 0))]
    first_located = earliest_located(rows)
    if any(phases != {"B"} for phases in pre):
        return "pre_windows_without_consistent_baseline_rows", anchor
    if first_located is None or anchor - first_located < 1200:
        return "located_record_less_than_twenty_minutes_before", anchor
    return "protocol_and_mark_screens_only", anchor


def classify(mark):
    if mark in UNCLASSIFIED:
        return None
    return int(mark in TARGETS or "slap" in mark or "throw" in mark)


def composition(rows, treatment):
    case = {"composition": "outside_arms"}
    if treatment not in {"UE", "FC"}:
        return case
    if any(row["PrevExposed"] != "N" for row in rows):
        return {"composition": "previous_exposure_flag"}
    anchor = earliest_located(rows)
    if anchor is None:
        return {"composition": "no_located_observation"}
    phases = {row["Phse"] for row in rows if -600 <= row["seconds"] - anchor < 1200}
    allowed = ({"B"},) if treatment == "UE" else ({"B"}, {"D"})
    if phases not in allowed:
        return {"composition": "mixed_or_unsupported_phase", "first_located": anchor}
    windows = [row for row in rows if 0 <= row["seconds"] - anchor < 1200]
    if any(number(row[field]) != 0 for row in windows for field in ("Shot.time", "Array")):
        return {"composition": "firing_fields_not_zero", "first_located": anchor}
    excluded_marks = set()
    seen = [set(), set()]
    ties = set()
    for row in windows:
        if row["Method"] != "Behav.Obs":
            continue
        elapsed = row["seconds"] - anchor
        mark = row["Behaviour"].lower()
        entry = (elapsed, mark)
        if elapsed == 0:
            ties.add(entry)
        elif classify(mark) is None:
            excluded_marks.add(entry)
        else:
            seen[elapsed // 600].add(entry)
    totals = [len(window) for window in seen]
    targets = [sum(classify(mark) for _, mark in window) for window in seen]
    return {
        "composition": "included" if all(totals) else "empty_classifiable_window",
        "context": f"{treatment}:{next(iter(phases))}",
        "first_located": anchor,
        "totals": totals,
        "targets": targets,
        "distinct_mark_times": [len({elapsed for elapsed, _ in window}) for window in seen],
        "anchor_ties": len(ties),
        "methods": sorted({row["Method"] for row in windows}),
        "excluded_marks": dict(Counter(mark for _, mark in excluded_marks)),
    }


def candidates(groups):
    cases = {}
    for (date, group), rows in sorted(groups.items()):
        treatment_values = {row["Treatment"] for row in rows}
        platforms = {row["Dataset"] for row in rows}
        treatment = next(iter(treatment_values)) if len(treatment_values) == 1 else "mixed"
        case = {"date": date, "arm": treatment, "rows": len(rows)}
        cases[f"{date}/{group}"] = case
        if treatment == "AT":
            case["screen"] = "AT"
        elif any(row["Analysis"] != "Y" for row in rows):
            case["screen"] = "analysis_flag"
        elif len(platforms) != 1 or not platforms <= {"Boat", "Land"} or treatment not in {"FA", "FC", "UE"}:
            case["screen"] = "mixed_or_unknown_arm_or_platform"
        elif any(row["DoublePlat"] != "N" for row in rows):
            case["screen"] = "double_platform"
        else:
            case["screen"] = "eligible_metadata"
            case["platform"] = next(iter(platforms))
            case["primary"], case["protocol_start"] = primary(rows, treatment)
            case.update(composition(rows, treatment))
    return cases


def day_differences(cases):
    dates = defaultdict(list)
    for case in cases:
        early, late = case["targets"]
        n_early, n_late = case["totals"]
        dates[case["date"]].append(early / n_early - late / n_late)
    return {day: mean(group_deltas) for day, group_deltas in sorted(dates.items())}


def date_key(date):
    return datetime.strptime(date, "%d/%m/%y")


def largest_date(cases):
    process = Counter(case["date"] for case in cases)
    return min(process, key=lambda day: (-process[day], date_key(day)), default=None)


def reject(deltas):
    return len(deltas) >= 2 and mean(deltas) - 1.645 * stdev(deltas) / math.sqrt(len(deltas)) > 0


def interval(deltas):
    if len(deltas) < 2:
        return None
    rng = random.Random(274687)
    n = len(deltas)
    draws = sorted(mean(rng.choices(deltas, k=n)) for _ in range(2000))
    return [draws[49], draws[1949]]


def summary(cases):
    daily = day_differences(cases)
    deltas = list(daily.values())
    direction = Counter()
    for case in cases:
        early, late = case["targets"]
        n_early, n_late = case["totals"]
        difference = early * n_late - late * n_early
        if difference == 0:
            direction["ties"] += 1
        elif difference > 0:
            direction["early_higher"] += 1
        else:
            direction["late_higher"] += 1
    return {
        "groups": len(cases),
        "dates": len(deltas),
        "targets": [sum(case["targets"][i] for case in cases) for i in range(2)],
        "totals": [sum(case["totals"][i] for case in cases) for i in range(2)],
        "distinct_mark_times": [
            sum(case["distinct_mark_times"][i] for case in cases) for i in range(2)
        ],
        "platform_groups": dict(Counter(case["platform"] for case in cases)),
        "days": daily,
        "directions": dict(direction),
        "difference": mean(deltas) if deltas else None,
        "interval": interval(deltas),
        "reject": reject(deltas),
    }


def calibration(cases):
    by_day = defaultdict(list)
    late_counts = defaultdict(lambda: [0, 0])
    for case in cases:
        by_day[case["date"]].append(case)
        count = late_counts[case["context"]]
        count[0] += case["targets"][1]
        count[1] += case["totals"][1]
    baselines = {context: (n + 1) / (total + 2) for context, (n, total) in late_counts.items()}
    if len(by_day) < 2:
        return []
    result = []
    for effect in (0, 0.10, 0.20):
        rng = random.Random(274687)
        rejections = 0
        achieved = []
        for _ in range(2000):
            day_values = []
            day_effects = []
            for day in sorted(by_day):
                drift = rng.choice((-0.10, 0.10))
                deltas = []
                effects = []
                for case in by_day[day]:
                    n_early, n_late = case["totals"]
                    baseline = baselines[case["context"]]
                    p_late = min(1.0, max(0.0, baseline + drift))
                    p_early = min(1.0, max(0.0, baseline + drift + effect))
                    early = sum(rng.random() < p_early for _ in range(n_early))
                    late = sum(rng.random() < p_late for _ in range(n_late))
                    deltas.append(early / n_early - late / n_late)
                    effects.append(p_early - p_late)
                day_values.append(mean(deltas))
                day_effects.append(mean(effects))
            rejections += reject(day_values)
            achieved.append(mean(day_effects))
        result.append({"planted": effect, "achieved": mean(achieved), "rejections": rejections, "runs": 2000})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    groups = read_groups(args.input)
    cases = candidates(groups)
    blinded = {
        key: [{field: value for field, value in row.items() if field != "Behaviour"} for row in rows]
        for key, rows in groups.items()
    }
    for key, rows in blinded.items():
        case = cases["/".join(key)]
        if case["screen"] == "eligible_metadata":
            if primary(rows, case["arm"]) != (case["primary"], case["protocol_start"]):
                raise ValueError("Outcome columns changed a protocol decision")
    usable = [case for case in cases.values() if case.get("composition") == "included"]
    dominant = largest_date(usable)
    restricted = [case for case in usable if case["date"] != dominant]
    contexts = {case["context"] for case in cases.values() if "context" in case}
    primary_counts = {
        arm: dict(Counter(case.get("primary", case["screen"])
                          for case in cases.values() if case["arm"] == arm))
        for arm in ("FA", "FC")
    }
    report = {
        "source": {"groups": len(cases), "dates": len({case["date"] for case in cases.values()})},
        "common_screen": dict(Counter(case["screen"] for case in cases.values())),
        "primary_counts": primary_counts,
        "primary_protocol_dates": {
            arm: len({case["date"] for case in cases.values()
                      if case["arm"] == arm and case.get("primary") == "protocol_and_mark_screens_only"})
            for arm in ("FA", "FC")
        },
        "primary_verified_coverage": {"FA": 0, "FC": 0},
        "primary_estimate": None,
        "composition_flow": dict(Counter(case.get("composition", case["screen"]) for case in cases.values())),
        "anchor_ties": sum(case.get("anchor_ties", 0) for case in cases.values()),
        "unknown_mark_counts": dict(sum((Counter(case.get("excluded_marks", {})) for case in cases.values()), Counter())),
        "composition": summary(usable),
        "contexts": {context: summary([case for case in usable if case["context"] == context])
                     for context in sorted(contexts)},
        "largest_date": dominant,
        "composition_without_largest": summary(restricted),
        "calibration": calibration(usable),
        "calibration_without_largest": calibration(restricted),
    }
    if args.cases:
        args.cases.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
