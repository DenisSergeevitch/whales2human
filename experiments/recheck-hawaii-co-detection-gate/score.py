"""Recount the frozen Hawaii candidate gate audit from the pinned Git inputs."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from io import StringIO
import json
import math
from pathlib import Path
from statistics import mean
import subprocess

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
BLOBS = {
    "hawaii-codas.csv": "a41e82da438a81fdba6f949b749dea3c2e9f4ec4",
    "hawaii-codas-minutes.csv": "4f8721df0207685a9663408637233a4b65fd72c8",
    "hawaii-codas-noaa-times.csv": "900d374359492d41fad01b057cfae2d93844d97f",
    "hawaii-codas-encounters.csv": "29b7d9185e5250600b118f854b9c002348293dcd",
    "hawaii_codas.py": "9f99fb22f75c92a466ba36df22a69b3eeaf34305",
}
DATES = ("2017-07-16", "2017-07-19", "2017-07-31", "2017-09-18", "2017-10-28")
ARMS = ("exposed", "unmarked")
DIRECTIONS = ("onset", "offset")
FIELDS = (
    "minutes", "window_edge", "endfire", "raw", "invalid", "ambiguous_rounding",
    "nominal", "nominal_lost", "neutral", "lost",
)


def input_tables():
    tables = {}
    for name, blob in BLOBS.items():
        source = subprocess.check_output(["git", "rev-parse", f"{BASE}:experiments/{name}"], text=True).strip()
        if source != blob:
            raise ValueError(f"Unexpected blob for {name}: {source}")
        data = subprocess.check_output(["git", "cat-file", "blob", blob])
        checked = subprocess.check_output(["git", "hash-object", "--stdin"], input=data).decode().strip()
        if checked != blob:
            raise ValueError(f"Blob hash check failed for {name}")
        if name.endswith(".csv"):
            tables[name] = [row for row in csv.DictReader(StringIO(data.decode("utf-8-sig")))
                            if row["encounter"] in DATES]
    return tables


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def within(a, b):
    return b[0] <= a[0] and a[1] <= b[1]


def merged(intervals):
    union = []
    for start, end in sorted(intervals):
        if start >= end:
            raise ValueError(f"Invalid NOAA interval: {(start, end)}")
        if union and start <= union[-1][1]:
            union[-1] = (union[-1][0], max(end, union[-1][1]))
        else:
            union.append((start, end))
    return union


def coverage(day, minutes, marks):
    counts = Counter()
    spans = []
    for row in minutes:
        start = float(row["start"])
        seconds = float(row["seconds"])
        if not math.isfinite(start) or not (0 < seconds <= 60):
            raise ValueError(f"{day}: invalid coverage row")
        spans.append((start, start + seconds))
    overlapping = set()
    spans.sort()
    for i, a in enumerate(spans):
        for j in range(i + 1, len(spans)):
            if spans[j][0] >= a[1]:
                break
            overlapping.update((i, j))

    types = defaultdict(list)
    midnight = datetime.fromisoformat(day)
    for row in marks:
        name = row["species"].strip()
        kind = "ambiguous" if not name or " + " in name else "sperm" if name == "Sperm whale" else "other"
        types[kind].append(tuple((datetime.fromisoformat(row[field]) - midnight).total_seconds()
                                 for field in ("start_utc", "end_utc")))
    sperm, other, ambiguous = (merged(types[kind]) for kind in ("sperm", "other", "ambiguous"))
    full = []
    for index, minute in enumerate(spans):
        counts["coverage_rows"] += 1
        if index in overlapping:
            counts["overlapping_span"] += 1
        elif minute[1] - minute[0] < 60:
            counts["short_span"] += 1
        elif any(overlaps(minute, mark) for mark in ambiguous):
            counts["ambiguous_minute"] += 1
        elif any(within(minute, mark) for mark in sperm):
            full.append(minute)
        else:
            counts["outside_continuous_sperm_mark"] += 1
    counts["eligible_covered_sperm_minutes"] = len(full)
    return full, sperm, other, ambiguous, counts


def pair_minutes(full, sperm, other, ambiguous, counts):
    boundaries = sorted((edge, direction, interval)
                        for interval in other for edge, direction in zip(interval, DIRECTIONS))
    remaining = set(full)
    result = []
    for edge, direction, interval in boundaries:
        counts["other_boundaries"] += 1
        here = next((s for s in sperm if s[0] < edge < s[1]), None)
        if here is None:
            counts["boundary_outside_sperm_mark"] += 1
            continue
        earlier, later = [], []
        for minute in remaining:
            if not within(minute, here):
                continue
            if within(minute, (edge - 300, edge - 1)):
                earlier.append(minute)
            if within(minute, (edge + 1, edge + 300)):
                later.append(minute)
        if direction == "onset":
            exposed, unmarked = later, earlier
        else:
            exposed, unmarked = earlier, later
        exposed = [minute for minute in exposed if within(minute, interval)]
        unmarked = [minute for minute in unmarked if not any(overlaps(minute, o) for o in other)]
        if not exposed or not unmarked:
            counts["missing_covered_side"] += 1
            continue

        def proximity(minute):
            return min(abs(edge - t) for t in minute), minute[0]

        e = min(exposed, key=proximity)
        u = min(unmarked, key=proximity)
        bridge = (min(e[0], u[0]), max(e[1], u[1]))
        if any(bridge[0] < b < bridge[1] and b != edge for b, _, _ in boundaries):
            counts["second_other_boundary"] += 1
        elif any(overlaps(bridge, mark) for mark in ambiguous):
            counts["ambiguous_bridge"] += 1
        else:
            result.append((edge, direction, e, u))
            remaining.difference_update((e, u))
            counts["paired_boundaries"] += 1
    return result


def logit(sharp, spread):
    return -2.16 + 0.336 * sharp - 0.818 * math.log1p(100 * spread)


def score_minute(minute, candidates, details):
    counts = Counter(minutes=1)
    for row in candidates:
        start = float(row["start"])
        if not minute[0] <= start < minute[1]:
            continue
        end = float(row["end"])
        if not math.isfinite(end) or end < start:
            raise ValueError("Invalid candidate time inside paired minute")
        if not within((start - 3, end + 3), minute):
            counts["window_edge"] += 1
            continue
        if "endfire" in row["flags"].split():
            counts["endfire"] += 1
            continue
        counts["raw"] += 1
        try:
            sharp, spread, likely = (float(row[k]) for k in ("sharp_db", "delay_sd_ms", "likely"))
            near = int(row["near"])
            if not all(math.isfinite(v) for v in (sharp, spread, likely)) or spread < 0 or near < 0 or not 0 <= likely <= 1:
                raise ValueError("Invalid gate fields")
        except ValueError:
            counts["invalid"] += 1
            continue
        lost = likely < 0.50
        nominal = logit(sharp, spread) >= 0
        lower = logit(sharp - 0.05, spread + 0.0005)
        upper = logit(sharp + 0.05, max(0, spread - 0.0005))
        counts["ambiguous_rounding"] += lower < 0 <= upper
        counts["nominal"] += nominal
        counts["nominal_lost"] += nominal and lost
        neutral = lower >= 0
        counts["neutral"] += neutral
        counts["lost"] += neutral and lost
        if details is not None and neutral:
            details.append({"encounter": row["encounter"], "start": row["start"],
                            "end": row["end"], "minute_start": minute[0], "rejected": lost})
    return counts


def contrast(arms, nominal=False):
    denominator = "nominal" if nominal else "neutral"
    numerator = "nominal_lost" if nominal else "lost"
    exposed, unmarked = (arms[arm] for arm in ARMS)
    if exposed[denominator] and unmarked[denominator]:
        return exposed[numerator] / exposed[denominator] - unmarked[numerator] / unmarked[denominator]
    return None


def present(values):
    return [value for value in values if value is not None]


def run(details):
    tables = input_tables()
    if sorted(row["encounter"] for row in tables["hawaii-codas-encounters.csv"]) != list(DATES):
        raise ValueError("Development encounter rows differ from frozen panel")
    result = {}
    for day in DATES:
        minutes, marks, candidates = ([row for row in tables[name] if row["encounter"] == day]
                                      for name in ("hawaii-codas-minutes.csv", "hawaii-codas-noaa-times.csv", "hawaii-codas.csv"))
        full, sperm, other, ambiguous, cover = coverage(day, minutes, marks)
        pairs = pair_minutes(full, sperm, other, ambiguous, cover)
        counts = {direction: {arm: Counter({key: 0 for key in FIELDS}) for arm in ARMS}
                  for direction in DIRECTIONS}
        for edge, direction, exposed, unmarked in pairs:
            if details is not None:
                details["pairs"].append({"encounter": day, "boundary": edge, "direction": direction,
                                         "exposed": exposed[0], "unmarked": unmarked[0]})
            rows = details["eligible"] if details is not None else None
            empty = 0
            for arm, minute in zip(ARMS, (exposed, unmarked)):
                first = len(rows) if rows is not None else 0
                got = score_minute(minute, candidates, rows)
                if rows is not None:
                    for detail in rows[first:]:
                        detail.update(arm=arm, direction=direction, boundary=edge)
                counts[direction][arm].update(got)
                empty += not got["neutral"]
            cover["pairs_with_empty_neutral_arm"] += bool(empty)
            cover["pairs_with_both_neutral_arms_empty"] += empty == 2
        paired_minutes = cover["paired_boundaries"]
        yields = {arm: {key: sum(counts[d][arm][key] for d in DIRECTIONS) / paired_minutes
                        if paired_minutes else None for key in ("raw", "neutral")} for arm in ARMS}
        deltas = {d: contrast(arms) for d, arms in counts.items()}
        values = present(deltas.values())
        nominal = present(contrast(arms, nominal=True) for arms in counts.values())
        result[day] = {"coverage": dict(cover), "counts": counts, "yield_per_minute": yields, "delta_by_direction": deltas,
                       "delta": mean(values) if values else None, "nominal_delta": mean(nominal) if nominal else None}

    supported = {day: row["delta"] for day, row in result.items() if row["delta"] is not None}
    nominal = present(row["nominal_delta"] for row in result.values())
    omissions = {day: mean(x for d, x in supported.items() if d != day)
                 for day in supported} if len(supported) >= 2 else {}
    delta = mean(supported.values()) if supported else None
    largest = max(supported, key=lambda day: sum(c["neutral"] for arms in result[day]["counts"].values() for c in arms.values()),
                  default=None)
    verdict = "unresolved"
    if delta is not None:
        if delta <= 0 or (largest in omissions and omissions[largest] <= 0):
            verdict = "counts against directional prediction"
        elif (len(supported) >= 3 and delta >= 0.10 and sum(x <= 0 for x in supported.values()) < 2
              and all(x > 0 for x in omissions.values())):
            verdict = "directional finding"
    return {"encounters": result, "equal_encounter_delta": delta, "nominal_equal_encounter_delta": mean(nominal) if nominal else None,
            "omissions": omissions, "largest_supported_encounter": largest, "verdict": verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", type=Path, help="write paired-minute and eligible-candidate locators, including misses, to a local file")
    args = parser.parse_args()
    details = {"pairs": [], "eligible": []} if args.details else None
    print(json.dumps(run(details), indent=2, sort_keys=True, allow_nan=False))
    if args.details:
        args.details.write_text(json.dumps(details, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
