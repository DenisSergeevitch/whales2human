"""Matched rapid runs and the other tag's listed search intervals."""
import csv
import hashlib
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from math import isfinite, log
from statistics import mean, median
from pathlib import Path

SECOND = 1_000_000
OFFSETS = {"sw18_140": 2_093_460_000, "sw19_241": 4_230_110_000}
DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
FIELDS = (
    "tag", "shift", "direction", "run", "arm", "status", "match",
    "p", "q", "y", "near_rapid",
)


def read_marks(path):
    tags = {pair + letter: [] for pair in OFFSETS for letter in "ab"}
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected S429C SHA-256")
        stream.seek(0)
        for row in stream:
            if b"sw18_140" not in row and b"sw19_241" not in row:
                continue
            _, seconds, name, depth = row.split()
            name = name.strip(b'"').decode("ascii")
            if name in tags:
                tags[name].append((round(Decimal(seconds.decode()) * SECOND), float(depth)))
    return tags


class Marks:
    def __init__(self, rows, offset=0):
        ordered = sorted(rows, key=lambda row: row[0])
        self.times = [t + offset for t, _ in ordered]
        self.depths = [z for _, z in ordered]
        self.gaps = [b - a for a, b in zip(self.times, self.times[1:])]
        self.fast_ends = [t for t, gap in zip(self.times[1:], self.gaps) if 0 < gap < 50_000]
        self.segments = [0] if ordered else []
        self.segment_starts = [self.times[0]] if ordered else []
        for gap, a, b in zip(self.gaps, self.depths, self.depths[1:]):
            split = gap > 60 * SECOND or any(isfinite(z) and z < 200 for z in (a, b))
            self.segments.append(self.segments[-1] + split)
            if split:
                self.segment_starts.append(self.times[len(self.segments) - 1])

    def index(self, time):
        return bisect_left(self.times, time)

    def pace(self, start, end):
        lo, hi = self.index(start), self.index(end)
        ordinary = [gap for gap in self.gaps[lo:max(lo, hi - 1)] if 250_000 <= gap <= 1_500_000]
        return median(ordinary) if len(ordinary) >= 5 else None

    def any_fast(self, start, end):
        i = bisect_left(self.fast_ends, start)
        return i < len(self.fast_ends) and self.fast_ends[i] <= end

    def starts(self):
        previous_fast = False
        for i, gap in enumerate(self.gaps):
            fast = 0 < gap < 50_000
            if fast and not previous_fast:
                yield i
            previous_fast = fast

    def arm(self, start, cutoff):
        n = 0
        for i in range(start, min(start + 10, len(self.gaps))):
            if self.times[i + 1] > cutoff:
                break
            gap = self.gaps[i]
            if not 0 < gap < 50_000:
                if n >= 4 and gap >= 50_000:
                    return "short"
                break
            n += 1
        return "long" if n == 10 else "unclassified"

    def state(self, t):
        older, prior = t - 10 * SECOND, t - 20 * SECOND
        w_i, z_i = self.index(older) - 1, self.index(t) - 1
        if w_i < 0 or z_i < 0:
            return None
        w, z = self.depths[w_i], self.depths[z_i]
        if not all(isfinite(depth) and depth >= 300 for depth in (w, z)):
            return None
        if older - self.times[w_i] > 2 * SECOND or t - self.times[z_i] > 2 * SECOND:
            return None
        segment = self.segments[z_i]
        if self.segments[self.index(prior)] != segment:
            return None
        q, p = self.pace(prior, older), self.pace(older, t)
        if q is None or p is None:
            return None
        return State(z, z - w, p, q, segment, t - self.segment_starts[segment])


