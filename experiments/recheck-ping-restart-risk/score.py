"""Conditional marked-restart phase contrast on pinned S299R."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import io
import json
from pathlib import Path
import random
from statistics import mean

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = frozenset("sw16_126a sw16_130a sw16_134b sw16_135a sw16_136a sw17_180a "
                 "sw17_182b sw17_184a sw17_186b sw17_188a sw17_191a".split())
KINDS = {"HPS": "active", "MPS": "active", "NS": "silent"}
AGES = ((5, 10), (10, 20), (20, 60))


@dataclass
class Stratum:
    intervals: list = field(default_factory=list)
    events: list = field(default_factory=list)


@dataclass
class Session:
    tag: str
    origin: int
    kind: str
    blocks: dict = field(default_factory=lambda: defaultdict(Stratum))


def parse(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unexpected input SHA-256")
    marks = defaultdict(dict)
    sessions = defaultdict(list)
    problems = Counter()
    for line, row in enumerate(csv.DictReader(io.StringIO(raw.decode())), 2):
        tag = row["ind"]
        if tag not in TAGS:
            continue
        start = Decimal(row["sfromtot"])
        kind = row["ExposureType"]
        if kind != "BP":
            begin = round(start - 60 * Decimal(row["ExposureTime"]))
            sessions[tag, begin, kind].append(start)
        try:
            duration = Decimal(row["duration"])
        except InvalidOperation:
            problems["invalid_duration"] += 1
            continue
        if not duration.is_finite() or duration < 0:
            problems["invalid_duration"] += 1
            continue
        buzz = row["label"].startswith("BUZZ")
        key = (start, buzz)
        earlier = marks[tag].get(key)
        if earlier is not None:
            problems["repeat_marks"] += 1
            if earlier[0] != duration:
                problems["conflicting_durations"] += 1
        marks[tag][key] = (duration, line)
    return marks, sessions, problems


def gaps(marks):
    by_start = defaultdict(list)
    for (start, buzz), (duration, line) in marks.items():
        by_start[start].append((duration, buzz, line))
    end = None
    for start, group in sorted(by_start.items()):
        last = max(start + duration for duration, _, _ in group)
        if end is not None and end < start:
            lines = [line for duration, buzz, line in group if not buzz and duration >= 1]
            yield end, start, lines
        end = last if end is None else max(last, end)


def eligible(marks, bounds):
    by_tag = {tag: list(gaps(stack)) for tag, stack in marks.items()}
    inventory = defaultdict(Counter)
    sessions = []
    cases = []
    for (tag, begin, kind), timestamps in sorted(bounds.items()):
        if kind not in KINDS:
            continue
        date = tag[2:8]
        info = inventory[date, KINDS[kind]]
        info["possible"] += 1
        if any(tag == other and (begin, kind) != (shift, mode)
               and abs(begin - shift) < 2400 for other, shift, mode in bounds):
            info["overlap_excluded"] += 1
            continue
        low = max(Decimal(25), min(timestamps) - begin)
        high = min(Decimal(2375), max(timestamps) - begin)
        if (tag, kind) == ("sw17_182b", "HPS"):
            high = min(high, Decimal(1846))
        if low >= high:
            info["empty_support"] += 1
            continue

        session = Session(tag, begin, kind)
        for left, right, lines in by_tag[tag]:
            end, start = left - begin, right - begin
            if start < low or end >= high:
                continue
            info["gaps_in_support"] += 1
            age_at_event = start - end
            if age_at_event < 5:
                info["gaps_age_lt5"] += 1
            elif age_at_event >= 60:
                info["gaps_age_ge60"] += 1
            elif not lines and low <= start < high:
                info["competing_endpoints"] += 1
            for quarter in range(4):
                lo = max(low, Decimal(quarter * 600))
                hi = min(high, Decimal((quarter + 1) * 600))
                if lo >= hi:
                    continue
                for band, (young, old) in enumerate(AGES):
                    a, b = max(lo, end + young), min(hi, start, end + old)
                    success = bool(lines and lo <= start < hi and young <= age_at_event < old)
                    if a < b or success:
                        stratum = session.blocks[quarter, band]
                        if a < b:
                            stratum.intervals.append((float(a), float(b)))
                        if success:
                            stratum.events.append(float(start))
                            cases.append((tag, begin, kind, float(start), lines, quarter, band))
        for key in list(session.blocks):
            if not session.blocks[key].intervals:
                info["no_time_endpoints"] += len(session.blocks[key].events)
                del session.blocks[key]
        info["with_time"] += bool(session.blocks)
        info["with_starts"] += any(s.events for s in session.blocks.values())
        if session.blocks:
            sessions.append(session)
    return sessions, inventory, cases


def travel(t):
    return max(abs(7400 - 4.1 * t), 300) / 1480


PINGS = tuple(t + travel(t) for t in range(0, 2401, 20))


class Exposure:
    """Cumulative eligible seconds and endpoint count at any phase boundary."""
    def __init__(self, intervals, events):
        self.starts = [a for a, _ in intervals]
        self.ends = [b for _, b in intervals]
        self.cumulative = [0.0]
        for a, b in intervals:
            self.cumulative.append(self.cumulative[-1] + b - a)
        self.events = sorted(events)
        self.low = min(self.starts[0], self.events[0]) if self.events else self.starts[0]
        self.high = max(self.ends[-1], self.events[-1]) if self.events else self.ends[-1]

    def before(self, t):
        completed = bisect_right(self.ends, t)
        exposure = self.cumulative[completed]
        if completed < len(self.starts) and self.starts[completed] < t:
            exposure += t - self.starts[completed]
        return exposure, bisect_left(self.events, t)

    def phases(self, offset):
        times = [0.0, 0.0]
        starts = [0, 0]
        first = bisect_left(PINGS, self.low - offset - 5)
        last = bisect_right(PINGS, self.high - offset + 5)
        for pulse in PINGS[first:last]:
            center = pulse + offset
            a_time, a_starts = self.before(center - 5)
            b_time, b_starts = self.before(center)
            c_time, c_starts = self.before(center + 5)
            times[0] += c_time - b_time
            times[1] += b_time - a_time
            starts[0] += c_starts - b_starts
            starts[1] += b_starts - a_starts
        return times, starts


def add(book, key, exposure, time, starts):
    counts = book[key]
    total_time, total_starts = exposure.cumulative[-1], len(exposure.events)
    counts["time"] += total_time
    counts["starts"] += total_starts
    for index, name in enumerate(("forward", "pre")):
        counts[f"{name}_time"] += time[index]
        counts[f"{name}_starts"] += starts[index]
        counts[f"{name}_expected"] += total_starts * time[index] / total_time


def aggregate(sessions, offset, support_only=False):
    dates = defaultdict(Counter)
    bands = defaultdict(Counter)
    bridge = Counter()
    for session, band, exposure in sessions:
        arm = KINDS[session.kind]
        time, starts = exposure.phases(offset)
        if support_only and min(time) <= 0:
            continue
        add(dates, (session.tag[2:8], arm), exposure, time, starts)
        add(bands, (band, arm), exposure, time, starts)
        bridge[arm] += sum((event - travel(event) + 1) % 20 < 6 for event in exposure.events)
    return dates, bands, bridge


def contrast(counts, which):
    return (counts[f"{which}_starts"] - counts[f"{which}_expected"]) / counts["starts"]


def deltas(dates, arm):
    return {group: contrast(row, "forward") - contrast(row, "pre")
            for (group, kind), row in dates.items() if kind == arm and row["starts"]}


def summarize(dates):
    active, silent = (deltas(dates, arm) for arm in ("active", "silent"))
    paired = sorted(active.keys() & silent.keys())
    summary = {}
    for arm in ("active", "silent"):
        rows = [r for (_, kind), r in dates.items() if kind == arm and r["starts"]]
        if rows:
            for phase in ("forward", "pre"):
                summary[f"{arm}_{phase}"] = mean(contrast(r, phase) for r in rows)
            summary[arm] = summary[f"{arm}_forward"] - summary[f"{arm}_pre"]
    summary["paired"] = mean(active[d] - silent[d] for d in paired) if paired else None
    summary["active_dates"] = len(active)
    summary["paired_dates"] = len(paired)
    summary["omit"] = {d: mean(x for key, x in active.items() if key != d)
                       for d in sorted(active)} if len(active) > 1 else {}
    return summary


def rotations(sessions, observed):
    grouped = defaultdict(list)
    for item in sessions:
        session, _, exposure = item
        if KINDS[session.kind] == "active" and exposure.events:
            grouped[session.tag[2:8]].append(item)

    def offset_scores(items):
        return [next(iter(deltas(aggregate(items, i / 10)[0], "active").values()))
                for i in range(200)]

    grid = [offset_scores(grouped[date]) for date in sorted(grouped)]
    rng = random.Random(2652)
    hits = sum(mean(values[rng.randrange(200)] for values in grid) >= observed
               for _ in range(9999))
    return (1 + hits) / 10000


def run(path, case_path=None):
    marks, bounds, problems = parse(path)
    sessions, inventory, cases = eligible(marks, bounds)
    prepared = [(s, band, Exposure(stratum.intervals, stratum.events))
                for s in sessions for (_, band), stratum in sorted(s.blocks.items())]
    computations = {}
    for shift in (0, -2, -1, 1, 2):
        rows, bands, bridge = aggregate(prepared, shift)
        computations[str(shift)] = {
            "dates": {f"{d}/{arm}": dict(r) for (d, arm), r in sorted(rows.items())},
            "bands": {f"{AGES[b][0]}-{AGES[b][1]}/{arm}": dict(r)
                      for (b, arm), r in sorted(bands.items())},
            "summary": summarize(rows),
            "bridge": dict(bridge),
        }
    rows, _, _ = aggregate(prepared, 0)
    active = deltas(rows, "active")
    supported_rows, _, _ = aggregate(prepared, 0, support_only=True)
    if case_path is not None:
        with case_path.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("tag", "session_start", "kind", "elapsed", "source_lines",
                             "elapsed_band", "age_band", "phase", "stratum_has_time"))
            blocks = {(s.tag, s.origin, s.kind): s.blocks for s in sessions}
            for tag, origin, kind, elapsed, lines, quarter, band in cases:
                position = bisect_right(PINGS, elapsed)
                forward = position > 0 and elapsed < PINGS[position - 1] + 5
                pre = position < len(PINGS) and PINGS[position] - 5 <= elapsed
                phase = "forward" if forward else "pre" if pre else "other"
                has_time = (quarter, band) in blocks.get((tag, origin, kind), {})
                writer.writerow((tag, origin, kind, elapsed, " ".join(map(str, lines)), quarter,
                                 band, phase, has_time))
    return {
        "offsets": computations,
        "phase_reference_p": rotations(prepared, mean(active.values())) if active else None,
        "both_phases_supported": summarize(supported_rows),
        "coverage": {f"{d}/{arm}": dict(row) for (d, arm), row in sorted(inventory.items())},
        "input_flags": dict(problems),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.input, args.private_cases), allow_nan=False, indent=2))
