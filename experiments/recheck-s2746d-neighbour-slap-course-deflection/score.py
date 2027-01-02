"""Frozen S2746D comparison; emit aggregates and optional private locators."""

import argparse
import ast
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean


DATA_SHA = "c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b"
LOCATOR_SHA = "fef9224ef20d9ff25a61ebe9ef1ebbdfede327995aaf649fafa2b85e0060a9b9"
LON_SCALE = 111.2 * math.cos(math.radians(26.45))
TRUNCATED = {"inverted.fluke.s", "inverted.pec.sla", "inverted.bilater"}
TRIAL = {"FA", "FC"}
MISSING = {"", "NA", "NAN"}


def digest(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Wrong release: {path.name}")
    return data


def locators(raw):
    groups_line = next(line for line in raw.splitlines() if line.startswith("groups 159 | "))
    duplicate_part = groups_line.split(" | ")[1].split("{", 1)[1]
    duplicates = list(ast.literal_eval("{" + duplicate_part).items())
    after_header = raw.split("every chance:", 1)[1].splitlines()[1:]
    rows = []
    for line in after_header:
        columns = line.split()
        if not columns:
            break
        a, b, second = columns[:3]
        rows.append((a, b, int(second)))
    if len(rows) != 191 or len(set(rows)) != 191 or len(duplicates) != 7:
        raise ValueError("Unexpected pinned locator table")
    return rows, duplicates


def seconds(clock):
    hour, minute, second = map(int, clock.split(":"))
    if not (0 <= hour < 24 and 0 <= minute < 60 and 0 <= second < 60):
        raise ValueError(f"Invalid clock: {clock}")
    return (hour * 60 + minute) * 60 + second


def number(value):
    try:
        result = float(value)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def marked_act(label):
    label = label.strip().lower()
    if label in {"breach", "half.breach"}:
        return "B"
    if "slap" in label or "throw" in label or label in TRUNCATED:
        return "S"
    return ""


def angle_difference(first, second):
    return (first - second + 180.0) % 360.0 - 180.0


def vector(start, end):
    return (end[0] - start[0]) * LON_SCALE, (end[1] - start[1]) * 111.2


def bearing(x, y):
    return math.degrees(math.atan2(y, x))


def distance_ratio(first, second):
    return 2 / 3 <= first / second <= 3 / 2


@dataclass(frozen=True)
class Segment:
    direction: float
    speed: float


class Track:
    def __init__(self, rows):
        self.dates = {row[1] for row in rows}
        self.platforms = {row[6] for row in rows}
        grouped = defaultdict(list)
        for row in rows:
            grouped[seconds(row[22])].append(row)
        self.grouped = grouped
        self.time = sorted(grouped)
        self.fixes = {}
        self.acts = {}
        self.wind = {}
        self.context = {}
        for time, same_time in grouped.items():
            points = {self.position(row) for row in same_time}
            points.discard(None)
            if len(points) == 1:
                self.fixes[time] = points.pop()
            self.acts[time] = {marked_act(row[24]) for row in same_time} - {""}
            speeds = {number(row[91]) for row in same_time} - {None}
            self.wind[time] = next(iter(speeds)) if len(speeds) == 1 else None
            self.context[time] = {
                (row[15].strip(), row[16].strip()) for row in same_time
                if row[15].strip().upper() not in MISSING and row[16].strip().upper() not in MISSING
            }
        self.fix_times = sorted(self.fixes)
        self.act_times = sorted(time for time in self.acts if self.acts[time])
        self.holes = [(a, b) for a, b in zip(self.time, self.time[1:]) if b - a > 1200]

    @staticmethod
    def position(row):
        latitude, longitude = number(row[37]), number(row[38])
        if latitude is None or longitude is None or not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            return None
        return (longitude, latitude) if latitude or longitude else None

    def case_target(self, t):
        if t not in self.fixes:
            return None
        slap_points = {self.position(row) for row in self.grouped[t] if marked_act(row[24]) == "S"}
        return self.fixes[t] if self.fixes[t] in slap_points else None

    def watched(self, start, stop):
        return self.time[0] <= start and stop <= self.time[-1] and not any(
            a < stop and b > start for a, b in self.holes
        )

    def act_between(self, start, stop, include_stop=False):
        first = bisect_right(self.act_times, start)
        last = (bisect_right if include_stop else bisect_left)(self.act_times, stop)
        return first < last

    def last_fix(self, t, inclusive=False):
        index = (bisect_right if inclusive else bisect_left)(self.fix_times, t) - 1
        if index >= 0 and t - self.fix_times[index] <= 120:
            return self.fixes[self.fix_times[index]]
        return None

    def segment(self, lo, hi, post=False):
        left = (bisect_right if post else bisect_left)(self.fix_times, lo)
        right = (bisect_right if post else bisect_left)(self.fix_times, hi) - 1
        if left >= right:
            return None
        start, stop = self.fix_times[left], self.fix_times[right]
        span = stop - start
        if span < 180:
            return None
        x, y = vector(self.fixes[start], self.fixes[stop])
        displacement = math.hypot(x, y)
        if displacement < 0.15:
            return None
        return Segment(bearing(x, y), displacement / span)

    def fixed_context(self, t):
        first = bisect_left(self.time, t - 1200)
        last = bisect_right(self.time, t + 600)
        before = set()
        after = set()
        for second in self.time[first:last]:
            if second < t:
                before.update(self.context[second])
            elif second > t:
                after.update(self.context[second])
        all_labels = before | after | self.context.get(t, set())
        if before and after and len(all_labels) == 1:
            return all_labels.pop()
        return None

    def last_wind(self, t):
        first = bisect_left(self.time, t - 600)
        last = bisect_right(self.time, t)
        for second in reversed(self.time[first:last]):
            if self.wind[second] is not None:
                return self.wind[second]
        return None


def load_tracks(raw, keep):
    reader = csv.reader(io.StringIO(raw.decode("latin-1"), newline=""))
    next(reader)
    rows = defaultdict(list)
    for row in reader:
        if row[5] in keep:
            rows[row[5]].append(row)
    return {name: Track(records) for name, records in rows.items()}


def date_for(tracks, a, b):
    if a not in tracks or b not in tracks or len(tracks[a].dates) != 1:
        return None
    return next(iter(tracks[a].dates)) if tracks[a].dates == tracks[b].dates else None


@dataclass(frozen=True)
class Anchor:
    distance: float
    heading: float
    angle: float
    speed: float
    context: tuple
    wind: float
    pre: float
    response: float


def anchor(a, b, t, case=False):
    if not a.watched(t - 600, t):
        return None, "watch_A"
    if not b.watched(t - 1200, t + 600):
        return None, "watch_B"
    if b.act_between(t - 600, t):
        return None, "B_prior_act"
    if not case and a.act_between(t - 600, t, include_stop=True):
        return None, "A_control_act"
    target = a.case_target(t) if case else a.last_fix(t, inclusive=True)
    reference = b.last_fix(t)
    if target is None or reference is None:
        return None, "anchor_position"
    x, y = vector(reference, target)
    distance = math.hypot(x, y)
    if not 1 <= distance < 10:
        return None, "distance"
    early = b.segment(t - 1200, t - 600)
    late = b.segment(t - 600, t)
    later = b.segment(t + 15, t + 600, post=True)
    if early is None or late is None or later is None:
        missing = [name for name, segment in zip(("early", "late", "post"), (early, late, later)) if segment is None]
        return None, "segment_" + "+".join(missing)
    target_heading = bearing(x, y)
    angle = angle_difference(target_heading, late.direction)
    if not 30 <= abs(angle) <= 150:
        return None, "target_angle"
    a_context, b_context = a.fixed_context(t), b.fixed_context(t)
    if a_context is None or b_context is None:
        return None, "context_support"
    if a_context[0] == "AT" or b_context[0] == "AT":
        return None, "AT"
    wind = b.last_wind(t)
    if wind is None:
        return None, "wind_support"
    base = math.cos(math.radians(angle))
    pre = base - math.cos(math.radians(angle_difference(target_heading, early.direction)))
    response = math.cos(math.radians(angle_difference(target_heading, later.direction))) - base
    return Anchor(distance, late.direction, angle, late.speed, (a_context, b_context), wind, pre, response), "eligible"


def mismatch(actual, comparison):
    if actual.context != comparison.context:
        return "context_match"
    if abs(actual.wind - comparison.wind) > 5:
        return "wind_match"
    if not distance_ratio(comparison.speed, actual.speed):
        return "speed_match"
    if not distance_ratio(comparison.distance, actual.distance):
        return "distance_match"
    if abs(angle_difference(comparison.heading, actual.heading)) > 30:
        return "heading_match"
    if abs(angle_difference(comparison.angle, actual.angle)) > 30:
        return "angle_match"
    if abs(comparison.pre - actual.pre) > 0.2:
        return "pretrend_match"
    return "matched"


def percentile(sorted_values, fraction):
    index = fraction * (len(sorted_values) - 1)
    lower = int(index)
    upper = min(lower + 1, len(sorted_values) - 1)
    return sorted_values[lower] + (index - lower) * (sorted_values[upper] - sorted_values[lower])


def compare(tracks, rows):
    exclusions = Counter()
    controls_seen = Counter()
    private_rows = []
    date_rows = defaultdict(list)
    offsets = (*range(-2700, -1199, 60), *range(1200, 2701, 60))
    for a, b, t in rows:
        day = date_for(tracks, a, b)
        case_log = {"pair": [a, b], "second": t, "date": day}
        private_rows.append(case_log)
        if day is None:
            exclusions["date_locator"] += 1
            case_log["screen"] = "date_locator"
            continue
        source, recipient = tracks[a], tracks[b]
        acts = source.acts.get(t, set())
        if acts != {"S"} or source.act_between(t - 600, t):
            exclusions["cue_kind_or_prior"] += 1
            case_log["screen"] = "cue_kind_or_prior"
            continue
        actual, reason = anchor(source, recipient, t, case=True)
        case_log["screen"] = reason
        if actual is None:
            exclusions[reason] += 1
            continue
        controls = []
        control_log = {}
        for offset in offsets:
            control, control_reason = anchor(source, recipient, t + offset)
            if control is not None:
                control_reason = mismatch(actual, control)
            control_log[offset] = control_reason
            controls_seen[control_reason] += 1
            if control_reason == "matched":
                controls.append(control)
        case_log["controls"] = control_log
        if len(controls) < 2:
            exclusions["fewer_than_two_controls"] += 1
            case_log["screen"] = "fewer_than_two_controls"
            continue
        case_log["screen"] = "scored"
        trial = any(code[0] in TRIAL for code in actual.context)
        case_log["course"] = [actual.response, mean(item.response for item in controls)]
        case_log["precourse"] = [actual.pre, mean(item.pre for item in controls)]
        date_rows[day].append((a, b, trial, len(controls), *case_log["course"], *case_log["precourse"]))
    summaries = {
        date: {"n": len(day_rows), "response": mean(row[4] for row in day_rows),
               "expected": mean(row[5] for row in day_rows), "pre": mean(row[6] for row in day_rows),
               "pre_expected": mean(row[7] for row in day_rows)}
        for date, day_rows in sorted(date_rows.items())
    }
    summary = {"listed": len(rows), "scored": sum(d["n"] for d in summaries.values()),
               "days": len(summaries), "exclusions": dict(exclusions), "control_screen": dict(controls_seen),
               "date_value_counts": sorted(d["n"] for d in summaries.values()),
               "ordered_pairs": len({row[:2] for rr in date_rows.values() for row in rr}),
               "trial_coded": sum(row[2] for rr in date_rows.values() for row in rr),
               "controls": sum(row[3] for rr in date_rows.values() for row in rr)}
    if summaries:
        fields = ("response", "expected", "pre", "pre_expected")
        summary.update({field: mean(d[field] for d in summaries.values()) for field in fields})
        differences = [d["response"] - d["expected"] for d in summaries.values()]
        randomizer = random.Random(2746)
        bootstrap = sorted(mean(randomizer.choices(differences, k=len(differences))) for _ in range(9999))
        summary["difference"] = mean(differences)
        summary["ci"] = [percentile(bootstrap, fraction) for fraction in (0.025, 0.975)]
        if len(differences) > 1:
            leave_out = [mean(differences[:i] + differences[i + 1:]) for i in range(len(differences))]
            summary["leave_out"] = [min(leave_out), max(leave_out)]
    return summary, private_rows, summaries


def error(l, r):
    return abs(angle_difference(l.direction, r.direction))


def calibrate(tracks, rows, duplicates):
    duplicate_keys = {frozenset(pair) for pair in duplicates}
    comparisons = defaultdict(set)
    for a, b, _ in rows:
        day = date_for(tracks, a, b)
        if day is not None and frozenset((a, b)) not in duplicate_keys:
            comparisons[day].add(tuple(sorted((a, b))))
    segments = {
        name: {start: track.segment(start, start + 600) for start in range(0, 86400, 600)}
        for name, track in tracks.items()
    }
    supported = []
    labels = Counter()
    used_dates = defaultdict(list)
    for a, b in duplicates:
        day = date_for(tracks, a, b)
        if day is None:
            labels["conflicting_or_absent_date"] += 1
            continue
        labels["same_dataset_label" if tracks[a].platforms == tracks[b].platforms else "different_dataset_label"] += 1
        for time, left in segments[a].items():
            right = segments[b][time]
            if left is None or right is None:
                continue
            shifted = [
                error(left, shift) for offset in (-1800, 1800)
                if (shift := segments[b].get(time + offset)) is not None and distance_ratio(shift.speed, right.speed)
            ]
            others = []
            for c, d in sorted(comparisons[day]):
                first, second = segments[c][time], segments[d][time]
                if first is None or second is None:
                    continue
                direct = distance_ratio(first.speed, left.speed) and distance_ratio(second.speed, right.speed)
                reverse = distance_ratio(second.speed, left.speed) and distance_ratio(first.speed, right.speed)
                if direct or reverse:
                    others.append(error(first, second))
            observed = error(left, right)
            record = {"pair": [a, b], "date": day, "bin": time, "same": observed,
                      "shifted": mean(shifted) if shifted else None,
                      "distinct": mean(others) if others else None,
                      "n_shifted": len(shifted), "n_distinct": len(others)}
            supported.append(record)
            if shifted and others:
                used_dates[day].append(record)
    n = sum(map(len, used_dates.values()))
    summary = {"duplicate_pairs": len(duplicates), "dataset_labels": dict(labels),
               "support": len(supported), "support_days": len({row["date"] for row in supported}),
               "overlap_shifted": sum(bool(row["n_shifted"]) for row in supported),
               "overlap_distinct": sum(bool(row["n_distinct"]) for row in supported),
               "overlap_both": n, "overlap_days": len(used_dates)}
    if n:
        summary["within_30"] = sum(row["same"] <= 30 for day in used_dates.values() for row in day)
        for name in ("same", "shifted", "distinct"):
            summary[name] = mean(mean(row[name] for row in day) for day in used_dates.values())
    summary["gate"] = (n >= 10 and len(used_dates) >= 3 and summary["within_30"] / n >= 0.75
                       and summary["same"] < min(summary["shifted"], summary["distinct"]))
    return summary, supported


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("t2746", type=Path)
    parser.add_argument("--cases", type=Path, help="write local opportunity and calibration records")
    args = parser.parse_args()
    rows, duplicates = locators(digest(args.t2746, LOCATOR_SHA).decode())
    keep = {name for a, b in [*(row[:2] for row in rows), *duplicates] for name in (a, b)}
    tracks = load_tracks(digest(args.csv, DATA_SHA), keep)
    primary, case_records, day_records = compare(tracks, rows)
    calibration, calibration_records = calibrate(tracks, rows, duplicates)
    interpretation = "insufficient_support"
    if primary["days"] >= 6 and primary["scored"] >= 20 and calibration["gate"]:
        interpretation = "unresolved"
        if (primary["ci"][0] > 0 and primary["leave_out"][0] > 0
                and abs(primary["pre"] - primary["pre_expected"]) < 0.5 * primary["difference"]):
            interpretation = "direction_specific_candidate"
        elif primary["ci"][1] < 0.1:
            interpretation = "below_registered_scale"
    aggregate = {"primary": primary, "calibration": calibration, "interpretation": interpretation}
    if args.cases:
        local = {"summary": aggregate, "cases": case_records,
                 "day_details": day_records, "calibration_cases": calibration_records}
        args.cases.write_text(json.dumps(local, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(aggregate, sort_keys=True))


if __name__ == "__main__":
    main()
