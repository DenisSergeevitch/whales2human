"""Frozen T-3240 forecast on the pinned Norwegian buzz and minute tables."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
import math
import os
from pathlib import Path
import zipfile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import rdata

SECOND = 1_000_000
MINUTE = 60 * SECOND
RELEASES = (
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
)
DEPLOYMENTS = (
    ("2005-07-18", "sw05_199", (39947, 45795, 53832), None),
    ("2017-07-01", "sw17_182", (60953, 62236), 80280),
    ("2017-07-05", "sw17_186", (61431, 83338), 101520),
)


def clocks():
    groups, origins, cutoffs = {}, {}, {}
    for date, group, offsets, stop in DEPLOYMENTS:
        midnight = int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())
        tags = tuple(group + letter for letter in "abc"[:len(offsets)])
        groups[group] = tags
        for tag, offset in zip(tags, offsets):
            origins[tag] = (midnight + offset) * SECOND
            cutoffs[tag] = None if stop is None else (midnight + stop) * SECOND
    return groups, origins, cutoffs


def tick(value):
    return round(Decimal(str(value)) * SECOND)


def number(value):
    return math.nan if value in ("", "NA") else float(value)


@dataclass(frozen=True)
class Mark:
    key: int
    start: int
    duration: int | None
    rate: float
    classified: bool
    fine: bool
    depth: float
    speed: float
    effort: float

    @property
    def end(self):
        return None if self.duration is None else self.start + self.duration

    @property
    def eligible(self):
        return (
            self.classified and self.duration is not None and self.duration > 0
            and math.isfinite(self.rate) and self.rate > 0
        )

    @property
    def peak(self):
        return math.log(self.rate)


@dataclass(frozen=True)
class Minute:
    start: int
    run: int | None
    depth: float
    covered: bool


@dataclass(frozen=True)
class Phase:
    run: int
    age: float
    depth: float
    change: float

    @property
    def features(self):
        return (math.log1p(self.age), self.depth, self.change)


@dataclass
class Tag:
    marks: list
    minutes: list

    def __post_init__(self):
        self.starts = [mark.start for mark in self.marks]
        self.grid = [minute.start for minute in self.minutes]
        if len(set(self.starts)) != len(self.starts) or len(set(self.grid)) != len(self.grid):
            raise ValueError("Repeated timestamp on a tag")

    def last_complete(self, issue, shift=0):
        return bisect_right(self.grid, min(issue, issue - shift) - MINUTE) - 1

    def phase(self, issue, shift=0):
        index = self.last_complete(issue, shift)
        if index < 1:
            return None
        first, second = self.minutes[index-1:index+1]
        native = issue - shift
        if (
            not first.covered or not second.covered or first.run != second.run
            or first.start + MINUTE != second.start
            or not 0 <= native - second.start - MINUTE < MINUTE
        ):
            return None
        return Phase(second.run, (native - second.run) / SECOND,
                     second.depth, second.depth - first.depth)

    def covered(self, start, stop):
        if start >= stop:
            return True
        left = bisect_right(self.grid, start) - 1
        right = bisect_left(self.grid, stop) - 1
        if left < 0 or right < left:
            return False
        rows = self.minutes[left:right+1]
        return (
            rows[-1].start + MINUTE >= stop
            and rows[-1].start - rows[0].start == MINUTE * (right-left)
            and all(row.covered for row in rows)
        )

    def donor(self, index):
        mark = self.marks[index]
        phase = self.phase(mark.start)
        if (
            not mark.eligible or phase is None
            or not all(math.isfinite(v) for v in (mark.depth, mark.speed, mark.effort))
            or mark.effort < 0
        ):
            return None
        previous = self.predecessor(index, 1800)
        features = (
            *phase.features, math.log(mark.duration / SECOND), mark.depth,
            mark.speed, math.log1p(mark.effort), previous.peak if previous else 0.0,
            int(previous is None),
        )
        return phase, features

    def predecessor(self, index, limit):
        if index == 0:
            return None
        mark = self.marks[index-1]
        if mark.eligible and 0 < self.marks[index].start - mark.end <= limit * SECOND:
            return mark
        return None


def load(buzz_path, minute_path):
    for path, digest in zip((buzz_path, minute_path), RELEASES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected release of {path.name}")
    groups, origins, cutoffs = clocks()
    marks = defaultdict(list)
    with zipfile.ZipFile(buzz_path) as archive:
        with archive.open("IsojunnoMiller_2018_btab.csv") as stream:
            for key, row in enumerate(csv.DictReader(io.TextIOWrapper(stream)), 1):
                label = row["ind"]
                if label not in origins:
                    continue
                duration = number(row["duration"])
                marks[label].append(Mark(
                    key, origins[label] + tick(row["sfromtot"]),
                    tick(row["duration"]) if math.isfinite(duration) else None,
                    number(row["rMax"]), row["buzztype"] not in ("", "NA"),
                    row["filtBool1"] == "TRUE", number(row["depth_mean"]),
                    number(row["vspeed_mean"]), number(row["odba_rms"]),
                ))
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda data, attrs: data}
    table = rdata.read_rda(minute_path, constructor_dict=classes)["mtab"]
    minutes = defaultdict(list)
    for row in table.itertuples(index=False):
        label = row.Tag_ID
        if label not in origins:
            continue
        start = tick(row.Start_UTC)
        if start - tick(row.sfromtot) != origins[label]:
            raise ValueError(f"Inconsistent recording origin for {label}")
        depth = float(row.depth_first)
        stop = cutoffs[label]
        upas = float(row.UPAS_tsince)
        baseline = (
            row.Session == "Baseline" and math.isfinite(depth) and depth >= 20
            and (stop is None or start + MINUTE <= stop)
            and (stop is not None or (math.isfinite(upas) and upas != 0))
        )
        minutes[label].append((start, depth, baseline, float(row.nBUZZ)))
    tags = {}
    for label in origins:
        events = sorted(marks[label], key=lambda mark: (mark.start, mark.key))
        bins = sorted(minutes[label])
        if not events or not bins or any((row[0]-bins[0][0]) % MINUTE for row in bins):
            raise ValueError(f"Missing input or misaligned minute grid for {label}")
        starts = [event.start for event in events]
        timeline = []
        for start, depth, baseline, count in bins:
            run = None
            if baseline:
                earlier = timeline[-1] if timeline else None
                run = (earlier.run if earlier and earlier.run is not None
                       and earlier.start + MINUTE == start else start)
            marked = bisect_left(starts, start + MINUTE) - bisect_left(starts, start)
            timeline.append(Minute(start, run, depth, baseline and count == marked))
        tags[label] = Tag(events, timeline)
    return groups, tags


def select(tags, other_tags, issue, shifts):
    ranked = []
    for label in other_tags:
        shift = shifts.get(label, 0)
        donor = tags[label]
        for index, mark in enumerate(donor.marks[:bisect_left(donor.starts, min(issue, issue - shift))]):
            if mark.end is not None and 30 * SECOND <= issue - mark.end - shift <= 600 * SECOND:
                ranked.append((-(mark.end + shift), label, mark.key, index))
    if not ranked:
        return "no prior A", None
    _, label, _, index = min(ranked)
    timeline = tags[label]
    shift = shifts.get(label, 0)
    native = issue - shift
    if any(mark.end is not None and mark.end > native
           for mark in timeline.marks[:bisect_left(timeline.starts, min(issue, native))]):
        return "A ongoing", None
    donor = timeline.donor(index)
    current = timeline.phase(issue, shift)
    if donor is None or current is None:
        return "A phase or predictors", None
    mark = timeline.marks[index]
    last = timeline.minutes[timeline.last_complete(issue, shift)]
    if not timeline.covered(mark.start, last.start + MINUTE):
        return "A prefix coverage", None
    return None, (label, index, current)


def issue_case(tags, group_tags, b, index):
    tag = tags[b]
    issue = tag.marks[index].start
    previous = tag.predecessor(index, 600)
    if previous is None:
        return "B history", None, ()
    phase = tag.phase(issue)
    if phase is None:
        return "B phase", None, ()
    if not tag.covered(previous.start, tag.minutes[tag.last_complete(issue)].start + MINUTE):
        return "B prefix coverage", None, ()
    others = [label for label in group_tags if label != b]
    reason, candidate = select(tags, others, issue, {})
    if candidate is None:
        return reason, None, ()
    a, index_a, phase_at_issue = candidate
    failed_shifts = []
    for move in (-15, 15):
        subsets = [others] + ([[label] for label in others] if len(others) > 1 else [])
        for subset in subsets:
            _, changed = select(tags, others, issue, {label: move * SECOND for label in subset})
            if changed is None or changed[:2] != candidate[:2]:
                failed_shifts.append(move)
                break
    donor = tags[a]
    mark_a = donor.marks[index_a]
    phase_a, donor_x = donor.donor(index_a)
    old = tag.predecessor(index-1, 1800)
    history = (
        previous.peak, (old or previous).peak, int(old is None),
        math.log1p((issue - previous.end)/SECOND), *phase.features,
    )
    joint = (
        *history, *phase_a.features, *phase_at_issue.features,
        math.log1p((issue - mark_a.end)/SECOND), *donor_x[3:],
    )
    return None, (a, index_a, history, joint), tuple(failed_shifts)


def verify_prefix(tags, labels, b, index, expected, failed_shifts):
    issue = tags[b].marks[index].start
    prefix = {}
    for label in labels:
        source = tags[label]
        events = source.marks[:bisect_left(source.starts, issue)]
        if label == b:
            events.append(replace(source.marks[index], duration=None, rate=math.nan,
                                  classified=False, fine=False))
        minutes = source.minutes[:source.last_complete(issue)+1]
        prefix[label] = Tag(events, minutes)
    if issue_case(prefix, labels, b, index) != (None, expected, failed_shifts):
        raise AssertionError("Changing the target or later marks changed the forecast")


def overlaps(first, second):
    return first.start < second.end and second.start < first.end


def controls(tag, index, target, donor_phase):
    cue = tag.marks[index]
    choices, futures = [], []
    past_lag = target.start - cue.end
    for pos, mark in enumerate(tag.marks):
        displacement = abs(mark.start - cue.start)
        future_lag = mark.start - target.end
        phase_distance = 60 * SECOND <= displacement <= 1800 * SECOND
        future_distance = (
            30 * SECOND <= future_lag <= 600 * SECOND
            and abs(future_lag - past_lag) <= 120 * SECOND
        )
        if not (phase_distance or future_distance) or not mark.eligible:
            continue
        context = tag.donor(pos)
        if context is None or not tag.covered(mark.start, mark.end):
            continue
        phase, _ = context
        if (
            phase.run != donor_phase.run or abs(phase.age-donor_phase.age) > 600
            or abs(phase.depth-donor_phase.depth) > 150
            or abs(phase.change-donor_phase.change) > 20
        ):
            continue
        if phase_distance and not overlaps(mark, cue) and not overlaps(mark, target):
            choices.append(pos)
        if future_distance:
            futures.append((abs(future_lag-past_lag), mark.start, mark.key, pos))
    return choices, min(futures)[-1] if futures else None


def assemble(groups, tags):
    stages, all_rows, cases, nominal = defaultdict(Counter), [], [], []
    for group, labels in groups.items():
        for b in labels:
            for index, target in enumerate(tags[b].marks):
                record = {"group": group, "b": b, "target": target.key}
                reason, case, failed_shifts = issue_case(tags, labels, b, index)
                if case is not None:
                    verify_prefix(tags, labels, b, index, case, failed_shifts)
                    a, cue, history, joint = case
                    source = tags[a]
                    mark = source.marks[cue]
                    phase, donor_x = source.donor(cue)
                    record.update(a=a, cue=mark.key, history=history, joint=joint, x=mark.peak, donor_x=donor_x)
                    if not target.eligible:
                        reason = "B outcome summary"
                    elif not tags[b].covered(target.start, target.end):
                        reason = "B follow-up coverage"
                    else:
                        matches, future = controls(source, cue, target, phase)
                        record.update(
                            phase_keys=[source.marks[pos].key for pos in matches],
                            future_key=None if future is None else source.marks[future].key,
                            outcome=target.peak,
                            fine=(mark.fine and target.fine and tags[b].marks[index-1].fine),
                            phase_data=[(source.marks[pos].peak, source.donor(pos)[1]) for pos in matches],
                            future_data=None if future is None else (
                                source.marks[future].peak, source.donor(future)[1]),
                        )
                        nominal.append((record, failed_shifts))
                        if not failed_shifts:
                            cases.append(record)
                    if failed_shifts:
                        reason = f"clock {failed_shifts[0]:+} s"
                        record = {"group": group, "b": b, "target": target.key}
                record["status"] = reason or "scored"
                stages[group][record["status"]] += 1
                all_rows.append(record)
    return stages, all_rows, cases, nominal


def weights(cases, keys):
    grouped = defaultdict(Counter)
    for row in cases:
        grouped[row["group"]][tuple(row[key] for key in keys)] += 1
    return np.array([
        1 / (len(grouped) * len(grouped[row["group"]])
             * grouped[row["group"]][tuple(row[key] for key in keys)]) for row in cases
    ])


def ridge(cases, features, target, per, *, held):
    if not cases or any(row["group"] == held for row in cases):
        raise AssertionError(f"Invalid training rows for {features}, holding out {held}")
    x = np.array([row[features] for row in cases])
    y = np.array([row[target] for row in cases])
    w = weights(cases, per)
    mean = w @ x
    scale = np.sqrt(w @ (x - mean)**2)
    scale[np.all(x == x[0], axis=0)] = 1.0
    z = (x - mean)/scale
    intercept = w @ y
    slopes = np.linalg.solve(z.T @ (w[:, None] * z) + .10 * np.eye(z.shape[1]),
                             z.T @ (w * (y-intercept)))
    return lambda x: float(intercept + ((np.array(x)-mean)/scale) @ slopes)


def evaluate(groups, issued, cases):
    splits = {}
    for group in groups:
        train = [row for row in cases if row["group"] != group]
        targets = [row for row in cases if row["group"] == group]
        if not train or not targets:
            continue
        training_issues = [row for row in issued if row["group"] != group and "cue" in row]
        donor_rows = list({row["cue"]: row for row in training_issues}.values())
        h = ridge(train, "history", "outcome", ("a", "b"), held=group)
        j = ridge(train, "joint", "outcome", ("a", "b"), held=group)
        donors = ridge(donor_rows, "donor_x", "x", ("cue",), held=group)
        splits[group] = {
            "held_scored": len(targets),
            "training_scored": Counter(row["group"] for row in train),
            "training_issues": Counter(row["group"] for row in training_issues),
            "training_donors": Counter(row["group"] for row in donor_rows),
        }
        for row in targets:
            y, x = row["outcome"], row["x"]
            joint = j(row["joint"])
            actual = joint + .25*(x-joint)
            row["prediction"] = {"history": h(row["history"]), "joint": joint,
                                 "actual": actual, "opposite": joint-.25*(x-joint)}
            row["loss"] = {key: (value-y)**2 for key, value in row["prediction"].items()}
            expect = donors(row["donor_x"])
            if row["phase_data"]:
                row["loss"]["phase"] = float(np.mean([
                    (joint + .25*(expect + peak - donors(features) - joint) - y)**2
                    for peak, features in row["phase_data"]
                ]))
            if row["future_data"] is not None:
                peak, features = row["future_data"]
                row["loss"]["future"] = (joint + .25*(expect + peak - donors(features) - joint) - y)**2
            # A casewise positive control with its outcome fixed to the registered update.
            planted = joint + .25*(x-joint)
            if (actual-planted)**2 != 0:
                raise AssertionError("Planted outcome recovery failed")
    return splits


def panel_coverage(rows):
    panels = {"all": rows, "phase": [row for row in rows if row["phase_keys"]],
              "future": [row for row in rows if row["future_key"] is not None]}
    return {
        panel: {"n": len(selected), "A": len({row["cue"] for row in selected})}
        for panel, selected in panels.items()
    }


def clock_coverage(groups, nominal):
    """Count nominal matches retained by each registered eligibility screen."""
    scenarios = {"nominal": set(), "passes_minus_15_s": {-15},
                 "passes_plus_15_s": {15}, "passes_both": {-15, 15}}
    return {
        scenario: {
            group: panel_coverage([
                row for row, failures in nominal
                if row["group"] == group and not blocked.intersection(failures)
            ]) for group in groups
        } for scenario, blocked in scenarios.items()
    }


def summarize(cases):
    metrics = {"all": ("history", "joint", "actual", "opposite"),
               "phase": ("joint", "actual", "phase"), "future": ("joint", "actual", "future")}
    summary = {}
    for panel, keys in metrics.items():
        rows = [r for r in cases if "loss" in r and all(k in r["loss"] for k in keys)]
        by_group = {}
        for group in sorted({row["group"] for row in rows}):
            selected = [r for r in rows if r["group"] == group]
            directions = sorted({(r["a"], r["b"]) for r in selected})
            losses = weights(selected, ("a", "b"))
            by_group[group] = {
                "n": len(selected), "A": len({r["cue"] for r in selected}),
                "controls": (len({key for r in selected for key in r["phase_keys"]}) if panel == "phase"
                             else len({r["future_key"] for r in selected}) if panel == "future" else 0),
                "loss": {k: float(losses @ [r["loss"][k] for r in selected]) for k in keys},
                "directions": {
                    f"{a}>{b}": {
                        "n": len(subset),
                        "loss": {k: float(np.mean([r["loss"][k] for r in subset])) for k in keys},
                    }
                    for a, b in directions
                    for subset in [[r for r in selected if (r["a"], r["b"]) == (a, b)]]
                },
            }
        contrasts = {}
        if rows:
            for omit in (None, *by_group):
                if omit is None or len(by_group) > 1:
                    subset = [r for r in rows if r["group"] != omit]
                    w = weights(subset, ("a", "b"))
                    contrasts[omit or "none"] = {k: float(w @ [r["loss"][k] for r in subset]) for k in keys}
        else:
            summary[panel] = {"coverage": by_group, "loss": contrasts}
            continue
        most = min(Counter(r["cue"] for r in rows).items(), key=lambda item: (-item[1], item[0]))
        subset = [r for r in rows if r["cue"] != most[0]]
        w = weights(subset, ("a", "b"))
        signs = defaultdict(Counter)
        for row in rows:
            delta = row["x"] - row["prediction"]["joint"]
            gain = row["loss"]["joint"] - row["loss"]["actual"]
            signs["above" if delta > 0 else "below" if delta < 0 else "equal"].update([
                "win" if gain > 0 else "loss" if gain < 0 else "tie"])
        summary[panel] = {
            "coverage": by_group, "loss": contrasts, "signs": signs,
            "most_reused_A": {"omitted_rows": most[1], "loss": {
                k: float(w @ [r["loss"][k] for r in subset]) for k in keys
            } if subset else {}},
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("--cases", type=Path, help="write private case and loss list")
    args = parser.parse_args()
    groups, tags = load(args.buzz, args.minutes)
    stages, all_rows, cases, nominal = assemble(groups, tags)
    splits = evaluate(groups, all_rows, cases)
    report = {"excluded_and_scored": stages, "coarse": summarize(cases),
              "fine": summarize([row for row in cases if row["fine"]]),
              "training_split": splits, "post_hoc_clock_coverage": clock_coverage(groups, nominal)}
    if args.cases:
        with args.cases.open("w", encoding="utf-8") as stream:
            for row in all_rows:
                stream.write(json.dumps(row, allow_nan=False) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
