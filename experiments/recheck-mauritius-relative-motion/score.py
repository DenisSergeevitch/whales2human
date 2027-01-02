"""Paired optical motion and conditional position coverage for S130."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from math import dist, hypot
from pathlib import Path
from statistics import mean


SCENES = {3: (81356, 3, 4), 4: (81356, 6, 5), 8: (85452, 8, 9), 9: (85452, 11, 10)}
NAMES = ("Ali", "Daren")
HASHES = (
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
)
ZERO = (0.0, 0.0)


@dataclass(frozen=True)
class Mark:
    time: D
    line: int
    point: tuple | None = None


@dataclass
class Anchor:
    scene: int
    role: int
    group: str
    initial: tuple
    past: tuple
    future: tuple
    velocities: tuple
    scores: tuple
    placebo: tuple | None
    residual_center_norm: float

    @property
    def time(self):
        return self.initial[0].time

    @property
    def span(self):
        return min(mark.time for mark in self.past), max(mark.time for mark in self.future)

    @property
    def label(self):
        return (self.scene, self.role, self.initial[0].line)


def number(value):
    try:
        result = D(value)
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def scene_id(value):
    return number(value.strip().removeprefix("scene"))


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load(paths):
    for path, digest in zip(paths, HASHES, strict=True):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {path.name}")
    optical = defaultdict(list)
    source_counts = Counter()
    for row in read(paths[0]):
        optical[number(row["session_id"]), number(row["T_H0_clust"])].append(row)
        source_counts["optical_rows"] += 1
    validated = {81356: read(paths[1]), 85452: read(paths[2])}
    source_counts["validated_081356"] = len(validated[81356])
    source_counts["validated_085452"] = len(validated[85452])
    tracks = {}
    for scene, (session, first, second) in SCENES.items():
        for role, track in enumerate((first, second)):
            rows = []
            for line, row in enumerate(validated[session], 2):
                if (number(row["session_id"]), scene_id(row["scene_id"]), number(row["track"])) != (session, scene, track):
                    continue
                time = number(row["T_H0"])
                if time is None:
                    raise ValueError(f"Nonfinite validated time in scene {scene}, track {track}")
                rows.append(Mark(time, line))
            repeats = Counter(row.time for row in rows)
            marks = []
            for mark in sorted(rows, key=lambda row: (row.time, row.line)):
                point = None
                candidates = optical[session, mark.time]
                if repeats[mark.time] == 1 and len(candidates) == 1:
                    row = candidates[0]
                    location = number(row["T_H0_loc"])
                    xy = tuple(number(row[f"ref_anat_{axis}_fov"]) for axis in "xy")
                    if (scene_id(row["scene_id"]) == scene and number(row["track"]) == track
                            and row["final_ID"].strip() == NAMES[role]
                            and number(row["focal"]) == number(row["optical_subset"]) == 1
                            and None not in xy and location is not None
                            and abs(mark.time - location) <= D(".001")):
                        point = tuple(map(float, xy))
                marks.append(Mark(mark.time, mark.line, point))
            tracks[scene, role] = marks
    return tracks, dict(source_counts)


def sub(left, right):
    return tuple(x - y for x, y in zip(left, right))


def midpoint(left, right):
    return tuple((x + y) / 2 for x, y in zip(left, right))


def timespan(pair):
    return abs(pair[0].time - pair[1].time)


def pair_near(first, second, center):
    lower, upper = center - D(".200"), center + D(".200")
    options = []
    for a in first:
        if not lower <= a.time <= upper:
            continue
        for b in second:
            if lower <= b.time <= upper and abs(a.time - b.time) <= D(".100"):
                midpoint_error = abs((a.time + b.time) / 2 - center)
                if midpoint_error <= D(".150"):
                    options.append((midpoint_error, abs(a.time - b.time), a.time, b.time, a, b))
    if options:
        return min(options, key=lambda option: option[:4])[-2:]


def velocities(previous, initial):
    return tuple(
        tuple(x / float(now.time - prev.time) for x in sub(now.point, prev.point))
        for prev, now in zip(previous, initial)
    )


def position(mark):
    return mark.point


def pair_endpoints(initial, new):
    direction = sub(initial[0], initial[1])
    length = hypot(*direction)
    unit = tuple(value / length for value in direction)
    before_a, before_b = initial
    after_a, after_b = new
    da, db = sub(after_a, before_a), sub(after_b, before_b)
    common = midpoint(da, db)

    def project(vector):
        return sum(x * y for x, y in zip(vector, unit))

    return (project(db), length - dist(after_a, after_b), project(da), project(common), hypot(*common))


def outcomes(initial, target, rates):
    start = tuple(map(position, initial))
    observed = tuple(map(position, target))
    predicted = tuple(
        tuple(x + rate * float(later.time - now.time) for x, rate in zip(now.point, velocity))
        for now, later, velocity in zip(initial, target, rates)
    )
    return pair_endpoints(start, observed), pair_endpoints(start, predicted), dist(midpoint(*observed), midpoint(*predicted))


def cue(series, index, repeats):
    if index < 2:
        return "no_two_prior"
    first, second, third = (mark.time for mark in series[index - 2:index + 1])
    if any(repeats[time] != 1 for time in (first, second, third)):
        return "duplicate_time"
    gaps = (second - first, third - second)
    if all(D(".050") <= gap <= D(".150") for gap in gaps):
        return "short"
    if all(D(".200") <= gap <= D(".350") for gap in gaps):
        return "ordinary"
    return "outside_gap_contrast"


def predictors(anchor, first, second):
    if anchor.point is None:
        return "no_initial_a"
    time = anchor.time
    prior_b = [mark for mark in second if time - D(".100") <= mark.time < time]
    if not prior_b:
        return "no_initial_b"
    initial = (anchor, prior_b[-1])
    if initial[0].point == initial[1].point:
        return "zero_initial_separation"
    past = pair_near(first, second, time - D(".500"))
    if past is None:
        return "no_reference_pair"
    return initial, past, velocities(past, initial)


def cutoff_check(anchor, first, second, expected):
    earlier_a = [mark for mark in first if mark.time <= anchor.time]
    earlier_b = [mark for mark in second if mark.time < anchor.time]
    added = Mark(anchor.time, 0, (1.0e6, -1.0e6))
    altered_a = earlier_a + [Mark(anchor.time + D(".010"), 0, (-1.0e6, 1.0e6))]
    assert predictors(anchor, earlier_a, earlier_b) == expected
    assert predictors(anchor, altered_a, earlier_b + [added]) == expected


def trials(tracks):
    by_group = defaultdict(list)
    funnel = Counter()
    cases = []
    for (scene, role), series in tracks.items():
        repeats = Counter(mark.time for mark in series)
        first = [mark for mark in series if mark.point is not None]
        second = [mark for mark in tracks[scene, 1 - role] if mark.point is not None]
        for index, anchor in enumerate(series):
            group = cue(series, index, repeats)
            case = {"id": (scene, role, anchor.line), "group": group}
            cases.append(case)
            funnel[scene, role, group, "anchors"] += 1
            if group not in ("short", "ordinary"):
                continue
            frozen = predictors(anchor, first, second)
            cutoff_check(anchor, first, second, frozen)
            if isinstance(frozen, str):
                funnel[scene, role, group, frozen] += 1
                case["exclusion"] = frozen
                continue
            initial, past, rates = frozen
            funnel[scene, role, group, "pre_eligible"] += 1
            future = pair_near(first, second, anchor.time + D(".500"))
            if future is None:
                funnel[scene, role, group, "no_future_pair"] += 1
                case["exclusion"] = "no_future_pair"
                continue
            funnel[scene, role, group, "future_pair"] += 1
            observed, motion, residual_norm = outcomes(initial, future, rates)
            prior = pair_near(first, second, anchor.time - D("1.000"))
            placebo = None
            if prior and all(old.time < new.time for old, new in zip(prior, past)) and past[0].point != past[1].point:
                past_observed, past_motion, _ = outcomes(past, initial, velocities(prior, past))
                placebo = sub(past_observed, past_motion)
            item = Anchor(scene, role, group, initial, past, future, rates,
                          (observed, motion, sub(observed, motion)), placebo, residual_norm)
            by_group[scene, role, group].append(item)
            case.update({"past": [mark.line for mark in past], "initial": [mark.line for mark in initial],
                         "future": [mark.line for mark in future], "scores": item.scores, "placebo": placebo})
    return by_group, funnel, cases


def compatible(short, ordinary):
    s_a, s_b = short.initial
    o_a, o_b = ordinary.initial
    lag_error = abs((s_a.time - s_b.time) - (o_a.time - o_b.time))
    return (abs(short.time - ordinary.time) <= D("5") and lag_error <= D(".050")
            and abs(dist(s_a.point, s_b.point) - dist(o_a.point, o_b.point)) <= 5
            and dist(midpoint(s_a.point, s_b.point), midpoint(o_a.point, o_b.point)) <= 5
            and all(dist(a, b) <= 20 for a, b in zip(short.velocities, ordinary.velocities)))


def overlap(left, right):
    return max(left[0], right[0]) <= min(left[1], right[1])


def matches(groups, disjoint, max_lag=D(".100")):
    matched = []
    ordinary_used = set()
    for scene in SCENES:
        intervals = []
        short_marks = sorted(
            (item for role in range(2) for item in groups[scene, role, "short"]),
            key=lambda item: (item.time, item.role),
        )
        for short in short_marks:
            if timespan(short.future) > max_lag:
                continue
            options = []
            for ordinary in groups[scene, short.role, "ordinary"]:
                if ordinary.label in ordinary_used or timespan(ordinary.future) > max_lag:
                    continue
                if not compatible(short, ordinary):
                    continue
                if disjoint and (overlap(short.span, ordinary.span)
                                 or any(overlap(span, marked) for span in (short.span, ordinary.span) for marked in intervals)):
                    continue
                options.append(ordinary)
            if options:
                chosen = min(options, key=lambda item: (abs(item.time - short.time), item.time))
                matched.append((short, chosen))
                ordinary_used.add(chosen.label)
                intervals.extend((short.span, chosen.span))
    return matched


def average(values):
    return tuple(map(mean, zip(*values))) if values else None


def match_summary(pairs):
    report = {}
    for scene in SCENES:
        local = [(short, ordinary) for short, ordinary in pairs if short.scene == scene]
        placebo = [sub(a.placebo, b.placebo) for a, b in local if a.placebo is not None and b.placebo is not None]
        report[scene] = {
            "pairs": len(local),
            "hold_difference": average([sub(a.scores[0], b.scores[0]) for a, b in local]),
            "motion_difference": average([sub(a.scores[2], b.scores[2]) for a, b in local]),
            "short_residual_midpoint_norm": mean(a.residual_center_norm for a, b in local) if local else None,
            "ordinary_residual_midpoint_norm": mean(b.residual_center_norm for a, b in local) if local else None,
            "placebo_pairs": len(placebo),
            "placebo_difference": average(placebo),
        }
    return report


def coverage(tracks):
    strata = defaultdict(list)
    rows = []
    for (scene, role), series in tracks.items():
        companion = tracks[scene, 1 - role]
        first_time = min(series[0].time, companion[0].time)
        last_time = max(series[-1].time, companion[-1].time)
        usable = [mark for mark in companion if mark.point is not None]
        for anchor in series:
            t = anchor.time
            if anchor.point is None or t - 2 < first_time or t + 1 > last_time:
                continue
            recent = [mark for mark in usable if t - 1 <= mark.time < t]
            if not recent:
                continue
            earlier = recent[-1]
            key = (scene, role, int(t - earlier.time > D(".250")),
                   int(hypot(*midpoint(anchor.point, earlier.point)) > 15), int(len(recent) > 1))
            values = (dist(anchor.point, earlier.point),
                      int(any(t < mark.time <= t + 1 for mark in usable)),
                      int(any(t - 2 <= mark.time < t - 1 for mark in usable)))
            strata[key].append(values)
            rows.append(((scene, role, anchor.line), key, values))
    return strata, rows


def separation_summary(rows, flag):
    means = [[], []]
    for row in rows:
        means[row[flag]].append(row[0])
    delta = mean(means[1]) - mean(means[0]) if all(means) else None
    return [len(group) for group in means], delta


def coverage_summary(strata):
    report = {}
    for file, scenes in [("all", SCENES), ("081356", (3, 4)), ("085452", (8, 9))]:
        recognized = {key: rows for key, rows in strata.items() if key[0] in scenes}
        combined = [row for rows in recognized.values() for row in rows]
        standalone = [[], []]
        calibrated = []
        detailed = []
        for key, rows in sorted(recognized.items()):
            following, past = (separation_summary(rows, flag) for flag in (1, 2))
            for index, (counts, delta) in enumerate((following, past)):
                if min(counts):
                    standalone[index].append((min(counts), delta))
            weight = min(*following[0], *past[0])
            if weight:
                calibrated.append((weight, following[1], past[1]))
            detailed.append((key, following, past, weight))

        def weighted(effects, index):
            total = sum(row[0] for row in effects)
            return sum(row[0] * row[index] for row in effects) / total if total else None

        report[file] = {
            "rows": len(combined),
            "unadjusted": [separation_summary(combined, index) for index in (1, 2)],
            "adjusted_separately": [weighted(effects, 1) for effects in standalone],
            "common": [weighted(calibrated, index) for index in (1, 2)],
            "common_strata": len(calibrated),
            "common_weight": sum(row[0] for row in calibrated),
            "strata": detailed,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs=3, type=Path, metavar="CSV")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    tracks, sources = load(args.inputs)
    anchors, funnel, cases = trials(tracks)
    pairings = {
        "main": matches(anchors, True),
        "overlap_allowed": matches(anchors, False),
        "lag_50ms": matches(anchors, True, D(".050")),
    }
    strata, coverage_cases = coverage(tracks)
    payload = {
        "source_rows": sources,
        "tracks": [[*key, len(rows), sum(mark.point is not None for mark in rows)] for key, rows in sorted(tracks.items())],
        "funnel": [(*key, count) for key, count in sorted(funnel.items())],
        "matches": {variant: match_summary(pairs) for variant, pairs in pairings.items()},
        "coverage": coverage_summary(strata),
    }
    if args.cases:
        details = {"trials": cases, "coverage": coverage_cases,
                   "matches": {key: [[a.label, b.label] for a, b in pairs] for key, pairs in pairings.items()}}
        args.cases.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
