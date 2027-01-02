"""Independently replay T-3240 case selection and ridge losses.

The source decoder is shared. This replay uses direct minute and mark scans,
an augmented least-squares fit and nested averages for the comparisons.
"""

import argparse
from collections import Counter, defaultdict
from itertools import groupby
import json
import math
from pathlib import Path
import runpy

reader = runpy.run_path(str(Path(__file__).with_name("score.py")))
np = reader["np"]
SECOND = 1_000_000
MINUTE = 60 * SECOND


def span(timeline, begin, end):
    cursor = begin
    for minute in timeline.minutes:
        if cursor >= end:
            break
        if minute.start <= cursor < minute.start + MINUTE and minute.covered:
            cursor = minute.start + MINUTE
    return cursor >= end


def phase(timeline, time, shift=0):
    finished = [
        minute for minute in timeline.minutes
        if minute.start + MINUTE <= time and minute.start + MINUTE + shift <= time
    ]
    if len(finished) < 2:
        return None
    before, latest = finished[-2:]
    if (
        not (before.covered and latest.covered)
        or before.start + MINUTE != latest.start or before.run != latest.run
        or time - shift - latest.start - MINUTE >= MINUTE
    ):
        return None
    return (latest.run, (time-shift-latest.run)/SECOND,
            latest.depth, latest.depth-before.depth, latest.start + MINUTE)


def phase_features(phase_row):
    return (math.log1p(phase_row[1]), *phase_row[2:4])


def previous_rate(timeline, index, seconds):
    if index > 0:
        mark = timeline.marks[index-1]
        if mark.eligible and 0 < timeline.marks[index].start-mark.end <= seconds * SECOND:
            return mark
    return None


def donor_features(timeline, index):
    mark = timeline.marks[index]
    start_phase = phase(timeline, mark.start)
    if not mark.eligible or not start_phase or mark.effort < 0:
        return None
    if not all(map(math.isfinite, (mark.depth, mark.speed, mark.effort))):
        return None
    older = previous_rate(timeline, index, 1800)
    features = (*phase_features(start_phase), math.log(mark.duration/SECOND), mark.depth,
                mark.speed, math.log1p(mark.effort), older.peak if older else 0.0,
                int(older is None))
    return start_phase, features


def pick(tags, others, time, shifted=(), delta=0):
    candidates = []
    for label in others:
        lag = delta if label in shifted else 0
        for i, mark in enumerate(tags[label].marks):
            if mark.start < min(time, time-lag) and mark.end is not None:
                shifted_end = mark.end+lag
                if time-600*SECOND <= shifted_end <= time-30*SECOND:
                    candidates.append((-shifted_end, label, mark.key, i, lag))
    if not candidates:
        return "no prior A", None
    _, label, _, i, lag = min(candidates)
    timeline = tags[label]
    for mark in timeline.marks:
        if mark.start < min(time, time-lag) and mark.end is not None and mark.end > time-lag:
            return "A ongoing", None
    sampled = donor_features(timeline, i)
    issue_phase = phase(timeline, time, lag)
    if sampled is None or issue_phase is None:
        return "A phase or predictors", None
    if not span(timeline, timeline.marks[i].start, issue_phase[4]):
        return "A prefix coverage", None
    return None, (label, i, issue_phase, sampled)


def issue(tags, labels, b, index):
    timeline = tags[b]
    mark = timeline.marks[index]
    prior = previous_rate(timeline, index, 600)
    if prior is None:
        return "B history", None, ()
    own_phase = phase(timeline, mark.start)
    if own_phase is None:
        return "B phase", None, ()
    if not span(timeline, prior.start, own_phase[4]):
        return "B prefix coverage", None, ()
    others = tuple(label for label in labels if label != b)
    reason, choice = pick(tags, others, mark.start)
    if choice is None:
        return reason, None, ()
    a, cue_index, phase_at_issue, (cue_phase, donor_x) = choice
    adjustments = {others, *((label,) for label in others)}
    failed_shifts = []
    for shift in (-15, 15):
        for labels_to_shift in adjustments:
            _, adjusted = pick(tags, others, mark.start, labels_to_shift, shift*SECOND)
            if adjusted is None or adjusted[:2] != choice[:2]:
                failed_shifts.append(shift)
                break
    donor = tags[a]
    cue = donor.marks[cue_index]
    earlier = previous_rate(timeline, index-1, 1800)
    own = (prior.peak, earlier.peak if earlier else prior.peak, int(earlier is None),
           math.log1p((mark.start-prior.end)/SECOND), *phase_features(own_phase))
    joint = (*own, *phase_features(cue_phase), *phase_features(phase_at_issue),
             math.log1p((mark.start-cue.end)/SECOND), *donor_x[3:])
    return None, (a, cue, cue_phase, donor_x, own, joint), tuple(failed_shifts)