@dataclass
class State:
    depth: float
    depth_change: float
    pace: float
    old_pace: float
    segment: int
    segment_age: int

    def close(self, other):
        high_p, low_p = max(self.pace, other.pace), min(self.pace, other.pace)
        scaled = self.pace * other.old_pace, other.pace * self.old_pace
        return (
            abs(self.depth - other.depth) <= 50
            and abs(self.depth_change - other.depth_change) <= 15
            and 5 * high_p <= 6 * low_p
            and 5 * max(scaled) <= 6 * min(scaled)
        )


@dataclass
class Event:
    run: int
    time: int
    arm: str
    a: State
    b: State
    record: dict

    def close(self, other):
        return (
            self.arm != other.arm
            and (self.a.segment, self.b.segment) == (other.a.segment, other.b.segment)
            and self.a.close(other.a)
            and self.b.close(other.b)
        )


def admission(a, b, i):
    t = a.times[i]
    cutoff = t + SECOND
    arm = a.arm(i, cutoff)
    if arm == "unclassified":
        return arm, "unclassified", None, None
    a_state, b_state = a.state(t), b.state(t)
    if a_state is None:
        return arm, "A-history", None, None
    if b_state is None:
        return arm, "B-history", None, None
    if b.any_fast(t - 5 * SECOND, cutoff):
        return arm, "B-rapid", None, None
    return arm, "admitted", a_state, b_state


def prefix_check(a, b, i, observed):
    t = a.times[i]
    cutoff = t + SECOND
    prefixes = []
    for stream in (a, b):
        lo = max(0, stream.index(t - 22 * SECOND) - 1)
        hi = bisect_right(stream.times, cutoff)
        prefixes.append((lo, Marks(list(zip(stream.times[lo:hi], stream.depths[lo:hi])))))
    (offset, a_local), (_, b_local) = prefixes
    local = admission(a_local, b_local, i - offset)
    assert local[:2] == observed[:2], (t, local, observed)
    for state, expected in zip(local[2:], observed[2:]):
        if expected is not None:
            assert state is not None
            assert (state.depth, state.depth_change, state.pace, state.old_pace) == (
                expected.depth, expected.depth_change, expected.pace, expected.old_pace,
            )


def opportunities(tag, shift, direction, a, b):
    rows, kept = [], []
    last = None
    for run, i in enumerate(a.starts(), 1):
        t = a.times[i]
        outcome = admission(a, b, i)
        prefix_check(a, b, i, outcome)
        arm, status, a_state, b_state = outcome
        row = dict.fromkeys(FIELDS, "")
        row.update(tag=tag, shift=shift, direction=direction, run=run, arm=arm, status=status)
        rows.append(row)
        if status != "admitted":
            continue
        if last is not None and t - last < 30 * SECOND:
            row["status"] = "thin"
            continue
        row["status"] = "unmatched"
        kept.append(Event(run, t, arm, a_state, b_state, row))
        last = t

    unused, pairs = [], []
    for item in kept:
        unused = [event for event in unused if item.time - event.time <= 300 * SECOND]
        match = next((event for event in reversed(unused) if item.close(event)), None)
        if match is None:
            unused.append(item)
            continue
        unused.remove(match)
        long, short = (item, match) if item.arm == "long" else (match, item)
        pairs.append((long, short))
        for event, partner in ((long, short), (short, long)):
            event.record.update(status="matched", match=partner.run)
    # Read follow-up only after matching is complete.
    for pair in pairs:
        for event in pair:
            t = event.time
            y = b.pace(t + 3 * SECOND, t + 13 * SECOND)
            event.record.update(p=event.b.pace, q=event.b.old_pace, y=y if y is not None else "",
                                near_rapid=int(b.any_fast(t + SECOND + 1, t + 3 * SECOND)))
    return rows, pairs


def contrast(long, short):
    return log(long["p"] / long["y"]) - log(short["p"] / short["y"])


def availability(row):
    if row["y"] == "":
        return 0, 1
    result = int(row["y"] < row["p"])
    return result, result


