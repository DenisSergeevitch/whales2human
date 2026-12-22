"""T-1553. Forecast a change in vertical speed on a second tag. See plan.md."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path
from statistics import mean

import numpy as np


DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# Seconds from midnight, including the next morning. See #119 and #236.
ORIGINS = {"sw05_199a": 39947, "sw05_199b": 45795, "sw05_199c": 53832,
           "sw17_182a": 60953, "sw17_182b": 62236,
           "sw17_186a": 61431, "sw17_186b": 83338}
WINDOWS = {"199": (53832, 94395), "182": (62236, 108052), "186": (83333, 128792)}


@dataclass(frozen=True)
class Bin:
    start: int
    depth: float
    rate: float
    fine: bool


@dataclass(frozen=True)
class Mark:
    key: str
    tag: str
    start: int
    end: int
    bins: tuple


def number(value):
    return math.nan if value in ("", "NA") else float(value)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the original S101B Data Sheet 1 ZIP")

    def rows(table):
        with archive.open(f"IsojunnoMiller_2018_{table}.csv") as stream:
            for row in csv.DictReader(io.TextIOWrapper(stream, newline="")):
                tag = row["ind"]
                if tag in ORIGINS:
                    start = 1000 * ORIGINS[tag] + round(1000 * float(row["sfromtot"]))
                    yield tag, start, round(1000 * float(row["duration"])), row

    bins = defaultdict(dict)
    groups = defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        for tag, start, width, row in rows("ltab"):
            if width == 500:
                if start in bins[tag]:
                    raise ValueError(f"Duplicate full bin on {tag} at {start}")
                bins[tag][start] = Bin(start, number(row["depth"]), number(row["clickrate"]),
                                       row["filtBool1"] == "TRUE")
        times = {tag: sorted(series) for tag, series in bins.items()}
        for tag, start, width, row in rows("btab"):
            index = bisect_left(times[tag], start)
            prefix = []
            for time in times[tag][index:index + 9]:
                if time + 500 > start + width or (not prefix and time >= start + 500):
                    break
                if prefix and time != prefix[-1].start + 500:
                    break
                prefix.append(bins[tag][time])
            groups[tag[5:8]].append(Mark(row[""], tag, start, start + width, tuple(prefix)))
    for marks in groups.values():
        marks.sort(key=lambda mark: (mark.start, mark.key))
        for tag in {mark.tag for mark in marks}:
            if any(first.end > second.start for first, second in pairwise(
                    mark for mark in marks if mark.tag == tag)):
                raise ValueError(f"Overlapping marks on {tag}")
    return groups


def roughness(rates):
    center = mean(rates)
    spread = sum((rate - center)**2 for rate in rates)
    if not spread:
        return 0.0
    return sum((right - left)**2 for left, right in pairwise(rates)) / (2 * spread)


def usable(bins, count):
    return len(bins) >= count and all(
        math.isfinite(item.depth) and math.isfinite(item.rate) and item.rate >= 0
        for item in bins[:count])


@dataclass(frozen=True)
class Decision:
    sender: str
    recipient: str
    own: tuple
    context: tuple
    cue: float
    fine: bool
    lead: float


def decide(marks, recipient, window, shift):
    """Use B's onset and completed prefix. Shift only the other tags, in ms."""
    lower, upper = window
    history = recipient.bins[:5]
    if not lower <= recipient.start <= upper:
        return "outside"
    if not usable(history, 5) or history[4].start + 500 > upper:
        return "short_B"
    candidates = [mark for mark in marks if mark.tag != recipient.tag
                  and lower <= mark.start + shift
                  and 90000 <= recipient.start - mark.start - shift <= 600000]
    if not candidates:
        return "no_A"
    sender = candidates[-1]
    if len(candidates) > 1 and candidates[-2].start == sender.start:
        return "tie"
    if not usable(sender.bins, 8):
        return "short_A"

    earlier = sender.bins[:8]
    first_speed = history[2].depth - history[0].depth
    last_speed = history[4].depth - history[2].depth
    rates = [item.rate for item in history]
    own = (history[4].depth, first_speed, last_speed, abs(last_speed - first_speed),
           abs(first_speed + last_speed), *rates, roughness(rates))
    other_rates = [item.rate for item in earlier]
    context = ((recipient.start - sender.start - shift) / 1000, earlier[-1].depth,
               (earlier[-1].depth - earlier[0].depth) / 3.5,
               abs(earlier[-1].depth - history[4].depth), *sorted(other_rates))
    return Decision(sender.key, recipient.key, own, context, roughness(other_rates),
                    all(item.fine for item in earlier + history),
                    (recipient.start - earlier[-1].start - 500 - shift) / 1000)