def replacements(timeline, cue, cue_phase, target):
    past_lag = target.start - cue.end
    alternatives, future = [], []
    for idx, other in enumerate(timeline.marks):
        candidate = donor_features(timeline, idx)
        if candidate is None or not span(timeline, other.start, other.end):
            continue
        other_phase, context = candidate
        if cue_phase[0] != other_phase[0] or any(
            abs(cue_phase[i]-other_phase[i]) > gap for i, gap in enumerate((600, 150, 20), 1)
        ):
            continue
        record = (other.key, other.peak, context)
        if (
            60*SECOND <= abs(other.start-cue.start) <= 1800*SECOND
            and (other.end <= cue.start or other.start >= cue.end)
            and (other.end <= target.start or other.start >= target.end)
        ):
            alternatives.append(record)
        late = other.start-target.end
        difference = abs(late-past_lag)
        if 30*SECOND <= late <= 600*SECOND and difference <= 120*SECOND:
            future.append((difference, other.start, record))
    return alternatives, min(future)[2] if future else None


def build(groups, tags):
    result, ready, nominal = {}, [], []
    for group, labels in groups.items():
        for b in labels:
            timeline = tags[b]
            for idx, target in enumerate(timeline.marks):
                output = {"group": group, "b": b, "target": target.key}
                result[target.key] = output
                why, history, failed_shifts = issue(tags, labels, b, idx)
                if why:
                    output["status"] = why
                    continue
                a, cue, cue_phase, predictor, own, joint = history
                output.update(a=a, cue=cue.key, history=own, joint=joint, x=cue.peak, donor_x=predictor)
                if not target.eligible:
                    output["status"] = "B outcome summary"
                elif not span(timeline, target.start, target.end):
                    output["status"] = "B follow-up coverage"
                else:
                    alternatives, future = replacements(tags[a], cue, cue_phase, target)
                    output.update(
                        status="scored", outcome=target.peak,
                        phase_keys=[r[0] for r in alternatives], future_key=future[0] if future else None,
                        phase_data=[r[1:] for r in alternatives], future_data=future[1:] if future else None,
                        fine=cue.fine and target.fine and timeline.marks[idx-1].fine,
                    )
                    nominal.append((output, failed_shifts))
                    if not failed_shifts:
                        ready.append(output)
                if failed_shifts:
                    result[target.key] = {"group": group, "b": b, "target": target.key,
                                          "status": f"clock {failed_shifts[0]:+} s"}
    return result, ready, nominal


def fit(rows, features, outcome, bucket, *, held):
    if not rows or held in {row["group"] for row in rows}:
        raise AssertionError(f"Invalid training rows for {features}, holding out {held}")
    group_count = len({r["group"] for r in rows})
    counts = Counter((r["group"], bucket(r)) for r in rows)
    within = Counter(key[0] for key in counts)
    weight = np.array([
        1/(group_count*within[r["group"]]*counts[r["group"], bucket(r)]) for r in rows
    ])
    features_matrix = np.asarray([r[features] for r in rows])
    centered = np.average(features_matrix, axis=0, weights=weight)
    scale = np.sqrt(np.average((features_matrix-centered)**2, axis=0, weights=weight))
    scale[np.ptp(features_matrix, axis=0) == 0] = 1
    n, p = features_matrix.shape
    design = np.column_stack((np.ones(n), (features_matrix-centered)/scale))
    penalty = np.column_stack((np.zeros(p), np.eye(p)*math.sqrt(.10)))
    augmented = np.concatenate((design*np.sqrt(weight[:, None]), penalty))
    y = np.concatenate((np.asarray([r[outcome] for r in rows])*np.sqrt(weight), np.zeros(p)))
    coefficients, *_ = np.linalg.lstsq(augmented, y, rcond=None)
    return lambda row: float(coefficients[0]+(np.asarray(row)-centered)/scale @ coefficients[1:])


def loss_replay(rows, issued):
    splits = {}
    for group in sorted({r["group"] for r in rows}):
        train = [r for r in rows if r["group"] != group]
        if not train:
            continue
        eligible = [r for r in issued if r["group"] != group and "cue" in r]
        cues = list({r["cue"]: r for r in eligible}.values())
        own = fit(train, "history", "outcome", lambda row: (row["a"], row["b"]), held=group)
        joint = fit(train, "joint", "outcome", lambda row: (row["a"], row["b"]), held=group)
        donor = fit(cues, "donor_x", "x", lambda row: row["cue"], held=group)
        splits[group] = {
            "held_scored": sum(r["group"] == group for r in rows),
            "training_scored": Counter(r["group"] for r in train),
            "training_issues": Counter(r["group"] for r in eligible),
            "training_donors": Counter(r["group"] for r in cues),
        }
        for row in rows:
            if row["group"] != group:
                continue
            j = joint(row["joint"])
            ac = .75*j+.25*row["x"]
            truth = row["outcome"]
            row["prediction"] = {"history": own(row["history"]), "joint": j,
                                 "actual": ac, "opposite": 1.25*j-.25*row["x"]}
            row["loss"] = {key: (prediction-truth)**2 for key, prediction in row["prediction"].items()}
            base = donor(row["donor_x"])

            def substitute(info):
                x, features = info
                return (j*.75+.25*(x+base-donor(features))-truth)**2

            if row["phase_data"]:
                row["loss"]["phase"] = sum(map(substitute, row["phase_data"]))/len(row["phase_data"])
            if row["future_data"]:
                row["loss"]["future"] = substitute(row["future_data"])
            if not math.isclose(ac, j+.25*(row["x"]-j), rel_tol=1e-14):
                raise AssertionError("Planted score check failed")
    return splits


