"""Replay the registered double-turn comparison on the pinned S01 release."""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import accumulate
import json
import math
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
A_DISTANCE = .02
DATES = dict(zip(("106a", "114b", "119b", "061b", "078a", "085a", "090a"),
                 ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
                  "2015-03-19", "2015-03-26", "2015-03-31")))
ALTS = {"106b": "106a", "114a": "114b", "119a": "119b",
        "078b": "078a", "078c": "078a", "090b": "090a"}
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260,
           "106a": 30655, "114b": 23390, "119b": 31620}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: str
    start: float
    gaps: tuple
    marks: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def fifth(self):
        return self.marks[4] if len(self.marks) >= 5 else math.inf


@dataclass(frozen=True)
class Issue:
    date: str
    rec: str
    row: int
    histories: tuple
    onset: float
    cutoff: float
    strict: bool
    extra: bool
    features: np.ndarray
    update: np.ndarray
    target: int | None = None
    truth: np.ndarray | None = None
    reason: str = ""
    lead: float | None = None

    @property
    def a_distance(self):
        return 4 * rms(self.update)

    @property
    def distinct(self):
        return self.a_distance >= A_DISTANCE


def input_calls(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S01 checksum mismatch")
    groups = defaultdict(list)
    invalid = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, fields in enumerate(csv.DictReader(stream), 2):
            rec = fields["REC"]
            if rec[2:6] not in DATES and rec[2:6] not in ALTS:
                continue
            try:
                start = float(fields["TsTo"])
            except ValueError:
                start = math.nan
            if not math.isfinite(start):
                invalid.add(rec)
                continue
            gaps = []
            for index in range(1, min(int(fields["nClicks"]), 29)):
                try:
                    gap = float(fields[f"ICI{index}"])
                except ValueError:
                    break
                if not math.isfinite(gap) or gap <= 0:
                    break
                gaps.append(gap)
            groups[rec].append(Call(row, rec, fields["Whale"].strip(), start,
                                    tuple(gaps), tuple(accumulate(gaps, initial=start))))
    excluded = sorted(rec for rec in invalid if rec[2:6] in DATES)
    return {rec: sorted(calls, key=lambda call: (call.start, call.row))
            for rec, calls in groups.items() if rec not in invalid}, excluded


class Clock:
    def __init__(self, calls, guard):
        self.calls = calls
        self.times = [call.start for call in calls]
        self.marks = sorted((mark, call.row) for call in calls for mark in call.marks)
        self.pulses = [time for time, _ in self.marks]
        self.guard = guard

    def contested(self, call, cutoff):
        for mark in call.marks[:5]:
            start = bisect_left(self.pulses, mark - self.guard)
            end = bisect_right(self.pulses, min(cutoff, mark + self.guard))
            if any(owner != call.row for _, owner in self.marks[start:end]):
                return True
        return False

    def tied(self, call, cutoff):
        start = bisect_left(self.times, call.start - self.guard)
        end = bisect_right(self.times, min(cutoff, call.start + self.guard))
        return any(other.row != call.row for other in self.calls[start:end])


def profile(call):
    logs = np.log(call.gaps[:4])
    tempo = logs.mean()
    return logs - tempo, tempo


def rms(vector):
    return float(np.sqrt(np.mean(np.square(vector))))


def issue_at(clock, index):
    current = clock.calls[index]
    guard = clock.guard
    onset = current.start
    decision = current.fifth
    recent = clock.calls[bisect_left(clock.times, onset - 30):index]
    old_a = [call for call in recent if call.role == "2"]
    past_b = [call for call in recent if call.role == "1"]
    if not old_a or len(past_b) < 2:
        return None, "history"
    anchors = (current, old_a[-1], past_b[-1], past_b[-2])
    first = min(anchors[1:], key=lambda call: (call.start, call.row))
    history = recent[recent.index(first):] + [current]
    if any(call.role not in {"1", "2"} for call in history):
        return None, "other_history_role"
    if any(b.start <= a.start + guard for a, b in zip(history, history[1:])):
        return None, "close_history_start"
    motif = "".join(call.role for call in history)
    if not motif.endswith(("122", "212")):
        return None, "other_motif"
    strict = motif in {"12122", "1212"}
    extra = motif.endswith("122")
    if not math.isfinite(decision):
        return None, "short_cue"
    if any(call.fifth >= onset - guard for call in anchors[1:]):
        return None, "history_prefix_unavailable"
    if index + 1 < len(clock.calls) and clock.times[index + 1] <= decision:
        return None, "start_by_issue"
    limit = RELEASE.get(current.tag, math.inf) - 30
    if any(call.fifth >= limit for call in anchors):
        return None, "release"
    if any(clock.contested(call, decision) for call in anchors):
        return None, "contested_prefix"

    a, older, b, previous = anchors
    shapes, tempos = zip(*(profile(call) for call in anchors))
    latest_a_shape, older_a_shape, recent_b_shape, older_b_shape = shapes
    b_period = b.start - previous.start
    features = np.concatenate((
        *shapes, tempos, [onset - call.start for call in anchors[1:]],
        [decision - b.start, b_period, (decision - b.start) / b_period,
         rms(latest_a_shape - older_a_shape), rms(recent_b_shape - older_b_shape),
         sum(call.start < onset for call in recent),
         sum(call.start < onset for call in old_a), sum(call.start < onset for call in past_b),
         extra],
        recent_b_shape * extra, older_b_shape * extra,
        (latest_a_shape + older_a_shape) * (.5 * extra),
    ))
    return Issue(DATES[current.tag], current.rec, current.row,
                 tuple(call.row for call in anchors[1:]), onset, decision, strict,
                 extra, features, .25 * (older_a_shape - latest_a_shape)), ""


def observe(clock, index, issue, minimum_lead):
    if index + 1 == len(clock.calls):
        return replace(issue, reason="absent")
    # Issuance already required the next start to be after the cutoff.
    # Attach its row before judging measurability, even if it is censored.
    target = clock.calls[index + 1]
    lead = target.start - issue.cutoff
    issue = replace(issue, target=target.row, lead=lead)
    if lead > 8:
        reason = "outside_horizon"
    elif lead < minimum_lead:
        reason = "early"
    elif target.role != "1":
        reason = "other_role"
    elif clock.tied(target, target.start + clock.guard):
        reason = "tied_target"
    elif not math.isfinite(target.fifth):
        reason = "short_target"
    elif target.fifth >= RELEASE.get(target.tag, math.inf) - 30:
        reason = "target_release"
    elif clock.contested(target, target.fifth):
        reason = "competing_target"
    else:
        return replace(issue, truth=profile(target)[0])
    return replace(issue, reason=reason)


def cutoff_check(clock, index, expected):
    prefix = [replace(call, marks=tuple(mark for mark in call.marks if mark <= expected.cutoff))
              for call in clock.calls if call.start <= expected.cutoff]
    reproduced, _ = issue_at(Clock(prefix, clock.guard), index)
    if (reproduced is None or reproduced.histories != expected.histories
        or reproduced.strict != expected.strict or reproduced.extra != expected.extra
        or not np.array_equal(reproduced.features, expected.features)):
        raise RuntimeError(f"Cutoff check failed for row {expected.row}")
    insertion = Call(-1, expected.rec, "1", expected.cutoff, (), (expected.cutoff,))
    injected = sorted(prefix + [insertion], key=lambda call: (call.start, call.row))
    index = next(i for i, call in enumerate(injected) if call.row == expected.row)
    if issue_at(Clock(injected, clock.guard), index)[0] is not None:
        raise RuntimeError(f"Start at issue accepted for row {expected.row}")


def opportunities(groups, guard=.002, minimum_lead=.25, audit=False):
    issues = []
    rejected = []
    for rec, calls in sorted(groups.items()):
        if rec[2:6] not in DATES:
            continue
        clock = Clock(calls, guard)
        for index, call in enumerate(calls):
            if call.role != "2":
                continue
            issued, reason = issue_at(clock, index)
            if issued is None:
                rejected.append((call.row, rec, DATES[call.tag], reason))
                continue
            if audit:
                cutoff_check(clock, index, issued)
            issues.append(observe(clock, index, issued, minimum_lead))
    return issues, rejected


def alternate_matches(groups):
    by_tag = defaultdict(list)
    matched = set()
    for calls in groups.values():
        by_tag[calls[0].tag].extend(call for call in calls if len(call.gaps) >= 4)
    for alternate, primary in ALTS.items():
        comparison = by_tag[alternate]
        if not comparison:
            continue
        gaps = np.array([call.gaps[:4] for call in comparison])
        for call in by_tag[primary]:
            if np.any(np.max(np.abs(gaps - call.gaps[:4]), axis=1) <= .002):
                matched.add(call.row)
    return matched


def fit_and_predict(training, testing):
    x = np.array([issue.features for issue in training])
    y = np.array([issue.truth for issue in training])
    count = Counter(issue.date for issue in training)
    weights = np.array([1 / (len(count) * count[issue.date]) for issue in training])
    mean = weights @ x
    centered = x - mean
    scale = np.sqrt(weights @ (centered ** 2))
    constant = np.ptp(x, axis=0) == 0
    scale[constant] = 1
    centered[:, constant] = 0
    x = centered / scale
    design = np.column_stack((np.ones(len(x)), x))
    penalizer = np.diag(np.r_[0., np.full(x.shape[1], .2)])
    coefficient = np.linalg.solve(design.T @ (weights[:, None] * design) + penalizer,
                                  design.T @ (weights[:, None] * y))
    check = (np.array([issue.features for issue in testing]) - mean) / scale
    check[:, constant] = 0
    return np.column_stack((np.ones(len(check)), check)) @ coefficient


def cross_validate(issues):
    groups = defaultdict(list)
    for issue in issues:
        if issue.truth is not None:
            groups[issue.date].append(issue)
    predictions = {}
    for date, testing in sorted(groups.items()):
        training = [issue for key, cohort in groups.items() if key != date for issue in cohort]
        if training:
            predictions.update(zip((issue.row for issue in testing),
                                   fit_and_predict(training, testing)))
    return predictions


def loss(truth, prediction):
    return float(np.mean((truth - prediction) ** 2))


def summarize(rows, interval=False):
    dates = defaultdict(list)
    for issue, values in rows:
        dates[issue.date].append(values)
    by_date = {date: {"n": len(errors), "loss": np.mean(errors, axis=0).tolist()}
               for date, errors in sorted(dates.items())}
    if not by_date:
        return {"n": 0, "dates": {}, "loss": None}
    matrix = np.array([value["loss"] for value in by_date.values()])
    result = {"n": sum(len(x) for x in dates.values()), "dates": by_date,
              "loss": matrix.mean(axis=0).tolist()}
    if interval:
        gains = matrix[:, 0] - matrix[:, 1]
        sample = np.random.default_rng(44).choice(gains, (10000, len(gains)))
        result["interval"] = np.quantile(sample.mean(axis=1), [.025, .975]).tolist()
    return result


def rotation_scores(issues, predictions, include_boundary=True):
    groups = defaultdict(list)
    for issue in issues:
        if issue.extra and (issue.a_distance > A_DISTANCE
                            or (include_boundary and issue.a_distance == A_DISTANCE)):
            groups[issue.rec].append(issue)
    shifted, by_rec = [], {}
    for rec, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        rows.sort(key=lambda issue: (issue.onset, issue.row))
        by_rec[rec] = {"scored": sum(issue.row in predictions for issue in rows),
                       "censored": sum(issue.truth is None for issue in rows)}
        for i, issue in enumerate(rows):
            if issue.row not in predictions:
                continue
            base = predictions[issue.row]
            controls = (issue.update, rows[i - 1].update, rows[(i + 1) % len(rows)].update)
            errors = [loss(issue.truth, base + shift) for shift in controls]
            shifted.append((issue, errors))
    return {**summarize(shifted), "by_rec": by_rec}, shifted


def panel_scores(issues, predictions):
    main, ordinary, all_rows = [], [], []
    details = {}
    for issue in issues:
        if issue.row not in predictions:
            continue
        base = predictions[issue.row]
        earlier = base + issue.update
        latest = base - issue.update
        pair = [loss(issue.truth, prediction) for prediction in (base, earlier, latest)]
        all_rows.append((issue, pair if issue.extra else [pair[0]] * 3))
        if issue.distinct:
            (main if issue.extra else ordinary).append((issue, pair))
        details[issue.row] = {"truth": issue.truth.tolist(), "base": base.tolist(),
                              "update": issue.update.tolist(), "loss": pair}

    rotated, shifted = rotation_scores(issues, predictions)
    for issue, errors in shifted:
        details[issue.row]["rotation"] = errors
    return {"all": summarize(all_rows), "main": summarize(main, True),
            "ordinary": summarize(ordinary), "rotated": rotated}, details


def run_panel(issues, audit=False):
    predictions = cross_validate(issues)
    results, details = panel_scores(issues, predictions)
    coverage = Counter((i.date, "extra" if i.extra else "ordinary",
                        i.reason or "scored") for i in issues)
    results["coverage"] = [(*key, value) for key, value in sorted(coverage.items())]
    main = results["main"]
    if audit:
        boundary = [issue for issue in issues if issue.extra and issue.a_distance == A_DISTANCE]
        results["boundary"] = {"scored": sum(issue.row in predictions for issue in boundary),
                               "censored": sum(issue.truth is None for issue in boundary)}
        results["rotated_above"], _ = rotation_scores(issues, predictions, include_boundary=False)
        omissions = {}
        dates = sorted(main["dates"])
        for removal in [*(tuple([date]) for date in dates), ("2015-03-19", "2015-03-26")]:
            remaining = [issue for issue in issues if issue.date not in removal]
            report, _ = panel_scores(remaining, cross_validate(remaining))
            omissions[" + ".join(removal)] = report["main"]["loss"]
        results["omissions"] = omissions
        if dates:
            results["largest"] = max(dates, key=lambda day: main["dates"][day]["n"])
        rotated = results["rotated"]
        supported = main["n"] >= 20 and len(dates) >= 4 and (
            rotated["n"] >= 10 and len(rotated["dates"]) >= 3)
        if not supported:
            verdict = "insufficient support"
        else:
            common, earlier, mirror = main["loss"]
            rotation = rotated["loss"]
            if earlier >= common:
                verdict = "retire fixed update"
            elif (earlier <= .98 * common and earlier <= .98 * mirror
                  and rotation[0] < min(rotation[1:])
                  and all(row is not None and row[1] < row[0] for row in omissions.values())):
                verdict = "exploratory candidate"
            else:
                verdict = "inconclusive"
        results["verdict"] = verdict
    return results, details


def evaluate(groups):
    primary, rejects = opportunities(groups, audit=True)
    tight, _ = opportunities(groups, guard=.004)
    positive_lead, _ = opportunities(groups, minimum_lead=.5)
    matches = alternate_matches(groups)
    cross_view = [issue if not matches.intersection((issue.row, *issue.histories, issue.target))
                  else replace(issue, truth=None, reason="cross_view")
                  for issue in primary]
    report, details = {}, {}
    for name, issues in (("primary", primary), ("4ms", tight),
                         ("500ms", positive_lead), ("cross_view", cross_view)):
        report[name] = {}
        for panel in ("strict", "wider"):
            members = [issue for issue in issues if panel == "wider" or issue.strict]
            scores, cases = run_panel(members, audit=name == "primary")
            report[name][panel] = scores
            if name == "primary":
                details[panel] = cases
    case_rows = [{"row": i.row, "date": i.date, "rec": i.rec, "histories": i.histories,
                  "target": i.target, "reason": i.reason, "strict": i.strict, "extra": i.extra,
                  "distinct": i.distinct, "lead": i.lead,
                  "forecasts": {panel: rows[i.row] for panel, rows in details.items()
                                if i.row in rows}} for i in primary]
    return report, {"issues": case_rows, "rejected": rejects}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    groups, invalid = input_calls(args.input)
    report, cases = evaluate(groups)
    report["invalid_recordings"] = len(invalid)
    cases["invalid_recordings"] = invalid
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
