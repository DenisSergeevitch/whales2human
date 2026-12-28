"""Replay the frozen Kauai phase test. Optional audit locators stay private."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from math import cos, hypot, pi, sin
import os
from pathlib import Path
import random
from statistics import median

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

SHA = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"
DAY = 86400
NAMES = ("early", "phase1", "phase2", "slope", "count1", "count2")


@dataclass(frozen=True)
class Prefix:
    index: int
    period: float
    jitter: float
    beat: float


@dataclass(frozen=True)
class Offer:
    receiver: int
    sender: int
    decision: float
    arrival: float
    prefix: Prefix


def read(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Input SHA-256 differs from the pinned table")
    tracks = []
    for row in csv.DictReader(raw.decode().splitlines()):
        mark = datetime.fromisoformat(row["time_utc"] + "+00:00").timestamp()
        point = ((float(row["lon"]) + 159.95) * 102.75,
                 (float(row["lat"]) - 22.55) * 110.75)
        if not tracks or not 0 <= mark - tracks[-1][0][-1] <= 2400:
            tracks.append(([], [], []))
        times, points, oids = tracks[-1]
        times.append(mark)
        points.append(point)
        oids.append(int(row["oid"]))
    if sum(len(t[0]) for t in tracks) != 223727 or len(tracks) != 2162:
        raise ValueError("Unexpected input dimensions")
    return tracks


def rhythm(marks, index):
    if index < 4:
        return None
    recent = marks[index - 4:index + 1]
    gaps = [right - left for left, right in zip(recent, recent[1:])]
    period = median(gaps)
    if not 180 <= period <= 660:
        return None
    deviations = [abs(gap - period) for gap in gaps]
    jitter = median(deviations) / period
    if max(deviations) > 0.25 * period or jitter > 0.12:
        return None
    return Prefix(index, period, jitter, recent[-1] + period)


def prefix_at(marks, cutoff):
    return rhythm(marks, bisect_left(marks, cutoff) - 1)


class Archive:
    def __init__(self, tracks):
        self.tracks = tracks
        self.events = sorted((time, track, index) for track, (times, _, _) in
                             enumerate(tracks) for index, time in enumerate(times))
        self.times = [time for time, _, _ in self.events]

    def events_between(self, start, end, inclusive=False):
        lo = bisect_left(self.times, start)
        hi = (bisect_right if inclusive else bisect_left)(self.times, end)
        return self.events[lo:hi]

    def conflicts(self, offer, mode):
        decision = offer.decision
        receiver = offer.receiver
        point = self.tracks[receiver][1][offer.prefix.index]
        if mode == "later":
            minimum, maximum = decision, offer.prefix.beat + 30
        else:
            minimum, maximum = decision - 60, decision
        for time, source, index in self.events_between(minimum, maximum, mode == "symmetric"):
            if source == receiver or (source == offer.sender and time == decision):
                continue
            if mode == "later" and time == decision:
                continue
            distance = hypot(point[0] - self.tracks[source][1][index][0],
                             point[1] - self.tracks[source][1][index][1])
            if not 10 <= distance <= 45:
                continue
            arrival = time + distance / 1.5
            if mode == "original" and minimum <= arrival < decision:
                return True
            if mode == "symmetric" and minimum <= arrival <= decision + 30:
                return True
            if mode == "later" and decision <= arrival <= maximum:
                return True
        return False


def slow(marks, cutoff):
    return bisect_left(marks, cutoff) - bisect_left(marks, cutoff - 320) <= 7


def select_control(archive, offer, prefixes):
    marks = archive.tracks[offer.receiver][0]
    base = offer.prefix
    candidates = []
    for prefix in prefixes:
        if prefix.index == base.index:
            continue
        period_difference = abs(prefix.period / base.period - 1)
        jitter_difference = abs(prefix.jitter - base.jitter)
        if period_difference > 0.15 or jitter_difference > 0.05:
            continue
        decision = prefix.beat - (base.beat - offer.decision)
        if decision // DAY != offer.decision // DAY:
            continue
        separation = abs(decision - offer.decision)
        if separation < 3 * max(prefix.period, base.period):
            continue
        if bisect_left(marks, decision) - 1 != prefix.index or not slow(marks, decision):
            continue
        arrival = prefix.beat - (base.beat - offer.arrival)
        control = Offer(offer.receiver, -1, decision, arrival, prefix)
        candidates.append(((period_difference, jitter_difference, separation, decision), control))
    for _, control in sorted(candidates, key=lambda item: item[0]):
        if not archive.conflicts(control, "symmetric"):
            return control
    return None


def offers(archive):
    original, symmetric = [], []
    counts = Counter()
    tracks = archive.tracks
    for receiver, (marks, points, _) in enumerate(tracks):
        prefixes = [p for i in range(4, len(marks)) if (p := rhythm(marks, i))]
        candidates = []
        for prefix in prefixes:
            last = marks[prefix.index]
            x, y = points[prefix.index]
            for time, sender, index in archive.events_between(prefix.beat - 60,
                                                               prefix.beat - 16):
                if sender == receiver or time <= last:
                    continue
                if bisect_left(marks, time) - 1 != prefix.index:
                    continue
                if not slow(marks, time):
                    continue
                sx, sy = tracks[sender][1][index]
                distance = hypot(x - sx, y - sy)
                if not 10 <= distance <= 45:
                    continue
                arrival = time + distance / 1.5
                if not 10 <= prefix.beat - arrival < 30:
                    continue
                sender_marks = tracks[sender][0]
                if bisect_right(sender_marks, time) - bisect_left(sender_marks, time) != 1:
                    continue
                if not slow(sender_marks, time) or bisect_left(sender_marks, time) == bisect_left(sender_marks, time - 660):
                    continue
                offer = Offer(receiver, sender, time, arrival, prefix)
                counts["eligible_before_conflict"] += 1
                if archive.conflicts(offer, "original"):
                    counts["original_conflict"] += 1
                    continue
                candidates.append(offer)
        candidates.sort(key=lambda offer: (offer.decision, tracks[offer.sender][2][0]))
        original_next = symmetric_next = float("-inf")
        for offer in candidates:
            passed_symmetric = not archive.conflicts(offer, "symmetric")
            if not passed_symmetric:
                counts["symmetric_extra_conflict"] += 1
            control = select_control(archive, offer, prefixes)
            if control is None:
                counts["no_control"] += 1
                continue
            for arm in (offer, control):
                truncated = marks[:bisect_left(marks, arm.decision)]
                altered = truncated + [arm.decision, arm.decision + 1e6]
                if prefix_at(altered, arm.decision) != arm.prefix:
                    raise AssertionError("Future mark changed a frozen beat")
            if offer.decision >= original_next:
                original.append((offer, control))
                original_next = offer.decision + 3 * offer.prefix.period
            else:
                counts["original_repeated"] += 1
            if passed_symmetric and offer.decision >= symmetric_next:
                symmetric.append((offer, control))
                symmetric_next = offer.decision + 3 * offer.prefix.period
            elif passed_symmetric:
                counts["symmetric_repeated"] += 1
    return original, symmetric, dict(counts)


def boundaries(offer):
    period = offer.prefix.period
    first = offer.prefix.beat + period / 2
    return offer.arrival + 10, offer.arrival + 30, first, first + period, first + 2 * period


def metrics(marks, offer, changes=(False, 0, 0)):
    first, last, left, middle, right = boundaries(offer)
    delete_early, first_delay, second_delay = changes
    early = bisect_left(marks, last) - bisect_left(marks, first)
    phases, counts, cosine = [0.0, 0.0], [0, 0], [0.0, 0.0]
    until = right + max(first_delay, second_delay)
    for time in marks[bisect_left(marks, last):bisect_left(marks, until)]:
        if left <= time < middle:
            time += first_delay
        elif middle <= time < right:
            time += second_delay
        if not left <= time < right:
            continue
        cycle = int(time >= middle)
        period = offer.prefix.period
        angle = 2 * pi * (time - offer.prefix.beat - (cycle + 1) * period) / period
        phases[cycle] += period * sin(angle) / (2 * pi)
        counts[cycle] += 1
        cosine[cycle] += cos(angle)
    return [0 if delete_early else early, *phases, phases[1] - phases[0], *counts, *cosine]


def linked_days(tracks, original, symmetric):
    links = set()
    for marks, _, _ in tracks:
        links.update(range(int(marks[0] // DAY), int(marks[-1] // DAY)))
    for pair in original + symmetric:
        for offer in pair:
            links.update(range(int(offer.decision // DAY), int(boundaries(offer)[-1] // DAY)))
    base = {}
    for day in sorted(links):
        base[day + 1] = base.get(day, day)
    return base


def safe_arrival(tracks, offer):
    last = tracks[offer.receiver][0][offer.prefix.index]
    distance = (offer.arrival - offer.decision) * 1.5
    elapsed = offer.decision - last
    uncertainty = 0.004 * (elapsed + (distance + 0.004 * elapsed) / (1.45 - 0.004))
    early = offer.decision + max(0, distance - uncertainty) / 1.55 - 1
    late = offer.decision + (distance + uncertainty) / 1.45 + 1
    return offer.prefix.beat - late >= 10 and offer.prefix.beat - early < 30


def group_pairs(pairs, linked):
    result = defaultdict(list)
    for pair in pairs:
        day = int(pair[0].decision // DAY)
        result[linked.get(day, day)].append(pair)
    return dict(sorted(result.items()))


def percentile_indices(size, rng):
    return np.array([rng.choices(range(size), k=size) for _ in range(10000)])


def bootstrap_counts(size, seed=2687):
    if size < 1:
        return None
    indices = percentile_indices(size, random.Random(seed))
    return np.array([np.bincount(draw, minlength=size) for draw in indices], dtype=float) / size


def describe(active, control, sizes, weights):
    difference = active - control
    estimate = difference.mean(axis=0)
    interval = np.percentile(weights @ difference[:, :6], [2.5, 97.5], axis=0)
    biggest = int(np.argmax(sizes))
    without = np.delete(difference, biggest, axis=0).mean(axis=0) if len(sizes) > 1 else np.zeros(8)
    baseline = control.mean(axis=0)
    eligible = len(sizes) >= 30 and all(baseline[[4, 5]] >= 0.80) and all(baseline[[6, 7]] >= 0.45)
    verdict = "unresolved"
    if not eligible:
        verdict = "unsupported"
    elif baseline[0] >= 0.10 and interval[1, 0] < 0:
        within = all(interval[0, 3:6] >= [-10, -0.10, -0.10]) and all(interval[1, 3:6] <= [10, 0.10, 0.10])
        if all(interval[0, 1:3] > 0) and all(estimate[1:3] >= 10) and within and all(without[1:3] > 0):
            verdict = "carry-forward"
        elif min(interval[1, 1:3]) < 10:
            verdict = "falsification"
    return {"groups": len(sizes), "pairs": sum(sizes), "baseline": baseline.tolist(),
            "active": active.mean(axis=0).tolist(), "difference": estimate[:6].tolist(),
            "interval": interval.T.tolist(), "without_largest": without[:6].tolist(),
            "largest_group": int(max(sizes)), "verdict": verdict}


def panels(groups, tracks):
    active, control = [], []
    place = {"exposed": [Counter(), Counter()], "control": [Counter(), Counter()]}
    for pairs in groups.values():
        scores = [[], []]
        for pair in pairs:
            for i, offer in enumerate(pair):
                score = metrics(tracks[offer.receiver][0], offer)
                scores[i].append(score)
                key = ("exposed", "control")[i]
                for k in (0, 1):
                    place[key][k][min(score[4 + k], 2)] += 1
        active.append(np.mean(scores[0], axis=0))
        control.append(np.mean(scores[1], axis=0))
    return np.array(active), np.array(control), place


def simulate(groups, ordinary, tracks):
    cases = {"none": (False, 0, 0), "deletion": (True, 0, 0),
             "delay": (True, 20, 20), "tempo": (True, 20, 40)}
    sizes = np.array([len(pairs) for pairs in groups.values()], dtype=int)
    if len(sizes) < 2:
        return {label: {panel: {"unsupported": 200} for panel in ("all", "without_largest")}
                for label in cases}
    biggest = int(np.argmax(sizes))
    result = {}
    for label, alteration in cases.items():
        active = np.array([np.mean([metrics(tracks[control.receiver][0], control, alteration)
                                    for _, control in pairs], axis=0) for pairs in groups.values()])
        result[label] = {}
        for panel, included in (("all", list(range(len(sizes)))),
                                ("without_largest", [i for i in range(len(sizes)) if i != biggest])):
            rng = random.Random(3028)
            weights = bootstrap_counts(len(included))
            verdict = Counter()
            for _ in range(200):
                draw = rng.choices(included, k=len(included))
                verdict[describe(active[draw], ordinary[draw], sizes[draw].tolist(), weights)["verdict"]] += 1
            result[label][panel] = dict(verdict)
    return result


def locator(offer, tracks):
    marks, _, oids = tracks[offer.receiver]
    return {"track_oid": oids[0], "last_oid": oids[offer.prefix.index],
            "decision": offer.decision, "arrival": offer.arrival,
            "period": offer.prefix.period, "beat": offer.prefix.beat}


def run(path, audit_path):
    tracks = read(path)
    archive = Archive(tracks)
    original, symmetric, counts = offers(archive)
    group_map = linked_days(tracks, original, symmetric)
    variants = {
        "original": original, "symmetric": symmetric,
        "arrival_bound": [pair for pair in original if safe_arrival(tracks, pair[0])],
        "no_later_competing_cue": [pair for pair in original if all(not archive.conflicts(arm, "later") for arm in pair)],
        "track_lists_through_followup": [pair for pair in original if all(tracks[arm.receiver][0][-1] >= boundaries(arm)[-1] for arm in pair)],
    }
    result = {"selection": counts, "columns": NAMES, "panels": {}}
    for name, pairs in variants.items():
        groups = group_pairs(pairs, group_map)
        if not groups:
            result["panels"][name] = {"groups": 0, "pairs": 0, "verdict": "unsupported"}
            if name == "original":
                result["simulation"] = simulate(groups, [], tracks)
            continue
        active, control, place = panels(groups, tracks)
        sizes = [len(rows) for rows in groups.values()]
        panel = describe(active, control, sizes, bootstrap_counts(len(sizes)))
        panel["marks_per_window"] = place
        panel["raw_exposed"] = np.sum(active * np.array(sizes)[:, None], axis=0).tolist()
        panel["raw_control"] = np.sum(control * np.array(sizes)[:, None], axis=0).tolist()
        result["panels"][name] = panel
        if name != "original":
            continue
        result["simulation"] = simulate(groups, control, tracks)
        result["original_groups"] = []
        for number, (day, size, a, c) in enumerate(zip(groups, sizes, active, control), 1):
            date = datetime.fromtimestamp(day * DAY, tz=timezone.utc)
            winter = date.year if date.month >= 8 else date.year - 1
            result["original_groups"].append({"group": number, "winter": winter, "pairs": size,
                                              "exposed": a.tolist(), "control": c.tolist()})
        if audit_path:
            audit = [{"group": number, "pairs": [[locator(arm, tracks) for arm in pair] for pair in pairs],
                      "exposed": active[number - 1].tolist(), "control": control[number - 1].tolist()}
                     for number, pairs in enumerate(groups.values(), 1)]
            Path(audit_path).write_text(json.dumps(audit), encoding="utf-8")
    if audit_path and not original:
        Path(audit_path).write_text("[]", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table")
    parser.add_argument("--audit", help="private path for independent recount locators")
    options = parser.parse_args()
    print(json.dumps(run(options.table, options.audit), indent=2))
