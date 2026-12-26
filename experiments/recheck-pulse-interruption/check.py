"""Independently sweep source marks and compare the released scorer's arithmetic."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json
from math import isclose
from pathlib import Path
from statistics import mean

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAG_NUMBERS = {"16_126a", "16_130a", "16_134b", "16_135a", "16_136a", "17_180a",
               "17_182b", "17_184a", "17_186b", "17_188a", "17_191a"}
MODES = {"HPS": "active", "MPS": "active", "NS": "silent"}
LABELS = ("brief", "sustained", "competing", "other")
TOLERANCE = 1e-8


def decimal_or_none(text):
    try:
        d = Decimal(text)
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def audit_input(source):
    payload = source.read_bytes()
    if sha256(payload).hexdigest() != DIGEST:
        raise ValueError("unexpected input SHA-256")
    rows = defaultdict(list)
    for row in csv.DictReader(StringIO(payload.decode("utf-8-sig"))):
        if row["ind"][2:] in TAG_NUMBERS:
            rows[row["ind"]].append(row)
    return rows


def survey(rows):
    clock = defaultdict(set)
    mark = {}
    issues = Counter()
    for row in rows:
        t = decimal_or_none(row["sfromtot"])
        if t is None:
            issues["invalid_start"] += 1
            continue
        phase = decimal_or_none(row["ExposureTime"])
        label = row["ExposureType"]
        if label != "BP" and phase is not None:
            clock[int((t - phase * 60).to_integral_value()), label].add(t)
        d = decimal_or_none(row["duration"])
        if d is None or d < 0:
            issues["invalid_duration"] += 1
            continue
        key = (t, row["label"][:4] == "BUZZ")
        if key in mark:
            issues["duplicates"] += 1
            issues["conflicts"] += mark[key] != d
        mark[key] = d
    changes = Counter()
    by_start = defaultdict(set)
    competing = []
    for (begin, buzz), duration in mark.items():
        regular = not buzz and duration >= 1
        by_start[begin].add(regular)
        if regular:
            changes[begin] += 1
            changes[begin + duration] -= 1
        else:
            competing.append((begin, begin + duration))
    starts = sorted(by_start)
    depth = 0
    episodes = []
    for time, change in sorted(changes.items()):
        new_depth = depth + change
        if depth == 0 and new_depth > 0:
            begin = time
        elif depth > 0 and new_depth == 0:
            episodes.append((begin, time))
        depth = new_depth
    if depth != 0:
        raise ValueError("unbalanced search interval sweep")
    return clock, episodes, by_start, starts, competing, issues


def prepare(rows):
    clocks = {}
    issue_counts = Counter()
    coverage = defaultdict(Counter)
    for tag, tag_rows in sorted(rows.items()):
        clock, spans, types, times, competing, issues = survey(tag_rows)
        issue_counts.update(issues)
        last_hps = max((t for t, mode in clock if mode == "HPS"), default=None)
        for (origin, mode), stamps in sorted(clock.items()):
            if mode not in MODES:
                continue
            key = f"{tag[2:8]}/{MODES[mode]}"
            c = coverage[key]
            c["possible"] += 1
            if any((other, regime) != (origin, mode) and abs(origin - other) < 2400
                   for other, regime in clock):
                c["overlap"] += 1
                continue
            low = max(min(stamps), origin + 25)
            high = min(max(stamps), origin + 2375)
            if tag == "sw17_182b" and mode == "HPS" and origin == last_hps:
                high = min(high, origin + 1846)
            if high - low <= 20:
                c["empty"] += 1
                continue
            c["supported"] += 1
            risk_end = high - 20
            strata = defaultdict(lambda: ([], []))
            for a, b in spans:
                start = max(a, low)
                stop = min(risk_end, b)
                if start < stop:
                    boundaries = {start, stop}
                    stage_edges = [origin + 600 * stage for stage in (1, 2, 3)]
                    age_edges = [a + age for age in (5, 20, 60)]
                    boundaries.update(t for t in stage_edges + age_edges if start < t < stop)
                    sorted_edges = sorted(boundaries)
                    for left, right in zip(sorted_edges, sorted_edges[1:]):
                        stage = int((left - origin) // 600)
                        age = bisect_right(age_edges, left)
                        strata[stage, age][0].append((float(left - origin), float(right - origin)))
                if not low <= b < high:
                    continue
                if b >= risk_end:
                    c["censored"] += 1
                    continue
                index = bisect_right(times, b)
                next_time = times[index] if index < len(times) and times[index] < high else None
                if any(left <= b <= right for left, right in competing):
                    label = "competing"
                elif next_time is None or next_time >= b + 20:
                    label = "sustained"
                elif next_time <= b + 10 and types[next_time] == {True}:
                    label = "brief"
                else:
                    label = "other"
                stage = int((b - origin) // 600)
                age = bisect_left((5, 20, 60), b - a)
                strata[stage, age][1].append((float(b - origin), label))
            empty_count = sum(len(outcomes) for times_, outcomes in strata.values() if not times_)
            if any(not times_ for times_, _ in strata.values()):
                c["zero_risk_endpoints"] += empty_count
            if any(times_ for times_, _ in strata.values()):
                c["risk_sessions"] += 1
            clocks[tag, origin, mode] = strata
    return clocks, dict(coverage), dict(issue_counts)


def window_edges(offset):
    boundaries = []
    for number in range(121):
        sent = number * 20
        nominal = sent + max(300, abs(7400 - 4.1 * sent)) / 1480 + offset
        boundaries.extend((nominal - 5, nominal, nominal + 5))
    return boundaries


def recount(clocks, offset):
    edges = window_edges(offset)
    dates, details = {}, {}
    for (tag, origin, mode), strata in clocks.items():
        key = f"{tag[2:8]}/{MODES[mode]}"
        sums = dates.setdefault(key, [0.0] * 23)
        for (stage, age), (segments, endpoints) in strata.items():
            if not segments:
                continue
            seconds = [0.0, 0.0, 0.0]
            for left, right in segments:
                first = bisect_right(edges, left)
                cuts = [left, *edges[first:bisect_left(edges, right)], right]
                for index, (a, b) in enumerate(zip(cuts, cuts[1:]), first):
                    seconds[index % 3] += b - a
            counts = {kind: [0, 0, 0] for kind in LABELS}
            for timestamp, kind in endpoints:
                counts[kind][bisect_right(edges, timestamp) % 3] += 1
            total_time = sum(seconds)
            previous, forward = seconds[1:]
            row = [total_time, forward, previous]
            for kind in LABELS:
                n = sum(counts[kind])
                row.extend([n, counts[kind][2], counts[kind][1],
                            n * forward / total_time, n * previous / total_time])
            for index, value in enumerate(row):
                sums[index] += value
            details[f"{tag}/{origin}/{mode}/{stage}/{age}"] = row
    return dates, details


class Verify:
    def __init__(self):
        self.compared = 0
        self.max_error = 0.0

    def same(self, expected, computed, location="report"):
        if isinstance(expected, dict):
            if expected.keys() != computed.keys():
                raise ValueError(f"key mismatch at {location}")
            for key in expected:
                self.same(expected[key], computed[key], f"{location}/{key}")
        elif isinstance(expected, list):
            if len(expected) != len(computed):
                raise ValueError(f"length mismatch at {location}")
            for i, (a, b) in enumerate(zip(expected, computed)):
                self.same(a, b, f"{location}/{i}")
        elif isinstance(expected, (float, int)):
            if not isclose(expected, computed, rel_tol=0, abs_tol=TOLERANCE):
                raise ValueError(f"mismatch at {location}: {expected} versus {computed}")
            self.max_error = max(self.max_error, abs(expected - computed))
            self.compared += 1
        elif expected != computed:
            raise ValueError(f"mismatch at {location}")


def arm_statistics(values):
    return {"by_date": values, "mean": mean(values.values()) if values else None,
            "omit": {removed: mean(v for d, v in values.items() if d != removed)
                     for removed in values} if len(values) > 1 else {}}


def effects(totals, active_days, silent_days):
    phases = {}
    for group, row in totals.items():
        if row[0] == 0:
            continue
        weight = 3600 / row[0]
        forward, previous, difference = [], [], []
        for n in range(4):
            _, f, p, ef, ep = row[3 + n * 5:8 + n * 5]
            forward.append(weight * (f - ef))
            previous.append(weight * (p - ep))
            difference.append(forward[-1] - previous[-1])
        phases[group] = {"F": forward, "P": previous, "D": difference,
                         "primary": difference[1] - difference[0], "all_ends": sum(difference)}
    active = {d: phases[d + "/active"]["primary"] for d in active_days}
    silent = {d: phases[d + "/silent"]["primary"] for d in silent_days}
    paired = {d: a - silent[d] for d, a in active.items() if d in silent}
    return {"dates": phases, "active": arm_statistics(active),
            "silent": arm_statistics(silent), "paired": arm_statistics(paired)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--against", type=Path, required=True)
    args = parser.parse_args()
    reference = json.loads(args.against.read_text(encoding="utf-8-sig"))
    clocks, coverage, mark_audit = prepare(audit_input(args.source))
    verifier = Verify()
    verifier.same(reference["coverage"], coverage, "coverage")
    verifier.same(reference["mark_audit"], mark_audit, "mark audit")
    for offset in (0, -2, -1, 1, 2):
        totals, details = recount(clocks, offset)
        if offset == 0:
            verifier.same(reference["strata"], details, "nominal strata")
            active = [d.split("/")[0] for d, r in totals.items()
                      if d.endswith("/active") and min(r[1:3]) > 0]
            silent = [d.split("/")[0] for d, r in totals.items()
                      if d.endswith("/silent") and min(r[1:3]) > 0]
        summary = effects(totals, active, silent)
        expected = reference["shifts"][str(offset)]
        verifier.same(expected["totals"], totals, f"offset {offset} totals")
        verifier.same(expected["dates"], summary["dates"], f"offset {offset} dates")
        for arm in ("active", "silent", "paired"):
            verified = {key: expected[arm][key] for key in ("by_date", "mean", "omit")}
            verifier.same(verified, summary[arm], f"offset {offset} {arm}")
    print(f"{verifier.compared} numeric checks across five shifts; maximum absolute difference "
          f"{verifier.max_error:.3g}")


if __name__ == "__main__":
    main()
