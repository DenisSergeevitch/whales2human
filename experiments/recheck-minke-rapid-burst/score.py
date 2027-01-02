"""Score source-specific rapid pairs and early placed boings from a pinned table."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import importlib.util
import json
from math import cos, hypot, isfinite, pi, sin
import os
from pathlib import Path
import random
import sys


for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def load_parent():
    path = Path(__file__).resolve().parents[1] / "recheck-boing-return-phase" / "score.py"
    spec = importlib.util.spec_from_file_location("boing_phase_parent", path)
    parent = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = parent
    spec.loader.exec_module(parent)
    return parent


DAY = 86400
BIN_EDGES = [0, .05, .10, .20, .40, .60, 1]


@dataclass(frozen=True)
class Arm:
    receiver: int
    sender: int
    decision: float
    arrival: float
    prefix: object
    prior: tuple
    lag_bounds: tuple


def distance(first, second):
    return hypot(first[0] - second[0], first[1] - second[1])


def lag_bounds(when, last_mark, distances):
    elapsed = when - last_mark
    early, late = [], []
    for separation in distances:
        uncertainty = .004 * (elapsed + (separation + .004 * elapsed) / (1.45 - .004))
        early.append(when + max(0, separation - uncertainty) / 1.55 - 1)
        late.append(when + (separation + uncertainty) / 1.45 + 1)
    return min(early), max(late)


def make_arm(parent, tracks, receiver, sender, prefix, when, sender_index=None):
    marks, points, _ = tracks[receiver]
    source_marks, source_points, _ = tracks[sender]
    prior = bisect_left(source_marks, when) - 1
    if (prior < 1 or not 0 < when - source_marks[prior] <= 660
            or not 180 <= source_marks[prior] - source_marks[prior - 1] <= 660
            or not parent.slow(source_marks, when)
            or not parent.slow(marks, when)
            or not 0 < when - marks[prefix.index] <= 660):
        return None
    if bisect_left(marks, when) - 1 != prefix.index:
        return None
    point = points[prefix.index]
    coordinates = (*point, *points[prefix.index - 1],
                   *source_points[prior], *source_points[prior - 1])
    if not all(map(isfinite, coordinates)):
        return None
    separation = distance(point, source_points[prior])
    if not 10 <= separation <= 45:
        return None
    distances = [separation]
    if sender_index is not None:
        if bisect_right(source_marks, when) - (prior + 1) != 1:
            return None
        focal = distance(point, source_points[sender_index])
        if not 10 <= focal <= 45 or abs(focal - separation) / 1.5 > 5:
            return None
        distances.append(focal)
    elif prior + 1 < len(source_marks) and source_marks[prior + 1] == when:
        return None
    return Arm(receiver, sender, when, when + separation / 1.5, prefix,
               (prior, separation), lag_bounds(when, marks[prefix.index], distances))


def conflict(archive, arm, later=False):
    start = arm.decision if later else arm.decision - 100
    end = arm.arrival + 120 if later else arm.decision
    point = archive.tracks[arm.receiver][1][arm.prefix.index]
    for time, source, index in archive.events_between(start, end, not later):
        if source == arm.receiver or (source == arm.sender and time == arm.decision):
            continue
        if later and time == arm.decision:
            continue
        separation = distance(point, archive.tracks[source][1][index])
        if 10 <= separation <= 45:
            arrival = time + separation / 1.5
            if later and arm.arrival <= arrival < end:
                return True
            if not later and arm.arrival - 60 <= arrival <= arm.arrival + 30:
                return True
    return False


def match(parent, archive, arm, day_prefixes):
    tracks = archive.tracks
    marks = tracks[arm.receiver][0]
    source_marks = tracks[arm.sender][0]
    base = arm.prefix
    age_ratio = (arm.decision - marks[base.index]) / base.period
    matches = []
    for prefix in day_prefixes:
        proportion = abs(prefix.period / base.period - 1)
        if proportion > .15 or abs(prefix.jitter - base.jitter) > .05:
            continue
        when = marks[prefix.index] + prefix.period * age_ratio
        separation = abs(when - arm.decision)
        if (when // DAY != arm.decision // DAY
                or separation < max(3 * base.period, 3 * prefix.period)):
            continue
        control = make_arm(parent, tracks, arm.receiver, arm.sender, prefix, when)
        if control is None:
            continue
        distance_change = abs(control.prior[1] - arm.prior[1])
        if distance_change > 5:
            continue
        source_age_change = abs(
            (when - source_marks[control.prior[0]])
            - (arm.decision - source_marks[arm.prior[0]])
        )
        ranking = (proportion, distance_change, source_age_change, separation, when)
        matches.append((ranking, control))
    for _, control in sorted(matches, key=lambda item: item[0]):
        if not conflict(archive, control):
            return control
    return None


def rapid_pairs(parent, archive):
    pairs, counts = [], Counter()
    tracks = archive.tracks
    counts["tied_source_marks"] = sum(
        left == right for marks, _, _ in tracks for left, right in zip(marks, marks[1:])
    )
    counts["nonfinite_points"] = sum(
        not all(map(isfinite, point)) for _, points, _ in tracks for point in points
    )
    for receiver, (marks, _, _) in enumerate(tracks):
        prefixes = [prefix for i in range(4, len(marks))
                    if (prefix := parent.rhythm(marks, i))]
        by_day = defaultdict(list)
        for prefix in prefixes:
            day = int(marks[prefix.index] // DAY)
            by_day[day].append(prefix)
            if (marks[prefix.index] + 660) // DAY != day:
                by_day[day + 1].append(prefix)
        candidates = []
        for prefix in prefixes:
            last = marks[prefix.index]
            next_mark = marks[prefix.index + 1] if prefix.index + 1 < len(marks) else float("inf")
            end = min(last + 660, next_mark)
            for when, sender, sender_index in archive.events_between(last, end, True):
                if sender == receiver or when == last:
                    continue
                arm = make_arm(parent, tracks, receiver, sender, prefix, when, sender_index)
                if arm is None:
                    continue
                counts["eligible_before_competing_guard"] += 1
                if conflict(archive, arm):
                    counts["competing_before_decision"] += 1
                    continue
                candidates.append(arm)
        next_decision = float("-inf")
        for arm in sorted(candidates, key=lambda a: (a.decision, tracks[a.sender][2][0])):
            control = match(parent, archive, arm, by_day[int(arm.decision // DAY)])
            if control is None:
                counts["no_control"] += 1
                continue
            if arm.decision < next_decision:
                counts["repeated_matched_offer"] += 1
                continue
            pairs.append((arm, control))
            next_decision = arm.decision + 120
    return pairs, dict(counts)


def day_map(tracks, pairs):
    links = set()
    for marks, _, _ in tracks:
        links.update(range(int(marks[0] // DAY), int(marks[-1] // DAY)))
    for pair in pairs:
        for arm in pair:
            links.update(range(int(arm.decision // DAY), int((arm.arrival + 120) // DAY)))
    groups = {}
    for day in sorted(links):
        groups[day + 1] = groups.get(day, day)
    return groups


def in_window(marks, start, end):
    return marks[bisect_left(marks, start):bisect_left(marks, end)]


def endpoints(marks, arm, wide):
    if wide:
        outcomes = in_window(marks, arm.arrival + 10, arm.arrival + 30)
        return [int(bool(outcomes)), len(outcomes)]
    values = []
    for arrival in (arm.arrival, *arm.lag_bounds):
        follow = in_window(marks, arrival, arrival + 120)
        rapid = any(0 < right - left <= 60 for left, right in zip(follow, follow[1:]))
        before = bool(in_window(marks, arm.decision, arrival))
        after = bool(in_window(marks, arrival, 2 * arrival - arm.decision))
        values.extend((int(rapid), int(before), int(after)))
    return values


def features(archive, arm, wide):
    tracks = archive.tracks
    when, prefix = arm.decision, arm.prefix
    receiver_marks, receiver_points, _ = tracks[arm.receiver]
    sender_marks, sender_points, _ = tracks[arm.sender]
    history = receiver_marks[prefix.index - 4:prefix.index + 1]
    point, previous = receiver_points[prefix.index], receiver_points[prefix.index - 1]
    index = bisect_left(sender_marks, when) - 1
    age = when - sender_marks[index] if index >= 0 else None
    gap = sender_marks[index] - sender_marks[index - 1] if index >= 1 else None
    separation = distance(point, sender_points[index]) if index >= 0 else None
    trend = separation - distance(previous, sender_points[index - 1]) if index >= 1 else None
    past_tracks = {}
    for time, track, mark in archive.events_between(when - 660, when):
        if track not in (arm.receiver, arm.sender):
            past_tracks[track] = mark
    active = sum(distance(point, tracks[track][1][mark]) <= 45
                 for track, mark in past_tracks.items())
    own_age = (when - history[-1]) / prefix.period
    sender_count = bisect_left(sender_marks, when) - bisect_left(sender_marks, when - 320)
    angle = 2 * pi * (when % DAY) / DAY
    values = [
        own_age, own_age ** 2, prefix.period / 660, prefix.jitter,
        ((history[4] - history[3]) - (history[1] - history[0])) / prefix.period,
        (age or 0) / 660, (gap or 0) / 660, sender_count / 7,
        (separation or 0) / 45, (trend or 0) / 45,
        250 * distance(point, previous) / (history[4] - history[3]),
        active / 10, sin(angle), cos(angle),
    ]
    if wide:
        values.extend(int(value is None) for value in (age, gap, trend, separation))
    return values


def build_rows(archive, pairs, groups, wide=False):
    rows = []
    for pair_index, pair in enumerate(pairs):
        key = int(pair[0].decision // DAY)
        group = groups.get(key, key)
        through = all(archive.tracks[arm.receiver][0][-1] >= arm.arrival + 120 for arm in pair)
        alone = not wide and all(not conflict(archive, arm, later=True) for arm in pair)
        # The parent control has a virtual sender of -1. Use the real pair's sender
        # identity to look up its history before the virtual decision.
        for actual, original in zip((1, 0), pair):
            arm = original
            if wide:
                arm = Arm(original.receiver, pair[0].sender, original.decision,
                          original.arrival, original.prefix, (), ())
            marks, _, oids = archive.tracks[arm.receiver]
            cutoff = bisect_left(marks, arm.decision)
            history = marks[:cutoff]
            if arm.prefix.index != cutoff - 1 or history[-5:] != marks[cutoff - 5:cutoff]:
                raise AssertionError("Inconsistent past-only history")
            rows.append({
                "pair": pair_index, "actual": actual, "group": group,
                "receiver": oids[0], "sender": archive.tracks[arm.sender][2][0],
                "decision": arm.decision, "arrival": arm.arrival, "bounds": arm.lag_bounds,
                "last": oids[arm.prefix.index],
                "outcomes": endpoints(marks, arm, wide),
                "features": features(archive, arm, wide),
                "through": through, "alone": alone,
                "ambiguous_placement": bool(in_window(marks, *arm.lag_bounds)) if not wide else None,
            })
    return rows


def design(rows, augmented, ablated=False):
    features = np.array([row["features"] for row in rows])
    if ablated:
        features = features[:, [0, 1, 2, 3, 4, 10, 11, 12, 13]]
    if augmented:
        actual = np.array([row["actual"] for row in rows])
        features = np.column_stack((features, actual, actual * features[:, 0]))
    return np.column_stack((np.ones(len(rows)), features))


def fit(features, target, weights):
    def objective(coefficients):
        linear = features @ coefficients
        penalty = .01 * coefficients.copy()
        penalty[0] = 0
        loss = weights @ (np.logaddexp(0, linear) - target * linear)
        gradient = features.T @ (weights * (expit(linear) - target))
        return loss + .5 * penalty @ coefficients, gradient + penalty

    result = minimize(objective, np.zeros(features.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-9, "maxiter": 500})
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def predict(rows, outcome, folds, ablated=False):
    target = np.array([row["outcomes"][outcome] for row in rows])
    groups = np.array([row["group"] for row in rows])
    if not len(groups):
        return None
    output = np.empty((len(target), 2))
    for column in range(2):
        all_features = design(rows, bool(column), ablated)
        for fold in sorted(set(folds[group] for group in groups)):
            test = np.array([folds[group] == fold for group in groups])
            train = ~test
            if len(set(target[train])) != 2:
                return None
            totals = Counter(groups[train])
            weights = np.array([1 / (len(totals) * totals[g]) for g in groups[train]])
            coefficients = fit(all_features[train], target[train], weights)
            output[test, column] = expit(all_features[test] @ coefficients)
    return output


def interval(values):
    if not len(values):
        return None
    rng = random.Random(2687)
    draws = np.array([rng.choices(range(len(values)), k=len(values)) for _ in range(10000)])
    return [float(np.mean(values)), *np.percentile(values[draws].mean(axis=1), [2.5, 97.5]).tolist()]


def measures(rows, outcome, output, full=False):
    sample = defaultdict(list)
    for index, row in enumerate(rows):
        sample[row["group"]].append(index)
    target = np.array([row["outcomes"][outcome] for row in rows])
    actual = np.array([int(row["actual"]) for row in rows])
    covered = set(row["group"] for row in rows if row["outcomes"][outcome])
    report = {
        "groups": len(sample), "pairs": len(rows) // 2,
        "positive_groups": len(covered),
        "positive": [int(sum(target[actual == arm])) for arm in (1, 0)],
    }
    if output is None:
        return report
    losses = (output - target[:, None]) ** 2
    group_losses = np.array([losses[idx].mean(axis=0) for idx in (sample[key] for key in sorted(sample))])
    report["brier"] = group_losses.mean(axis=0).tolist()
    report["gain"] = interval(group_losses[:, 0] - group_losses[:, 1])
    if not full:
        return report
    for arm in (1, 0):
        indexes = [np.array([i for i in idx if actual[i] == arm]) for idx in sample.values()]
        report[f"arm_{arm}"] = {
            "observed": float(np.mean([target[idx].mean() for idx in indexes])),
            "forecast": np.mean([output[idx].mean(axis=0) for idx in indexes], axis=0).tolist(),
            "brier": np.mean([losses[idx].mean(axis=0) for idx in indexes], axis=0).tolist(),
        }
    weights = np.array([1 / (len(sample) * len(sample[row["group"]])) for row in rows])
    report["reliability"] = []
    for estimate in output.T:
        bins = []
        for number, (low, high) in enumerate(zip(BIN_EDGES, BIN_EDGES[1:])):
            eligible = (estimate >= low) & ((estimate < high) if number < 5 else (estimate <= high))
            bins.append([int(sum(eligible)),
                         float(np.average(estimate[eligible], weights=weights[eligible])) if any(eligible) else None,
                         float(np.average(target[eligible], weights=weights[eligible])) if any(eligible) else None])
        report["reliability"].append(bins)
    report["winter"] = {}
    for day, indexes in sample.items():
        date = datetime.fromtimestamp(day * DAY, tz=timezone.utc)
        year = date.year if date.month >= 8 else date.year - 1
        report["winter"].setdefault(year, []).append(
            (len(indexes) // 2, float(losses[indexes, 0].mean() - losses[indexes, 1].mean()),
             int(target[indexes][actual[indexes] == 1].sum()),
             int(target[indexes][actual[indexes] == 0].sum()))
        )
    for year, values in report["winter"].items():
        report["winter"][year] = {
            "groups": len(values), "pairs": sum(v[0] for v in values),
            "gain": float(np.mean([v[1] for v in values])),
            "positive": [sum(v[i] for v in values) for i in (2, 3)],
        }
    return report


def clock_comparison(rows, before, after):
    if not rows:
        return None
    grouped = defaultdict(list)
    for real, control in zip(rows[::2], rows[1::2]):
        grouped[real["group"]].append([real["outcomes"][i] - control["outcomes"][i]
                                      for i in (before, after)])
    contrasts = np.array([np.mean(values, axis=0) for values in (grouped[key] for key in sorted(grouped))])
    return {"pre": interval(contrasts[:, 0]), "post": interval(contrasts[:, 1]),
            "post_minus_pre": interval(contrasts[:, 1] - contrasts[:, 0])}


def analyze(rows, wide=False):
    totals = Counter(row["group"] for row in rows)
    folds = {group: index % 5 for index, group in enumerate(sorted(totals))}
    output = predict(rows, 0, folds)
    report = measures(rows, 0, output, full=True)
    if not totals:
        report["verdict"] = "unsupported"
        return report
    largest = min(totals, key=lambda group: (-totals[group], group))
    retained = [row for row in rows if row["group"] != largest]
    report["largest_pairs"] = totals[largest] // 2
    report["without_largest"] = measures(retained, 0, predict(retained, 0, folds))
    report["verdict"] = "unresolved"
    if wide:
        report["marks"] = [sum(row["outcomes"][1] for row in rows if row["actual"] == arm)
                           for arm in (1, 0)]
        report["ablation"] = measures(rows, 0, predict(rows, 0, folds, ablated=True))
        if output is not None and report["gain"][2] < .005:
            report["verdict"] = "gain below 0.005"
    else:
        report["timing"] = [
            {"forecast": measures(rows, outcome, predict(rows, outcome, folds)),
             "clock": clock_comparison(rows, outcome + 1, outcome + 2)}
            for outcome in (3, 6)
        ]
        report["clock"] = clock_comparison(rows, 1, 2)
        report["clock_ambiguous_pairs"] = sum(
            left["ambiguous_placement"] or right["ambiguous_placement"]
            for left, right in zip(rows[::2], rows[1::2])
        )
        for flag in ("alone", "through"):
            subset = [row for row in rows if row[flag]]
            report[flag] = measures(subset, 0, predict(subset, 0, folds))
        report["support"] = {
            "groups": report["groups"] >= 30, "positives": sum(report["positive"]) >= 100,
            "positive_groups": report["positive_groups"] >= 20, "training": output is not None,
            "baseline_brier": output is not None and report["brier"][0] >= .005,
        }
        if not all(report["support"].values()):
            report["verdict"] = "unsupported"
        elif report["gain"][2] < .005:
            report["verdict"] = "gain below 0.005"
        elif (report["gain"][0] >= .005 and report["gain"][1] > 0
              and report["without_largest"].get("gain", [0])[0] > 0
              and all(item["forecast"].get("gain", [0])[0] > 0 for item in report["timing"])
              and report["clock"]["post_minus_pre"][1] > 0):
            report["verdict"] = "positive"
    if output is not None:
        for row, probabilities in zip(rows, output):
            row["heldout"] = probabilities.tolist()
            target = row["outcomes"][0]
            row["miss"] = [int(estimate >= .5) != target for estimate in probabilities]
            row["worsened"] = bool((probabilities[1] - target) ** 2 > (probabilities[0] - target) ** 2)
    return report


def main(table, private_cases):
    parent = load_parent()
    tracks = parent.read(table)
    archive = parent.Archive(tracks)
    pairs, selection = rapid_pairs(parent, archive)
    original, symmetric, _ = parent.offers(archive)
    rapid = build_rows(archive, pairs, day_map(tracks, pairs))
    early = build_rows(archive, original, parent.linked_days(tracks, original, symmetric), wide=True)
    report = {"selection": selection, "rapid": analyze(rapid), "early": analyze(early, wide=True)}
    Path(private_cases).write_text(json.dumps({"rapid": rapid, "early": early}), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table")
    parser.add_argument("private_cases")
    options = parser.parse_args()
    main(options.table, options.private_cases)
