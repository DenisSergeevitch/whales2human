"""Forecast a late two-gap cadence using only pre-cutoff detections."""

import argparse
import csv
import hashlib
import json
import os
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from math import dist, hypot
from pathlib import Path
from statistics import mean, median

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


DIGEST = "94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097"
DAY = 86400
SCENARIOS = {"main": (0.5, 1), "position": (2.0, 1), "clock": (0.5, 2)}


@dataclass
class Track:
    ids: tuple
    times: tuple
    points: tuple


@dataclass(frozen=True)
class Opportunity:
    receiver: int
    sender: int
    anchor: int
    cutoff: float
    beat: float
    difference: float
    trend: float
    distance: float
    arm: str
    cue: int | None

    @property
    def key(self):
        return self.receiver, self.anchor


def read_tracks(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("S2754F SHA-256 mismatch")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    if len(rows) != 130402:
        raise ValueError("S2754F row count mismatch")
    ids = np.array([int(row["oid"]) for row in rows])
    data = np.array([
        (int(datetime.fromisoformat(row["time_utc"]).replace(tzinfo=UTC).timestamp()),
         (float(row["lon"]) + 159.95) * 102.75, (float(row["lat"]) - 22.55) * 110.75)
        for row in rows
    ])
    dt, dx, dy = np.diff(data, axis=0).T
    breaks = np.flatnonzero((dt < 0) | (dt > 2400) | (np.hypot(dx, dy) > 3)) + 1
    return [Track(tuple(int(i) for i in marks), tuple(int(t) for t in xy[:, 0]),
                  tuple(map(tuple, xy[:, 1:])))
            for marks, xy in zip(np.split(ids, breaks), np.split(data, breaks))]


def historical_expected(times):
    gaps = np.diff(times)
    lengths = np.full(len(gaps), np.nan)
    valid = (gaps >= 8) & (gaps <= 40)
    for k in np.flatnonzero(valid):
        around = [gaps[j] for j in range(k - 8, k + 9, 2)
                  if j != k and 0 <= j < len(gaps)
                  and valid[min(k, j):max(k, j) + 1].all()]
        if len(around) >= 4:
            lengths[k] = median(around)
    return lengths


def spent_scope(tracks):
    """Historical centered estimates are used only for the spent list."""
    starts = np.array([track.times[0] for track in tracks])
    ends = np.array([track.times[-1] for track in tracks])
    arrays = [np.asarray(track.points) for track in tracks]
    cases, intervals, scope = 0, set(), defaultdict(set)
    for b, receiver in enumerate(tracks):
        bt = np.asarray(receiver.times)
        expected = historical_expected(bt)
        good = (abs(np.diff(bt) - expected) <= 5)
        for a in np.flatnonzero((starts < ends[b] + 1200) & (ends > starts[b] - 1200)):
            if a == b:
                continue
            a = int(a)
            at = np.asarray(tracks[a].times)
            use = (at >= starts[b] - 60) & (at <= ends[b] + 60)
            ax, ay = arrays[a][use].T
            at = at[use]
            bx, by = arrays[b].T
            distances = np.hypot(ax - np.interp(at, bt, bx), ay - np.interp(at, bt, by))
            reach = (distances >= 3) & (distances < 40)
            arrivals = np.sort(at[reach] + distances[reach] / 1.5)
            index = np.searchsorted(arrivals, bt[:-1], side="left")
            potential = np.flatnonzero(good & (index < len(arrivals)))
            kept = potential[arrivals[index[potential]] - bt[potential] < expected[potential]]
            if len(kept):
                cases += len(kept)
                intervals.update((b, int(k)) for k in kept)
                scope[b, a].update(int(bt[k] // DAY) for k in kept)
    summary = (cases, len(intervals), len({b for b, _ in scope}),
               len({tuple(sorted(pair)) for pair in scope}), len(set.union(*scope.values())))
    if summary != (9803, 9217, 133, 104, 46):
        raise ValueError(f"spent scope mismatch: {summary}")
    return dict(scope), summary


def earlier_rhythm(times, k):
    if k < 8:
        return None
    marks = times[k - 8:k + 1]
    gaps = [end - start for start, end in zip(marks, marks[1:])]
    if min(gaps) < 8 or max(gaps) > 40:
        return None
    first, second = median(gaps[::2]), median(gaps[1::2])
    return first, (first + second) / 2, mean(gaps[4:]) - mean(gaps[:4])


def arrivals(sender, bt, bp, window_lo, window_hi, error, u, include_cutoff):
    left = bisect_left(sender.times, bt - 60)
    right = bisect_right(sender.times, include_cutoff)
    for i in range(left, right):
        t = sender.times[i]
        distance = dist(sender.points[i], bp)
        if not 3 <= distance < 40:
            continue
        q = 2 * error + 0.010 * (abs(t - bt) + 2 * u)
        low = t - u + max(0.0, distance - q) / 1.56
        high = t + u + hypot(distance + q, 2.0) / 1.44
        if low <= window_hi and high >= window_lo:
            yield sender.ids[i], distance > q and low > window_lo and high < window_hi


def classify(tracks, histories, senders, b, a, k, error, u):
    receiver, sender = tracks[b], tracks[a]
    history = histories[b][k]
    if history is None:
        return "receiver-history", None
    bt, bp = receiver.times[k], receiver.points[k]
    h, beat, trend = history
    cutoff = bt + h / 2
    if bisect_right(receiver.times, cutoff) != k + 1:
        return "receiver-reported-by-cutoff", None
    last = bisect_right(sender.times, cutoff - u) - 1
    if last < 0 or cutoff - sender.times[last] > 40 or histories[a][last] is None:
        return "sender-history", None
    difference = histories[a][last][1] - beat
    if abs(difference) < 2:
        return "tempo-contrast", None
    separation = dist(sender.points[last], bp)
    q = 2 * error + 0.010 * (abs(sender.times[last] - bt) + 2 * u)
    if not 3 <= separation < 40 or separation <= q:
        return "matching-source-range", None
    found = list(arrivals(sender, bt, bp, bt + u, cutoff, error, u, cutoff))
    if found and (len(found) != 1 or not found[0][1]):
        return "ambiguous-arrival", None
    for other in senders[b, bt // DAY] - {a}:
        if next(arrivals(tracks[other], bt, bp, bt + u, cutoff, error, u, cutoff), None):
            return "competing-track", None
    arm = "exposed" if found else "control"
    return arm, Opportunity(b, a, k, cutoff, beat, difference, trend, separation, arm,
                            found[0][0] if found else None)


def strict_prefix(track, cutoff):
    end = bisect_right(track.times, cutoff)
    later = int(cutoff) + 1
    return Track(track.ids[:end] + (-1,), track.times[:end] + (later,),
                 track.points[:end] + ((10000.0, 10000.0),))


def check_prefix(tracks, histories, senders, row, error, u):
    eligible = {row.receiver} | senders[row.receiver, tracks[row.receiver].times[row.anchor] // DAY]
    changed = list(tracks)
    for track in eligible:
        changed[track] = strict_prefix(tracks[track], row.cutoff)
    tested = classify(changed, histories, senders, row.receiver, row.sender, row.anchor, error, u)
    if tested != (row.arm, row):
        raise ValueError("changed future rows altered an opportunity")


def choose_matches(exposed, controls):
    used, matches, unmatched = set(), [], []
    for row in sorted(exposed, key=lambda r: (r.cutoff, r.receiver, r.anchor, r.sender)):
        if row.key in used:
            unmatched.append((row, "anchor-used"))
            continue
        possible = [other for other in controls[row.receiver, row.sender]
                    if other.key not in used and other.key != row.key
                    and abs(other.cutoff - row.cutoff) <= 1200
                    and other.difference * row.difference > 0
                    and abs(other.beat - row.beat) <= 2
                    and abs(other.difference - row.difference) <= 2
                    and abs(other.trend - row.trend) <= 1
                    and abs(other.distance - row.distance) <= 3]
        if not possible:
            unmatched.append((row, "no-control"))
            continue
        control = min(possible, key=lambda r: (abs(r.cutoff - row.cutoff), r.cutoff, r.anchor))
        used.update((row.key, control.key))
        matches.append((row, control))
    return matches, unmatched


def next_cycle(base, cutoff, notes, u):
    if len(notes) < 4:
        return "fewer-than-four-marks", None
    first, second, third, fourth = notes[:4]
    if not all(8 <= right - left <= 40
               for left, right in zip((base, first, second, third), notes[:4])):
        return "gap-out-of-range", None
    if first - u <= cutoff:
        return "first-possibly-underway", None
    if fourth + u > base + 160:
        return "horizon", None
    return "complete", ((fourth - second) / 2, (second - base) / 2)


class DateBlocks:
    def __init__(self):
        self.parents = {}

    def root(self, day):
        self.parents.setdefault(day, day)
        while self.parents[day] != day:
            day = self.parents[day]
        return day

    def connect(self, *days):
        roots = {self.root(day) for day in days}
        for root in roots:
            self.parents[root] = min(roots)


def group_dates(tracks, scope, broad, matches):
    groups, dates_by_track = DateBlocks(), defaultdict(set)
    for (b, a), dates in scope.items():
        dates_by_track[b].update(dates)
        dates_by_track[a].update(dates)
    for track, dates in dates_by_track.items():
        begin, end = tracks[track].times[0], tracks[track].times[-1]
        for day in sorted(dates):
            groups.root(day)
            if day + 1 in dates and begin < (day + 1) * DAY <= end:
                groups.connect(day, day + 1)
    for b, k in broad:
        times = tracks[b].times
        groups.connect(*range(times[k - 8] // DAY, (times[k] + 160) // DAY + 1))
    for row, control in matches:
        bt = tracks[row.receiver].times
        groups.connect(bt[row.anchor] // DAY, bt[control.anchor] // DAY)
    return groups


def sign(difference):
    return 1 if difference > 0 else -1


def score_match(tracks, row, control, u, error):
    sides = []
    for member in (row, control):
        receiver = tracks[member.receiver]
        anchor = receiver.times[member.anchor]
        notes = receiver.times[member.anchor + 1:member.anchor + 5]
        status, observed = next_cycle(anchor, member.cutoff, notes, u)
        direction = sign(member.difference)
        sides.append({
            "receiver_oid": receiver.ids[member.anchor], "sender": member.sender,
            "cue_oid": member.cue, "status": status,
            "later_cue": bool(list(arrivals(tracks[member.sender], anchor,
                                           receiver.points[member.anchor], member.cutoff,
                                           notes[3] + u, error, u, notes[3] + 2 * u)))
            if observed else None,
            "targets": receiver.ids[member.anchor + 1:member.anchor + 5],
            "late": direction * (observed[0] - member.beat) if observed else None,
            "early": direction * (observed[1] - member.beat) if observed else None,
            "trend": direction * member.trend,
            "range": sorted(direction * (period - member.beat) for period in (8, 40))
            if observed is None else [direction * (observed[0] - member.beat)] * 2,
        })
    return sides


def average_or_none(values):
    return mean(values) if values else None


def interval(values):
    if not values:
        return None
    randomizer = random.Random(27543224)
    draws = [mean(randomizer.choices(values, k=len(values))) for _ in range(10000)]
    return np.percentile(draws, [2.5, 97.5], method="linear").tolist()


def summarise(rows):
    blocks, bounds = defaultdict(list), defaultdict(list)
    all_trends = defaultdict(list)
    arm_status, later = [Counter(), Counter()], [0, 0]
    for day, (left, right) in rows:
        for arm, side in enumerate((left, right)):
            arm_status[arm][side["status"]] += 1
            later[arm] += bool(side["later_cue"])
        bounds[day].append((left["range"][0] - right["range"][1],
                            left["range"][1] - right["range"][0]))
        all_trends[day].append(left["trend"] - right["trend"])
        if left["late"] is not None and right["late"] is not None:
            blocks[day].append((left["late"] - right["late"], left["early"] - right["early"],
                                left["trend"] - right["trend"]))
    per_block = {day: [len(cases), *(mean(part) for part in zip(*cases))]
                 for day, cases in sorted(blocks.items())}
    main = [value[1] for value in per_block.values()]
    largest = min(per_block, key=lambda day: (-per_block[day][0], day), default=None)
    return {
        "matched": len(rows), "complete": sum(b[0] for b in per_block.values()),
        "blocks": len(per_block), "match_blocks": len(bounds),
        "follow_up": [dict(status) for status in arm_status], "later_cues": later,
        "late": average_or_none(main), "ci95": interval(main),
        "pooled": average_or_none([case[0] for cases in blocks.values() for case in cases]),
        "early": average_or_none([b[2] for b in per_block.values()]),
        "pretrend": average_or_none([b[3] for b in per_block.values()]),
        "pretrend_all": average_or_none([mean(v) for v in all_trends.values()]),
        "drop_largest": average_or_none([v[1] for day, v in per_block.items() if day != largest]),
        "largest_matches": per_block[largest][0] if largest is not None else 0,
        "all_match_bounds": [mean(mean(v[i] for v in rows) for rows in bounds.values())
                             for i in range(2)] if bounds else None,
        "block_rows": list(per_block.values()),
    }


def possible_collision(tracks, senders, receiver, b, day, index):
    target = receiver.times[index]
    point = receiver.points[index]
    for a in senders[b, day]:
        source = tracks[a]
        begin = bisect_left(source.times, target - 29)
        end = bisect_right(source.times, target + 29)
        for candidate in range(begin, end):
            distance = dist(point, source.points[candidate])
            if 3 <= distance < 40 and abs(source.times[candidate] - target) <= distance / 1.5 + 2:
                return True
    return False


def calibrate(tracks, broad, histories, senders, groups):
    counts, exclusions, detectable_blocks, private = defaultdict(Counter), Counter(), set(), []
    for b, k in sorted(broad):
        receiver = tracks[b]
        t = receiver.times[k]
        cutoff = t + histories[b][k][0] / 2
        if bisect_right(receiver.times, cutoff) != k + 1:
            exclusions["receiver-reported-by-cutoff"] += 1
            private.append([receiver.ids[k], "receiver-reported-by-cutoff"])
            continue
        notes = receiver.times[k + 1:k + 6]
        status, original = next_cycle(t, cutoff, notes, 1)
        if original is None:
            exclusions[status] += 1
            private.append([receiver.ids[k], status])
            continue
        detectable_blocks.add(groups.root(t // DAY))
        tests = []
        for direction in (-1, 1):
            tests.append((f"early_{direction}", (notes[0] + direction, *notes[1:]), direction))
            tests.append((f"persistent_{direction}",
                          tuple(v + direction * min(2, max(0, i - 1)) for i, v in enumerate(notes)),
                          direction))
        for i in range(4):
            dropped = notes[:i] + notes[i + 1:]
            tests.extend((("delete", dropped, 0), (f"delete_{i + 1}", dropped, 0)))
            if possible_collision(tracks, senders, receiver, b, t // DAY, k + 1 + i):
                tests.append(("coincidence_delete", dropped, 0))
        issues = []
        for test, altered, direction in tests:
            status, observed = next_cycle(t, cutoff, altered, 1)
            bucket = counts[test]
            bucket["attempts"] += 1
            delta = None if observed is None else observed[0] - original[0]
            if observed is None:
                bucket[status] += 1
            else:
                bucket["retained"] += 1
                bucket["large"] += abs(delta) >= 1
                bucket["recovered"] += delta * direction >= 1
            if delta is None or (test.startswith("persistent") and delta * direction < 1) or (
                    not test.startswith("persistent") and abs(delta) >= 1):
                issues.append([test, status, delta])
        if issues:
            private.append([receiver.ids[k], issues])
    anchors = counts["persistent_1"]["attempts"]
    deletion = counts["delete"]
    passes = (anchors >= 200 and len(detectable_blocks) >= 8 and deletion["retained"] > 0
              and deletion["large"] / deletion["retained"] <= 0.10
              and all(counts[f"persistent_{d}"]["recovered"] / anchors >= 0.90
                      and counts[f"early_{d}"]["large"] / anchors <= 0.05 for d in (-1, 1)))
    return {"anchors": anchors, "blocks": len(detectable_blocks), "passes": passes,
            "exclusions": dict(exclusions), "trials": {k: dict(v) for k, v in counts.items()}}, private


def label(summary, calibration):
    if summary["complete"] < 40 or summary["blocks"] < 8:
        return "unsupported-complete-matches"
    if not calibration["passes"]:
        return "calibration-failed"
    if summary["ci95"][1] < 1:
        return "material-convergence-ruled-out-for-complete-matches"
    rates = [status.get("complete", 0) / summary["matched"] for status in summary["follow_up"]]
    if (summary["late"] >= 1 and summary["ci95"][0] > 0 and summary["drop_largest"] > 0
            and abs(summary["pretrend"]) < 0.5 and abs(rates[0] - rates[1]) <= 0.10):
        return "descriptive-convergence"
    return "inconclusive"


def run(path, case_path):
    tracks = read_tracks(path)
    scope, historical = spent_scope(tracks)
    histories = [[earlier_rhythm(track.times, k) for k in range(len(track.times))]
                 for track in tracks]
    by_day = defaultdict(set)
    broad, candidates = set(), []
    for (b, a), dates in sorted(scope.items()):
        for day in sorted(dates):
            by_day[b, day].add(a)
            times = tracks[b].times
            begin, end = bisect_left(times, day * DAY), bisect_left(times, (day + 1) * DAY)
            candidates.extend((b, a, k) for k in range(begin, end))
            broad.update((b, k) for k in range(begin, end) if histories[b][k] is not None)
    result, private = {"historical": historical, "broad_history_anchors": len(broad)}, {}
    for name, (error, u) in SCENARIOS.items():
        exposed, controls, counts, refused, tested = [], defaultdict(list), Counter(), [], set()
        for b, a, k in candidates:
            arm, row = classify(tracks, histories, by_day, b, a, k, error, u)
            counts[arm] += 1
            if row is None:
                refused.append([tracks[b].ids[k], a, arm])
            elif arm == "exposed":
                exposed.append(row)
            else:
                controls[b, a].append(row)
            if row and arm not in tested:
                check_prefix(tracks, histories, by_day, row, error, u)
                tested.add(arm)
        matches, unmatched = choose_matches(exposed, controls)
        groups = group_dates(tracks, scope, broad, matches)
        rows = [(groups.root(tracks[row.receiver].times[row.anchor] // DAY),
                 score_match(tracks, row, control, u, error)) for row, control in matches]
        result[name] = summarise(rows)
        result[name]["opportunities"] = dict(counts)
        result[name]["unmatched"] = dict(Counter(reason for _, reason in unmatched))
        result[name]["prefix_checks"] = sorted(tested)
        private[name] = {"matches": rows, "refused": refused,
                         "unmatched": [[tracks[row.receiver].ids[row.anchor], row.sender, reason]
                                       for row, reason in unmatched]}
        if name == "main":
            result["calibration"], private["calibration"] = calibrate(
                tracks, broad, histories, by_day, groups)
    result["verdict"] = label(result["main"], result["calibration"])
    if case_path:
        case_path.write_text(json.dumps({"summary": result, "cases": private}, separators=(",", ":")),
                             encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("--cases", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(run(arguments.notes, arguments.cases), sort_keys=True))
