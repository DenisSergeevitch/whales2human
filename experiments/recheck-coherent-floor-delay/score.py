"""Calibrate the corrected T-255 score on coherent annotated timelines."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


S = 1_000_000
HORIZON = 10 * S
HISTORY = 30 * S
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
EXCLUDED = ("sw061b002", "sw061b003", "sw061b004", "sw100b003")
WORLDS = 64


@dataclass(frozen=True)
class Mark:
    line: int
    role: str
    count: int
    start: int
    duration: int | None

    @property
    def end(self):
        return self.start + self.duration

    @property
    def click_class(self):
        return sum(self.count > cap for cap in (3, 4, 5, 9))


@dataclass(frozen=True)
class Decision:
    y: int
    own: int
    base: tuple
    replies: tuple


@dataclass(frozen=True)
class Anchor:
    cue: Mark
    response: Mark
    since_response_role: int
    other_count: int


@dataclass(frozen=True)
class Placement:
    anchor: Anchor
    shift: int

    @property
    def hull(self):
        response = self.anchor.response
        return response.start, response.end + self.shift

    @property
    def protected(self):
        cue = self.anchor.cue
        return cue.start - HISTORY, cue.end + HORIZON


@dataclass(frozen=True)
class Pair:
    scope: tuple
    target: Placement
    match: Placement

    @property
    def lines(self):
        return tuple(placement.anchor.cue.line for placement in (self.target, self.match))


def micros(value):
    return int(round(Decimal(value) * S))


def read_source(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S01 CSV")
    recordings = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            if rec in EXCLUDED:
                counts["excluded composite marks"] += 1
                continue
            count = int(row["nClicks"])
            gaps = [Decimal(row[f"ICI{k}"]) for k in range(1, count)]
            valid = count >= 2 and all(g.is_finite() and 0 < g <= 1 for g in gaps)
            duration = sum(int(round(g * S)) for g in gaps) if valid else None
            recordings[rec].append(Mark(line, row["Whale"].strip(), count,
                                        micros(row["TsTo"]), duration))
    excerpts = {}
    for rec, marks in sorted(recordings.items()):
        segments = [[]]
        for mark in sorted(marks, key=lambda mark: (mark.start, mark.line)):
            if segments[-1] and mark.start - segments[-1][-1].start > HISTORY:
                segments.append([])
            segments[-1].append(mark)
        counts["scoped excerpts"] += len(segments)
        for serial, segment in enumerate(segments):
            bad_roles = any(not mark.role for mark in segment)
            bad_duration = any(mark.duration is None for mark in segment)
            tied = len({mark.start for mark in segment}) != len(segment)
            if bad_roles or bad_duration or tied:
                counts["omitted scoped excerpts"] += 1
                counts["missing role excerpts"] += bad_roles
                counts["unusable duration excerpts"] += bad_duration
                counts["tied onset excerpts"] += tied
                continue
            excerpts[rec, serial] = tuple(segment)
    return excerpts, counts


def scan(marks, counts=None):
    # Keep original scope boundaries. These endpoints cannot be moved.
    starts = [mark.start for mark in marks]
    first, last = starts[0], starts[-1]
    records = {}
    for cue in marks:
        if cue.count < 3 or cue.duration == 0:
            if counts is not None:
                counts["short cue"] += 1
            continue
        if cue.start - HISTORY < first or cue.end + HORIZON > last:
            if counts is not None:
                counts["insufficient marked span"] += 1
            continue
        decision_index = bisect_right(starts, cue.end)
        if any(
            other.role != cue.role and (other.start >= cue.start or other.end > cue.end)
            for other in marks[:decision_index]
        ):
            if counts is not None:
                counts["other role overlaps cue"] += 1
            continue
        prior_index = bisect_left(starts, cue.start)
        prior = marks[:prior_index]
        earlier_other = tuple(other.start for other in prior if other.role != cue.role)
        age = min(60 * S, cue.end - first)
        since = min(60 * S, cue.end - earlier_other[-1]) if earlier_other else age
        other_count = sum(start >= cue.end - HISTORY for start in earlier_other)
        own = sum(other.role == cue.role and other.start >= cue.start - HISTORY for other in prior)
        replies = tuple(
            other for other in marks[decision_index:bisect_right(starts, cue.end + HORIZON)]
            if other.role != cue.role
        )
        base = (math.log1p(since / S), other_count, int(bool(earlier_other)),
                math.log1p(age / S), math.log(cue.duration / S),
                *(int(cue.click_class == index) for index in range(5)))
        records[cue.line] = Decision(int(not replies), own, base, replies)
    return records


def intersects(first, second):
    return first[0] <= second[1] and second[0] <= first[1]


def placement_failure(marks, placement):
    response = placement.anchor.response
    new_start, new_end = response.start + placement.shift, response.end + placement.shift
    if response.line in (marks[0].line, marks[-1].line) or (
        new_start <= marks[0].start or new_end >= marks[-1].start
    ):
        return "shift reaches excerpt edge"
    for mark in marks:
        if mark.line == response.line:
            continue
        if abs(mark.start - response.start) <= S // 4 or abs(mark.start - new_start) <= S // 4:
            return "shift close to another start"
        if mark.role == response.role:
            if mark.start < response.start and mark.end >= new_start:
                return "shift touches same role predecessor"
            if mark.start > response.start and mark.start <= new_end:
                return "shift touches or passes same role successor"
        elif intersects((response.start, response.end), (mark.start, mark.end)) or intersects(
            (new_start, new_end), (mark.start, mark.end)
        ):
            return "shift overlaps other role"
    if response.start <= marks[0].start or response.end >= marks[-1].start:
        return "original response reaches excerpt edge"
    return None


def candidates(excerpts, original, counts):
    pairs = []
    for scope, marks in excerpts.items():
        high, low = [], []
        for cue in marks:
            decision = original[scope].get(cue.line)
            if decision is None or len(decision.replies) != 1:
                continue
            response = decision.replies[0]
            if not 2 * S <= response.start - cue.end <= 9_500_000:
                continue
            prior = [m.start for m in marks if m.role == response.role and m.start < cue.start]
            if not prior:
                counts["anchor lacks earlier B onset"] += 1
                continue
            anchor = Anchor(cue, response, cue.end - prior[-1], decision.base[1])
            group = high if decision.own >= 2 else low
            group.append(anchor)
            counts[scope[0][:6], "target anchors" if decision.own >= 2 else "match anchors"] += 1
        for target in high:
            shift = target.cue.end + 10_500_000 - target.response.start
            plant = Placement(target, shift)
            failure = placement_failure(marks, plant)
            if failure:
                counts["target " + failure] += 1
                continue
            options = 0
            for match in low:
                if target.response.line == match.response.line or (
                    target.cue.role != match.cue.role or target.response.role != match.response.role
                    or target.cue.click_class != match.cue.click_class
                    or abs(target.cue.start - match.cue.start) > 60 * S
                    or abs(target.since_response_role - match.since_response_role) > 2 * S
                    or abs(target.other_count - match.other_count) > 2
                ):
                    continue
                offset = match.response.start + shift - match.cue.end
                if not 10_250_000 <= offset <= 12 * S:
                    counts["match destination outside window"] += 1
                    continue
                control = Placement(match, shift)
                failure = placement_failure(marks, control)
                if failure:
                    counts["match " + failure] += 1
                    continue
                options += 1
                pairs.append(Pair(scope, plant, control))
                counts[scope[0][:6], "pairs"] += 1
            if not options:
                counts["target with no qualifying match"] += 1
    return sorted(pairs, key=lambda pair: pair.lines)


def placements(pair):
    return pair.target, pair.match


def conflict(first, second):
    if first.scope != second.scope:
        return False
    first_rows = {row.line for p in placements(first) for row in (p.anchor.cue, p.anchor.response)}
    second_rows = {row.line for p in placements(second) for row in (p.anchor.cue, p.anchor.response)}
    if first_rows & second_rows:
        return True
    return any(
        intersects(a.hull, b.hull) or intersects(a.hull, b.protected) or intersects(a.protected, b.hull)
        for a in placements(first) for b in placements(second)
    )


def schedules(pairs):
    rng = random.Random(272025)
    for _ in range(WORLDS):
        shuffled = pairs.copy()
        rng.shuffle(shuffled)
        selected = []
        per_date = Counter()
        for pair in shuffled:
            date = pair.scope[0][:6]
            if per_date[date] < 4 and all(not conflict(pair, other) for other in selected):
                selected.append(pair)
                per_date[date] += 1
        yield selected, tuple(rng.getrandbits(1) for _ in selected)


def build_world(excerpts, selected):
    changes = defaultdict(dict)
    for scope, placement in selected:
        response = placement.anchor.response
        changes[scope][response.line] = placement.shift
    modified = dict(excerpts)
    for scope, edits in changes.items():
        new_marks = [
            replace(m, start=m.start + edits[m.line]) if m.line in edits else m
            for m in excerpts[scope]
        ]
        modified[scope] = tuple(sorted(new_marks, key=lambda mark: (mark.start, mark.line)))
    return modified


def rearrange(excerpts, original, selected):
    modified = build_world(excerpts, selected)
    current = dict(original)
    changes = Counter()
    flips = Counter()
    date_changes = Counter()
    per_case_occurrence = Counter()
    for scope, placement in selected:
        cue, response = placement.anchor.cue, placement.anchor.response
        # Check the placement against all other marks in the modified clock.
        other_marks = [m for m in modified[scope] if m.line != response.line]
        failure = placement_failure(other_marks, placement)
        if failure:
            return None, failure, {}, {}, {}
        current[scope] = scan(modified[scope])
        before = original[scope][cue.line]
        after = current[scope].get(cue.line)
        if after is None or before.y != 0 or after.y != 1 or before.own != after.own:
            return None, "intended cue or outcome changed unexpectedly", {}, {}, {}
        if before.base != after.base:
            return None, "intended cue history changed unexpectedly", {}, {}, {}
    for scope, new_records in current.items():
        earlier = original[scope]
        for line in earlier.keys() | new_records.keys():
            before, after = earlier.get(line), new_records.get(line)
            if before is None or after is None:
                changes["eligibility entry" if before is None else "eligibility exit"] += 1
            else:
                if (before.own, before.base) != (after.own, after.base):
                    changes["changed history"] += 1
                if before.y != after.y:
                    flips[f"{before.y}->{after.y}"] += 1
                    date_changes[scope[0][:6]] += 1
    for scope, placement in selected:
        _, before, after = placement.anchor.response, original[scope], current[scope]
        single = scan(build_world({scope: excerpts[scope]}, [(scope, placement)])[scope])
        affected = sum(
            before[line].y != single[line].y for line in before.keys() & single.keys()
        )
        per_case_occurrence[affected] += 1
    return current, None, changes | flips, date_changes, per_case_occurrence


def logistic(x, y):
    if len(x) == 0 or len(set(y)) != 2:
        raise ValueError("training fold lacks both outcomes")
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(x)), (x - mean) / scale))
    penalty = np.eye(design.shape[1])
    penalty[0, 0] = 0
    weights = np.zeros(design.shape[1])

    def sigmoid(z):
        return np.exp(-np.logaddexp(0, -z))

    for _ in range(60):
        p = sigmoid(design @ weights)
        curvature = design.T @ (design * (p * (1 - p))[:, None]) + penalty
        step = np.linalg.solve(curvature, design.T @ (y - p) - penalty @ weights)
        weights += step
        if np.max(np.abs(step)) < 1e-10:
            break
    if not np.isfinite(weights).all():
        raise ValueError("nonfinite regression coefficients")

    def predict(test):
        return sigmoid(weights[0] + ((test - mean) / scale) @ weights[1:])

    return predict, weights[-1]


def assess(records, excluded=()):
    rows = [(scope[0][:6], d) for scope, decisions in records.items()
            for d in decisions.values() if scope[0][:6] not in excluded]
    if len({tag for tag, _ in rows}) < 2:
        raise ValueError("fewer than two dates with scoreable cues")
    tags = np.array([tag for tag, _ in rows])
    responses = np.array([d.y for _, d in rows])
    features = np.array([(*d.base, d.own) for _, d in rows])
    gains = {}
    for tag in sorted(set(tags)):
        testing = tags == tag
        x, y = features[~testing], responses[~testing]
        base, _ = logistic(x[:, :-1], y)
        full, _ = logistic(x, y)
        test, observed = features[testing], responses[testing]
        gains[str(tag)] = float(np.mean((observed - base(test[:, :-1]))**2 -
                                       (observed - full(test))**2))
    return {"gain": float(np.mean(list(gains.values()))), "date_gains": gains,
            "slope": float(logistic(features, responses)[1]),
            "cue_sd": float(features[:, -1].std())}


def statistics(values):
    return [float(v) for v in np.percentile(values, [2.5, 50, 97.5])] if values else None


def summarize_worlds(worlds, baseline, excluded):
    pairs = []
    for plant, sham in worlds:
        try:
            pairs.append((assess(plant, excluded), assess(sham, excluded)))
        except (ValueError, np.linalg.LinAlgError):
            continue
    return {
        "fits": len(pairs),
        "plant_gain": statistics([p["gain"] for p, s in pairs]),
        "sham_gain": statistics([s["gain"] for p, s in pairs]),
        "gain_difference": statistics([p["gain"] - s["gain"] for p, s in pairs]),
        "slope_difference": statistics([p["slope"] - s["slope"] for p, s in pairs]),
        "plant_slope": statistics([p["slope"] for p, s in pairs]),
        "sham_slope": statistics([s["slope"] for p, s in pairs]),
        "plant_cue_sd": statistics([p["cue_sd"] for p, s in pairs]),
        "sham_cue_sd": statistics([s["cue_sd"] for p, s in pairs]),
        "better_gain": sum(p["gain"] > s["gain"] for p, s in pairs),
        "better_slope": sum(p["slope"] > s["slope"] for p, s in pairs),
        "all_continuous": sum(p["gain"] > max(s["gain"], baseline["gain"])
                              and p["slope"] > max(s["slope"], 0) for p, s in pairs),
    }


def run(path):
    excerpts, counts = read_source(path)
    original = {scope: scan(marks, counts) for scope, marks in excerpts.items()}
    pairs = candidates(excerpts, original, counts)
    valid_worlds = []
    controls_by_date, plants_by_date = Counter(), Counter()
    plant_changes, sham_changes = Counter(), Counter()
    shifts, dose, sizes, date_sizes = [], [], [], []
    plant_flips, sham_flips = Counter(), Counter()
    plant_affected, sham_affected = Counter(), Counter()
    manifests = set()
    original_count = sum(len(d) for d in original.values())
    for pairs_for_world, assignments in schedules(pairs):
        # Verify each arm for each pair before applying the joint edit.
        target, control = [], []
        for pair, coin in zip(pairs_for_world, assignments):
            plant = (pair.scope, pair.target)
            sham = (pair.scope, placements(pair)[coin])
            failures = [rearrange(excerpts, original, [edit])[1] for edit in (plant, sham)]
            if any(failures):
                counts["failed individual placement"] += 1
                for failure in failures:
                    if failure:
                        counts[failure] += 1
                continue
            target.append(plant)
            control.append(sham)
        planted, failure, pchanges, pdate, paffected = rearrange(excerpts, original, target)
        sham, other_failure, schanges, sdate, saffected = rearrange(excerpts, original, control)
        if failure or other_failure:
            counts["invalid joint world"] += 1
            counts[failure or other_failure] += 1
            continue
        valid_worlds.append((planted, sham))
        sizes.append(len(target))
        date_sizes.append(len({scope[0][:6] for scope, _ in target}))
        dose.append(len(target) / original_count if original_count else 0)
        manifests.add(tuple(tuple(sorted((p.anchor.response.line, p.shift) for _, p in arm))
                            for arm in (target, control)))
        plants_by_date.update(scope[0][:6] for scope, _ in target)
        controls_by_date.update(scope[0][:6] for scope, _ in control)
        shifts.extend(p.shift / S for _, p in target)
        plant_changes.update(pchanges)
        sham_changes.update(schanges)
        plant_flips.update(pdate)
        sham_flips.update(sdate)
        plant_affected.update(paffected)
        sham_affected.update(saffected)
    coverage = (bool(sizes) and min(sizes) >= 12 and min(date_sizes) >= 4
                and len(manifests) >= 52)
    # The frozen gate decides sensitivity. Report descriptive scores even at
    # smaller doses so the observed comparator remains visible.
    omissions = [(), *((tag,) for tag in TAGS), ("sw078a", "sw085a")]
    fits = {}
    for omitted in omissions:
        try:
            baseline = assess(original, omitted)
        except (ValueError, np.linalg.LinAlgError) as exc:
            fits["/".join(omitted) or "all"] = {"original_fit_error": str(exc)}
            continue
        fits["/".join(omitted) or "all"] = {
            "original": baseline,
            **summarize_worlds(valid_worlds, baseline, omitted),
        }
    passed = fits["all"].get("all_continuous", 0) >= 52 and fits["all"].get("fits", 0) >= 52
    return {
        "verdict": "coverage gap" if not coverage else "detected" if passed else "not separated",
        "exclusions": {key: value for key, value in counts.items() if isinstance(key, str)},
        "dates": {
            tag: {
                "eligible": sum(len(d) for scope, d in original.items() if scope[0][:6] == tag),
                "target_anchors": counts[tag, "target anchors"],
                "match_anchors": counts[tag, "match anchors"],
                "candidate_pairs": counts[tag, "pairs"],
                "target_moves": plants_by_date[tag],
                "control_moves": controls_by_date[tag],
                "plant_outcome_flips": plant_flips[tag],
                "sham_outcome_flips": sham_flips[tag],
            } for tag in TAGS
        },
        "pairs": len(pairs), "valid_worlds": len(valid_worlds), "distinct_manifests": len(manifests),
        "moves_per_world_range": [min(sizes), max(sizes)] if sizes else None,
        "dates_per_world_range": [min(date_sizes), max(date_sizes)] if date_sizes else None,
        "dose": statistics(dose), "shift_seconds": statistics(shifts),
        "plant_changes": dict(plant_changes), "sham_changes": dict(sham_changes),
        "max_windows_per_plant": max(plant_affected, default=0),
        "max_windows_per_sham": max(sham_affected, default=0), "scores": fits,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.dialogues), indent=2, sort_keys=True))
