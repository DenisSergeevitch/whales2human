"""Score phase-specific search-train endings in the pinned S299R release."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from decimal import Decimal
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import random
from statistics import mean

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = set("""sw16_126a sw16_130a sw16_134b sw16_135a sw16_136a sw17_180a
              sw17_182b sw17_184a sw17_186b sw17_188a sw17_191a""".split())
ARMS = {"HPS": "active", "MPS": "active", "NS": "silent"}
CLASSES = ("brief", "sustained", "competing", "other")
AGES = (0, 5, 20, 60, math.inf)
OFFSETS = (0, -2, -1, 1, 2)


@dataclass
class Block:
    intervals: list = field(default_factory=list)
    events: list = field(default_factory=list)


def number(value):
    try:
        parsed = Decimal(value)
    except ArithmeticError:
        return None
    return parsed if parsed.is_finite() else None


def read_source(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unexpected input SHA-256")
    sessions, marks = defaultdict(list), defaultdict(dict)
    audit = Counter()
    for line, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        tag = row["ind"]
        if tag not in TAGS:
            continue
        start = number(row["sfromtot"])
        if start is None:
            audit["invalid_start"] += 1
            continue
        exposure = number(row["ExposureTime"])
        mode = row["ExposureType"]
        if mode != "BP" and exposure is not None:
            sessions[tag, round(start - 60 * exposure), mode].append(start)
        duration = number(row["duration"])
        if duration is None or duration < 0:
            audit["invalid_duration"] += 1
            continue
        key = (start, row["label"].startswith("BUZZ"))
        if key in marks[tag]:
            audit["duplicates"] += 1
            audit["conflicts"] += marks[tag][key][0] != duration
        marks[tag][key] = duration, line
    return sessions, marks, audit


def episodes(marks):
    union, competitors = [], []
    starts = defaultdict(list)
    for (start, buzz), (duration, line) in sorted(marks.items()):
        end = start + duration
        regular = not buzz and duration >= 1
        starts[start].append((regular, line))
        if not regular:
            competitors.append((start, end, line))
        elif union and start <= union[-1][1]:
            union[-1][1] = max(union[-1][1], end)
            union[-1][2].append(line)
        else:
            union.append([start, end, [line]])
    return union, competitors, starts, sorted(starts)


def outcome(end, high, competitors, by_start, timestamps):
    index = bisect_right(timestamps, end)
    next_start = timestamps[index] if index < len(timestamps) else None
    if next_start is not None and next_start >= high:
        next_start = None
    later = by_start[next_start] if next_start is not None else []
    overlap = [line for a, b, line in competitors if a <= end <= b]
    if overlap:
        return "competing", next_start, overlap
    if next_start is None or next_start - end >= 20:
        return "sustained", next_start, [line for _, line in later]
    if next_start - end <= 10 and all(regular for regular, _ in later):
        return "brief", next_start, [line for _, line in later]
    return "other", next_start, [line for _, line in later]


def prepare(sessions, marks):
    by_tag = {tag: episodes(series) for tag, series in marks.items()}
    blocks, inventory, cases = {}, defaultdict(Counter), []
    last = max((onset for tag, onset, mode in sessions if (tag, mode) == ("sw17_182b", "HPS")), default=None)
    for (tag, onset, mode), stamps in sorted(sessions.items()):
        if mode not in ARMS:
            continue
        group = (tag[2:8], ARMS[mode])
        counts = inventory[group]
        counts["possible"] += 1
        session = (tag, onset, mode)
        if any(tag == t and session != (t, n, m) and abs(onset - n) < 2400
               for t, n, m in sessions):
            counts["overlap"] += 1
            continue
        low = max(onset + 25, min(stamps))
        high = min(onset + 2375, max(stamps))
        if (tag, onset, mode) == ("sw17_182b", last, "HPS"):
            high = min(high, onset + 1846)
        if high - low <= 20:
            counts["empty"] += 1
            continue
        cutoff = high - 20
        counts["supported"] += 1
        regular, competitors, by_start, timestamps = by_tag[tag]
        strata = defaultdict(Block)
        for start, end, lines in regular:
            if end < low or start >= high:
                continue
            for quarter in range(4):
                stage_start = max(low, onset + quarter * 600)
                stage_end = min(cutoff, onset + (quarter + 1) * 600)
                for band, (young, old) in enumerate(zip(AGES, AGES[1:])):
                    a = max(stage_start, start + young)
                    b = min(stage_end, end) if old == math.inf else min(stage_end, end, start + old)
                    if a < b:
                        strata[quarter, band].intervals.append((float(a - onset), float(b - onset)))
            if not low <= end < high:
                continue
            if end >= cutoff:
                counts["censored"] += 1
                cases.append({"session": session, "time": str(end), "episode_rows": lines,
                              "class": "censored"})
                continue
            classification, next_start, evidence = outcome(end, high, competitors, by_start, timestamps)
            quarter = int((end - onset) // 600)
            band = bisect_left(AGES, end - start) - 1
            strata[quarter, band].events.append((float(end - onset), classification))
            cases.append({"session": session, "time": str(end), "episode_rows": lines,
                          "class": classification, "stratum": [quarter, band],
                          "evidence_rows": evidence, "next_start": str(next_start)})
        for key, block in strata.items():
            if not block.intervals:
                counts["zero_risk_endpoints"] += len(block.events)
        if any(block.intervals for block in strata.values()):
            counts["risk_sessions"] += 1
        blocks[session] = strata
    return blocks, inventory, cases


class Exposure:
    """Integral of marked search time and class-specific endpoint step functions."""

    def __init__(self, block):
        self.starts, self.ends, self.before = [], [], [0.0]
        for lo, hi in block.intervals:
            self.starts.append(lo)
            self.ends.append(hi)
            self.before.append(self.before[-1] + hi - lo)
        self.events = {kind: [] for kind in CLASSES}
        for point, kind in sorted(block.events):
            self.events[kind].append(point)

    def time_before(self, point):
        index = bisect_right(self.ends, point)
        seconds = self.before[index]
        if index < len(self.starts):
            seconds += max(0.0, point - self.starts[index])
        return seconds

    def phase(self, windows):
        seconds = 0.0
        found = Counter()
        if not self.starts:
            return seconds, found
        for lo, hi in windows:
            if hi <= self.starts[0] or lo > self.ends[-1]:
                continue
            seconds += self.time_before(hi) - self.time_before(lo)
            for kind, times in self.events.items():
                found[kind] += bisect_left(times, hi) - bisect_left(times, lo)
        return seconds, found


def arrivals(offset):
    return [e + max(abs(7400 - 4.1 * e), 300) / 1480 + offset for e in range(0, 2401, 20)]


def aggregate(selected, offset, details=False):
    pulses = arrivals(offset)
    forward = [(point, point + 5) for point in pulses]
    previous = [(point - 5, point) for point in pulses]
    results = {}
    rows = {}
    for (tag, origin, mode), strata in selected.items():
        group = f"{tag[2:8]}/{ARMS[mode]}"
        totals = results.setdefault(group, [0.0, 0.0, 0.0, *([0.0] * (5 * len(CLASSES)))])
        for (stage, age), block in strata.items():
            seconds = block.before[-1]
            if seconds <= 0:
                continue
            f_time, f_count = block.phase(forward)
            p_time, p_count = block.phase(previous)
            values = [seconds, f_time, p_time]
            for kind in CLASSES:
                n = len(block.events[kind])
                values.extend((n, f_count[kind], p_count[kind], n * f_time / seconds, n * p_time / seconds))
            for index, value in enumerate(values):
                totals[index] += value
            if details:
                rows[f"{tag}/{origin}/{mode}/{stage}/{age}"] = values
    return results, rows


def contrasts(totals):
    scale = 3600 / totals[0]
    f = [(totals[i + 1] - totals[i + 3]) * scale for i in range(3, len(totals), 5)]
    p = [(totals[i + 2] - totals[i + 4]) * scale for i in range(3, len(totals), 5)]
    d = [a - b for a, b in zip(f, p)]
    return {"F": f, "P": p, "D": d, "primary": d[1] - d[0], "all_ends": sum(d)}


def cohort(totals):
    return sorted(group.split("/")[0] for group, row in totals.items()
                  if group.endswith("/active") and min(row[1:3]) > 0), sorted(
        group.split("/")[0] for group, row in totals.items()
        if group.endswith("/silent") and min(row[1:3]) > 0)


def summarize(totals, active, silent):
    date_rows = {group: contrasts(row) for group, row in totals.items() if row[0] > 0}
    active_values = {date: date_rows[date + "/active"]["primary"] for date in active}
    silent_values = {date: date_rows[date + "/silent"]["primary"] for date in silent}
    paired_values = {date: active_values[date] - silent_values[date]
                     for date in active if date in silent_values}
    summaries = {}
    for label, series in (("active", active_values), ("silent", silent_values), ("paired", paired_values)):
        summaries[label] = {"by_date": series, "mean": mean(series.values()) if series else None,
                            "omit": {date: mean(value for key, value in series.items() if key != date)
                                     for date in series} if len(series) > 1 else {}}
    return {"dates": date_rows, **summaries}


def interval(values):
    if not values:
        return None
    draw = random.Random(265234)
    series = [values[date] for date in sorted(values)]
    reps = sorted(mean(draw.choices(series, k=len(series))) for _ in range(10000))
    return [reps[249], reps[9749]]


def phase_reference(blocks, active, observed):
    if not active:
        return None
    bank = {}
    for date in active:
        selected = {key: value for key, value in blocks.items()
                    if key[0][2:8] == date and ARMS[key[2]] == "active"}
        group = date + "/active"
        bank[date] = [contrasts(aggregate(selected, offset / 10)[0][group])["primary"]
                      for offset in range(200)]
    draw = random.Random(265233)
    greater = sum(mean(bank[date][draw.randrange(200)] for date in active) >= observed
                  for _ in range(9999))
    return (1 + greater) / 10000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    sessions, marks, audit = read_source(args.source)
    blocks, inventory, cases = prepare(sessions, marks)
    exposure = {key: {stratum: Exposure(block) for stratum, block in strata.items()}
                for key, strata in blocks.items()}
    nominal, details = aggregate(exposure, 0, details=True)
    pulses = arrivals(0)
    for case in cases:
        if case["class"] == "censored":
            continue
        session = case["session"]
        lapse = float(Decimal(case["time"]) - session[1])
        case["phase"] = ("forward" if any(p <= lapse < p + 5 for p in pulses) else
                         "previous" if any(p - 5 <= lapse < p for p in pulses) else "remaining")
        block = exposure[session][tuple(case["stratum"])]
        case["eligible"] = block.before[-1] > 0
        case["primary_forward_sustained"] = (case["eligible"] and ARMS[session[2]] == "active"
                                             and case["phase"] == "forward" and case["class"] == "sustained")
    active, silent = cohort(nominal)
    comparisons = {}
    for shift in OFFSETS:
        totals = nominal if shift == 0 else aggregate(exposure, shift)[0]
        comparisons[str(shift)] = {"totals": totals, **summarize(totals, active, silent)}
    main_result = comparisons["0"]
    for arm in ("active", "paired"):
        main_result[arm]["interval"] = interval(main_result[arm]["by_date"])
    output = {"columns": ["T", "T_forward", "T_previous", *[
        f"{kind}_{key}" for kind in CLASSES for key in ("N", "F", "P", "EF", "EP")]],
        "mark_audit": dict(audit), "coverage": {"/".join(key): val for key, val in inventory.items()},
        "strata": details, "shifts": comparisons,
        "phase_reference_p": phase_reference(exposure, active, main_result["active"]["mean"])}
    if args.private_cases:
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