def clock_recount(groups, nominal):
    coverage = {}
    for group in groups:
        scenarios = {name: defaultdict(list) for name in (
            "nominal", "passes_minus_15_s", "passes_plus_15_s", "passes_both")}
        for row, failed_shifts in nominal:
            if row["group"] != group:
                continue
            for name, panel_cues in scenarios.items():
                if ((name == "passes_minus_15_s" and -15 in failed_shifts)
                    or (name == "passes_plus_15_s" and 15 in failed_shifts)
                    or (name == "passes_both" and failed_shifts)):
                    continue
                panel_cues["all"].append(row["cue"])
                if row["phase_keys"]:
                    panel_cues["phase"].append(row["cue"])
                if row["future_key"] is not None:
                    panel_cues["future"].append(row["cue"])
        for name, panel_cues in scenarios.items():
            coverage.setdefault(name, {})[group] = {
                panel: {"n": len(panel_cues[panel]), "A": len(set(panel_cues[panel]))}
                for panel in ("all", "phase", "future")
            }
    return coverage


def panel_summary(rows, panel):
    keys = ("history", "joint", "actual", "opposite") if panel == "all" else ("joint", "actual", panel)
    selected = [r for r in rows if all(key in r.get("loss", {}) for key in keys)]
    by_date = {}
    for date, group_rows in groupby(sorted(selected, key=lambda r: r["group"]), key=lambda r: r["group"]):
        matches = list(group_rows)
        directions = defaultdict(list)
        for row in matches:
            directions[row["a"], row["b"]].append(row["loss"])
        means = {
            key: sum(sum(loss[key] for loss in fitting)/len(fitting)
                     for fitting in directions.values())/len(directions)
            for key in keys
        }
        by_date[date] = {"rows": len(matches), "cues": len({r["cue"] for r in matches}), "loss": means}
    overall = {key: sum(entry["loss"][key] for entry in by_date.values())/len(by_date)
               for key in keys} if by_date else {}
    return {"by_date": by_date, "overall": overall}


def compare(reference, rebuilt):
    stats = Counter()
    reference = {row["target"]: row for row in reference}
    if reference.keys() != rebuilt.keys():
        raise AssertionError("Different B targets")
    for target, row in rebuilt.items():
        original = reference[target]
        for key in ("group", "b", "status", "a", "cue", "fine", "phase_keys", "future_key"):
            if row.get(key) != original.get(key):
                raise AssertionError(f"Different {key} at row {target}")
        for key in ("history", "joint", "outcome", "x", "donor_x", "phase_data", "future_data"):
            if json.dumps(row.get(key)) != json.dumps(original.get(key)):
                raise AssertionError(f"Different features {key} at row {target}")
        for key in ("prediction", "loss"):
            expected, actual = original.get(key, {}), row.get(key, {})
            if set(expected) != set(actual):
                raise AssertionError(f"Different loss fields at row {target}")
            for kind in expected:
                if not math.isclose(expected[kind], actual[kind], rel_tol=1e-11, abs_tol=1e-12):
                    raise AssertionError(f"Different {kind} {key} at row {target}")
                stats[key] += 1
    return dict(stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("--cases", type=Path, help="compare with the scorer's private case list")
    opts = parser.parse_args()
    groups, tags = reader["load"](opts.buzz, opts.minutes)
    all_rows, scored, nominal = build(groups, tags)
    splits = loss_replay(scored, all_rows.values())
    summary = {
        "candidate_rows": len(all_rows),
        "training_split": splits,
        "post_hoc_clock_coverage": clock_recount(groups, nominal),
        "coarse": {key: panel_summary(scored, key) for key in ("all", "phase", "future")},
        "fine": {key: panel_summary([r for r in scored if r["fine"]], key)
                 for key in ("all", "phase", "future")},
    }
    if opts.cases:
        data = (json.loads(line) for line in opts.cases.read_text(encoding="utf-8").splitlines())
        summary["verified_values"] = compare(data, all_rows)
    print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