def summarize(records):
    complete = [(long, short) for long, short in records if long["y"] != "" and short["y"] != ""]
    guard = [(long, short) for long, short in complete if not (long["near_rapid"] or short["near_rapid"])]
    joint = Counter(f"{int(long['y'] != '')}{int(short['y'] != '')}" for long, short in records)
    bounds = [(availability(a)[0] - availability(b)[1], availability(a)[1] - availability(b)[0])
              for a, b in records]

    def scores(pairs):
        if not pairs:
            return None
        return {
            "post": mean(contrast(a, b) for a, b in pairs),
            "prior": mean(log(a["q"] / a["p"]) - log(b["q"] / b["p"]) for a, b in pairs),
            "long_persistence": mean(abs(log(a["p"] / a["y"])) for a, _ in pairs),
            "long_adjusted": mean(abs(log(0.98 * a["p"] / a["y"])) for a, _ in pairs),
            "short_persistence": mean(abs(log(b["p"] / b["y"])) for _, b in pairs),
        }

    return {
        "matched": len(records), "complete": len(complete), "guard_complete": len(guard),
        "availability": {key: joint[key] for key in ("00", "01", "10", "11")},
        "binary_bounds": list(map(mean, zip(*bounds))) if bounds else None,
        "scores": scores(complete), "guard_scores": scores(guard),
    }


def main(input_path, case_path):
    data = read_marks(input_path)
    summaries, all_rows = {}, []
    for tag, offset in OFFSETS.items():
        for shift in (0, -1, 1):
            marks = {letter: Marks(data[tag + letter], (offset + shift * SECOND) if letter == "b" else 0)
                     for letter in "ab"}
            all_pairs, direction_results = [], {}
            for direction in ("ab", "ba"):
                a, b = direction
                rows, pairs = opportunities(tag, shift, direction, marks[a], marks[b])
                all_rows.extend(rows)
                all_pairs.extend(pairs)
                status = Counter(f"{row['arm']}:{row['status']}" for row in rows)
                direction_results[direction] = dict(status=status, **summarize(
                    [(long.record, short.record) for long, short in pairs]
                ))
            balance = defaultdict(list)
            for long, short in all_pairs:
                for tag_role in ("a", "b"):
                    a, b = getattr(long, tag_role), getattr(short, tag_role)
                    balance[tag_role + "_depth_m"].append(a.depth - b.depth)
                    balance[tag_role + "_depth_change_m"].append(a.depth_change - b.depth_change)
                    balance[tag_role + "_pace_ms"].append((a.pace - b.pace) / 1000)
                    balance[tag_role + "_pace_log_ratio"].append(log(a.pace / a.old_pace) - log(b.pace / b.old_pace))
                    balance[tag_role + "_segment_age_s"].append((a.segment_age - b.segment_age) / SECOND)
            summaries.setdefault(tag, {})[shift] = {
                "directions": direction_results,
                "balance_long_minus_short": {key: mean(values) for key, values in balance.items()},
                "pairs": [(long.record, short.record) for long, short in all_pairs],
            }

    for shifts in summaries.values():
        nominal = {(a["direction"], a["run"], b["run"]) for a, b in shifts[0]["pairs"]}
        for summary in shifts.values():
            records = summary.pop("pairs")
            current = {(a["direction"], a["run"], b["run"]) for a, b in records}
            summary.update(summarize(records), common_with_nominal=len(current & nominal))
    if min(groups[0]["complete"] for groups in summaries.values()) >= 10:
        date_scores = [groups[0]["scores"] for groups in summaries.values()]
        summary = {"post_equal_date": mean(s["post"] for s in date_scores),
                   "post_leave_date_out": sorted(s["post"] for s in date_scores)}
    else:
        summary = None

    with case_path.open("w", newline="", encoding="ascii") as stream:
        writer = csv.DictWriter(stream, FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)
    print(json.dumps({"groups": summaries, "supported_nominal_summary": summary,
                      "cutoff_checks": len(all_rows)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: score.py CLALL PRIVATE_CASES")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