def check_prefix(marks, recipient, window, shift, decision):
    """Censor all views at issue, even when the decision was to abstain."""
    prefix = recipient.bins[:5]
    if len(prefix) < 5:
        return
    issue = prefix[-1].start + 500
    visible = []
    for mark in marks:
        cutoff = issue if mark.tag == recipient.tag else issue - shift
        if mark.start <= cutoff:
            visible.append(replace(mark, end=min(mark.end, cutoff),
                                   bins=tuple(item for item in mark.bins if item.start + 500 <= cutoff)))
    truncated = replace(recipient, end=issue, bins=prefix)
    if decision != decide(visible, truncated, window, shift):
        raise ValueError(f"Future data changed the decision at {recipient.key}")


def select(marks, group, shift, details):
    window = tuple(time * 1000 for time in WINDOWS[group])
    counts = Counter()
    cases = []
    for recipient in marks:
        decision = decide(marks, recipient, window, shift)
        if not shift:
            check_prefix(marks, recipient, window, shift, decision)
        if isinstance(decision, str):
            counts[decision] += 1
            if details:
                print("skip", recipient.key, decision)
            continue
        side = "high" if decision.cue >= 1 else "low"
        counts["issued_" + side] += 1
        future = recipient.bins[5:9]
        if (len(future) != 4 or future[-1].start + 500 > window[1]
                or not all(math.isfinite(item.depth) for item in future)):
            counts["lost_" + side] += 1
            change = None
        else:
            change = abs(future[-1].depth - 2 * recipient.bins[4].depth + recipient.bins[0].depth) / 2
        cases.append((decision, change))
    print("selection", shift, group, "marks", len(marks), dict(counts),
          "scored", sum(target is not None for _, target in cases))
    return cases


def ridge(training, test, include_context):
    def features(cases):
        return np.array([case.own + (case.context if include_context else ())
                         for case, _ in cases])

    matrix = features(training)
    center, scale = matrix.mean(axis=0), matrix.std(axis=0)
    varying = np.ptp(matrix, axis=0) > 0

    def standardized(values):
        return (values - center)[:, varying] / scale[varying]

    design = standardized(matrix)
    targets = np.array([target for _, target in training])
    slopes = np.linalg.solve(design.T @ design + 20 * np.eye(design.shape[1]),
                             design.T @ (targets - targets.mean()))
    return np.maximum(0, targets.mean() + standardized(features(test)) @ slopes)


def forecasts(training, test, marks, details, check_missing=False):
    own = ridge(training, test, False)
    context = ridge(training, test, True)
    center = mean(case.cue for case, _ in training)
    lookup = {mark.key: mark for mark in marks}
    # Across nonzero cyclic shifts each other distinct cue appears once.
    cues = defaultdict(dict)
    for case, target in test:
        if target is not None:
            cues[lookup[case.sender].tag][case.sender] = case.cue
    results = []
    margins = []
    counts = Counter()
    prior = defaultdict(list)
    if details:
        print("B A target own context adjusted Q context_SE adjusted_SE lead_s fine")
    for (case, target), baseline, reference in zip(test, own, context, strict=True):
        sender = lookup[case.sender]
        direction = reference * (case.cue - center)
        adjusted = reference + 0.25 * direction
        side = "up" if adjusted > reference else "down" if adjusted < reference else "flat"
        counts["issued_" + side] += 1
        if check_missing:
            # Maximize the 2% margin for each unobserved outcome. No imputation in scoring.
            value = target if target is not None else max(0, (adjusted - 0.98 * reference) / 0.02)
            margins.append((case, 0.98 * (reference - value)**2 - (adjusted - value)**2))
        if target is None:
            counts["lost_" + side] += 1
            if details:
                print("lost", case.recipient, case.sender, side, reference, adjusted)
            continue
        prior[side].append(case.own[3])
        alternatives = [cue for key, cue in cues[sender.tag].items() if key != sender.key]
        rotated = mean((reference * (1 + 0.25 * (cue - center)) - target)**2
                       for cue in (alternatives or [case.cue]))
        errors = [(value - target)**2 for value in (0, case.own[3], baseline, reference, adjusted)]
        # Gain for coefficient k is k * linear - k**2 * quadratic.
        linear = 2 * (target - reference) * direction
        results.append((case, [*errors, rotated, linear, direction**2]))
        if details:
            print(case.recipient, case.sender, *(f"{value:.12f}" for value in
                  (target, baseline, reference, adjusted, case.cue, *errors[3:], case.lead)),
                  int(case.fine))
    if check_missing:
        print("training_mean_Q", center, dict(counts), "mean_prior_by_update",
              {side: mean(values) for side, values in prior.items()})
        print("max_2pct_margin", average(margins))
    return results


def average(results):
    by_tag = defaultdict(list)
    for case, values in results:
        by_tag[case.recipient.rsplit("_", 1)[0]].append(values)
    return np.mean([np.mean(rows, axis=0) for rows in by_tag.values()], axis=0)


def report(label, values):
    linear, quadratic = values[-2:]
    best = np.clip(linear / (2 * quadratic), 0, 0.5) if quadratic else 0
    print(label, *(f"{value:.9f}" for value in values[:6]),
          "gain_pct", round(100 * (1 - values[4] / values[3]), 4),
          "best_k", round(best, 6), "max_gain_pct",
          round(100 * max(0, best * (linear - best * quadratic)) / values[3], 4))


def audit(results, marks, group):
    distinct = {case.sender for case, _ in results}
    recipients = {case.recipient for case, _ in results}
    lookup = {mark.key: mark for mark in marks}
    detections = sum(item.rate / 2 for key in distinct for item in lookup[key].bins[:8])
    print("distinct_A_bins", 8 * len(distinct), "A_detections", detections,
          "marks_in_both_roles", len(distinct & recipients),
          "wins", sum(values[4] < values[3] for _, values in results))
    gains = []
    for key in distinct:
        losses = average([row for row in results if row[0].sender != key])
        gains.append(losses[3] - losses[4])
    print("unique_A", len(distinct), "drop_A_gain", min(gains), max(gains))
    for tag in sorted({mark.tag for mark in marks}):
        subset = [row for row in results if row[0].recipient.startswith(tag)]
        if subset:
            report(tag, average(subset))
            print("cases", len(subset), "wins", sum(row[1][4] < row[1][3] for row in subset),
                  "ties", sum(row[1][4] == row[1][3] for row in subset))
    first = {}
    for row in results:
        first.setdefault(row[0].sender, row)
    report("first_use", average(first.values()))
    for label, subset in [("fine", [row for row in results if row[0].fine]),
                          ("low", [row for row in results if row[0].cue < 1]),
                          ("high", [row for row in results if row[0].cue >= 1])]:
        if subset:
            print(label, len(subset), "mean_prior", mean(case.own[3] for case, _ in subset))
            report(label, average(subset))
    close = [(left, right) for index, left in enumerate(marks) for right in marks[:index]
             if left.tag != right.tag and abs(left.start - right.start) <= 1000]
    print("min_lead", min(case.lead for case, _ in results), "near_onsets", len(close),
          "both_edges_near", sum(abs(left.end - right.end) <= 1000 for left, right in close))
    disputed = {mark.key for pair in close for mark in pair}
    lower, upper = WINDOWS[group]
    screened = [row for row in results
                if row[0].sender not in disputed and row[0].recipient not in disputed]
    interior = [row for row in results if lookup[row[0].sender].start >= 1000 * (lower + 300)
                and lookup[row[0].recipient].bins[8].start + 500 <= 1000 * (upper - 300)]
    report(f"separate_{len(screened)}", average(screened))
    report(f"interior_{len(interior)}", average(interior))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--rows", action="store_true")
    options = parser.parse_args()
    groups = read(options.archive)
    nominal = {}
    for shift in (0, -15000, 15000):
        details = options.rows and not shift
        samples = {group: select(groups[group], group, shift, details) for group in WINDOWS}
        scores = {}
        print("group zero repeat own context adjusted rotated")
        for group, test in samples.items():
            training = [row for other, rows in samples.items() if group != other
                        for row in rows if row[1] is not None]
            results = forecasts(training, test, groups[group], details, check_missing=not shift)
            scores[group] = average(results)
            report(group, scores[group])
            keys = {(case.recipient, case.sender) for case, _ in results}
            if not shift:
                nominal[group] = keys
                audit(results, groups[group], group)
                if group != "186":
                    restricted = [row for row in training if not row[0].recipient.startswith("sw17_186")]
                    report("refit_without_186", average(forecasts(restricted, test, groups[group], False)))
            else:
                print("removed_pairs", len(nominal[group] - keys), "added_pairs", len(keys - nominal[group]))
        report("all", np.mean(list(scores.values()), axis=0))
        for omitted in scores:
            report("omit_" + omitted, np.mean([score for group, score in scores.items()
                                               if group != omitted], axis=0))
        if not shift:
            deciding = ("199", "182")
            support = all(len(nominal[group]) >= 20
                          and len({sender for _, sender in nominal[group]}) >= 10
                          and len({key.rsplit("_", 1)[0] for key, _ in nominal[group]}) >= 2
                          for group in deciding)
            if not support:
                print("Inconclusive: insufficient support")
            elif any(scores[group][4] > 0.98 * scores[group][3]
                     or scores[group][4] >= scores[group][2] for group in deciding):
                print("Retire the update: failed the primary comparison")
            else:
                print("Primary comparison passed. Inspect the remaining guards in plan.md")


if __name__ == "__main__":
    main()
