"""Score the frozen annotation forecast. Private detail is opt-in."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import DAY, MINUTE, load

HORIZON = 2 * MINUTE


@dataclass(frozen=True)
class Case:
    tag: str
    group: tuple
    time: int
    features: tuple
    cue: float
    label: int | None
    analog: float | None
    reason: str


def divide_runs(minutes):
    runs = []
    current = []
    for time in sorted(minutes):
        shallow = minutes[time].least <= 10
        if current and (time != current[-1] + MINUTE or current_shallow != shallow):
            runs.append((current_shallow, current))
            current = []
        current_shallow = shallow
        current.append(time)
    if current:
        runs.append((current_shallow, current))
    return runs


def proposals(minutes):
    runs = divide_runs(minutes)
    for i, (shallow, onward) in enumerate(runs):
        if not i or shallow:
            continue
        previous_shallow, stay = runs[i - 1]
        start = onward[0]
        if not previous_shallow or stay[-1] != start - MINUTE:
            continue
        if i < 3:
            yield start, stay, [], False
            continue
        was_shallow, deep = runs[i - 2]
        opening_shallow, opening = runs[i - 3]
        complete = (not was_shallow and opening_shallow and deep[-1] + MINUTE == stay[0]
                    and opening[-1] + MINUTE == deep[0])
        yield start, stay, deep, complete


def occupancy(events, left, right):
    total, boundary = 0, left
    for start, end in events:
        if start >= right:
            break
        first, last = max(boundary, start), min(right, end)
        if last > first:
            total += last - first
            boundary = last
    return total


def acoustic(events, start, finish, issue, bad, conflict, covered, joined):
    if bad < issue:
        return "invalid preceding RC", None
    if occupancy(events, start, issue):
        return "already restarted", None
    horizon = (issue, issue + MINUTE)
    failed = [time for time in horizon if time not in covered]
    if finish not in joined:
        failed.append(finish)
    if issue <= conflict < finish:
        failed.append(conflict)
    if issue <= bad < finish:
        failed.append(bad)
    if failed:
        earlier = any(issue <= event < min(failed) for event, _ in events)
        return "incomplete, earlier mark" if earlier else "incomplete, no earlier mark", None
    return "complete", int(any(issue <= event < finish for event, _ in events))


def cohort(deployments, groups, shift=0, offer=proposals, union=occupancy, guard=acoustic):
    result, counts = [], Counter()
    for tag, dep in deployments.items():
        history = []
        minutes = dep.minutes
        events = [(start + shift, end + shift) for start, end in dep.search]
        for start, stay, deep, complete in offer(minutes):
            issue = start + MINUTE
            counts["pressure transitions"] += 1
            if not complete:
                counts["prior dive lacks two covered shallow edges"] += 1
                continue
            if len(deep) < 5:
                counts["prior dive shorter than five minutes"] += 1
                continue
            if max(minutes[t].mean for t in deep) < 200:
                counts["prior dive stays below 200 m mean depth"] += 1
                continue
            if not 2 <= len(stay) <= 30 or min(minutes[t].mean for t in stay) > 10:
                counts["insufficient shallow stay"] += 1
                continue
            if dep.anchor >= start or dep.conflict < issue:
                counts["unsupported clock at issue"] += 1
                continue
            reason, label = guard(events, stay[0], issue + HORIZON, issue,
                                  dep.bad_rc, dep.conflict, minutes, dep.joined)
            counts[reason] += 1
            if reason == "already restarted":
                if union(events, stay[0], start):
                    counts["prior RC in shallow bins"] += 1
                else:
                    counts["first RC in first submerged bin"] += 1
                counts[f"early RC on {group_day(groups[tag])}"] += 1
                continue
            if reason == "invalid preceding RC":
                continue
            cue = union(events, deep[-2], deep[-1] + MINUTE) / HORIZON
            maximum = float(max(minutes[time].mean for time in deep))
            phase = 2 * pi * ((dep.offset + issue) % DAY) / DAY
            previous = history[-1] if history else None
            resolved = (previous is not None and previous.label is not None
                        and previous.time + HORIZON + MINUTE <= issue)
            features = (len(stay), len(deep), maximum,
                        float(minutes[deep[-1]].mean - minutes[deep[-2]].mean),
                        float(minutes[start].mean - minutes[stay[-1]].mean),
                        issue / MINUTE, sin(phase), cos(phase),
                        int(resolved), previous.label if resolved else 0)
            matches = []
            for candidate in history:
                gap = issue - candidate.time
                duration_gap = abs(len(stay) - candidate.features[0])
                depth_gap = abs(maximum - candidate.features[2])
                if gap <= 6 * 60 * MINUTE and duration_gap <= 3 and depth_gap <= 100:
                    matches.append((gap / (6 * 60 * MINUTE) + duration_gap / 3 + depth_gap / 100,
                                    -candidate.time, candidate.cue))
            analog = min(matches)[2] if matches else None
            history.append(Case(tag, groups[tag], issue, features, cue, label, analog, reason))
        result.extend(history)
    return result, counts


def gaussian(matrix, vector):
    grid = [row[:] + [value] for row, value in zip(matrix, vector)]
    for i in range(len(vector)):
        pivot = max(range(i, len(vector)), key=lambda k: abs(grid[k][i]))
        grid[i], grid[pivot] = grid[pivot], grid[i]
        scale = grid[i][i]
        grid[i] = [value / scale for value in grid[i]]
        for k in range(len(vector)):
            if k != i:
                factor = grid[k][i]
                grid[k] = [x - factor * y for x, y in zip(grid[k], grid[i])]
    return [row[-1] for row in grid]


def features(case, column):
    return case.features if column is None else (*case.features, getattr(case, column))


def fit(training, column, solve=gaussian):
    counts = Counter(case.group for case in training)
    weights = [1 / (len(counts) * counts[case.group]) for case in training]
    data = [features(case, column) for case in training]
    columns = list(zip(*data))
    centers = [sum(weight * x for weight, x in zip(weights, col)) for col in columns]
    scales = [sqrt(sum(weight * (x - center) ** 2 for weight, x in zip(weights, col)))
              if max(col) != min(col) else 0 for col, center in zip(columns, centers)]

    def transform(values):
        return [1.0] + [(x - center) / scale if scale else 0.0
                       for x, center, scale in zip(values, centers, scales)]
    design = [transform(values) for values in data]
    size = len(data[0]) + 1
    matrix = [[0.0] * size for _ in range(size)]
    vector = [0.0] * size
    for weight, row, case in zip(weights, design, training):
        for i, x in enumerate(row):
            vector[i] += weight * x * case.label
            for j, y in enumerate(row):
                matrix[i][j] += weight * x * y
    for i in range(1, size):
        matrix[i][i] += 0.05
    coefficients = solve(matrix, vector)

    def predict(case):
        estimate = sum(x * coefficient for x, coefficient in
                       zip(transform(features(case, column)), coefficients))
        return min(1.0, max(0.0, estimate))
    return predict, coefficients[-1]


def group_mean(values):
    return mean(mean(group) for group in values.values())


def evaluate(cases, analog=False, fit_model=fit):
    groups = sorted({case.group for case in cases})
    if not groups:
        return None
    lows, highs, errors, slopes, losses, records = (defaultdict(list), defaultdict(list),
                                                    defaultdict(list), {}, {}, [])
    prevalences, baseline_losses, cue_losses, analog_losses = (defaultdict(list) for _ in range(4))
    for group in groups:
        train = [case for case in cases if case.group != group and case.label is not None]
        if {case.label for case in train} != {0, 1}:
            return None
        baseline, _ = fit_model(train, None)
        enhanced, slopes[group] = fit_model(train, "cue")
        decoy = fit_model(train, "analog")[0] if analog else None
        train_labels = defaultdict(list)
        for case in train:
            train_labels[case.group].append(case.label)
        prevalence = group_mean(train_labels)
        for case in cases:
            if case.group != group:
                continue
            base, cue = baseline(case), enhanced(case)
            options = [(base - y) ** 2 - (cue - y) ** 2 for y in (0, 1)]
            y = case.label
            lows[group].append(min(options) if y is None else options[y])
            highs[group].append(max(options) if y is None else options[y])
            if y is not None:
                baseline_losses[group].append((base - y) ** 2)
                cue_losses[group].append((cue - y) ** 2)
                prevalences[group].append((prevalence - y) ** 2)
                if decoy:
                    analog_losses[group].append((decoy(case) - y) ** 2)
                errors[group].append(options[y])
            if y is None or options[y] < 0:
                records.append({"tag": case.tag, "elapsed_ms": case.time, "label": y,
                                "baseline": base, "cue_model": cue, "cue": case.cue,
                                "reason": case.reason, "gain": None if y is None else options[y]})
    if not errors:
        return None
    for group in errors:
        losses[group] = mean(errors[group])
    return {"gain": group_mean(errors), "prevalence": group_mean(prevalences),
            "baseline": group_mean(baseline_losses), "cue": group_mean(cue_losses),
            "analog": group_mean(analog_losses) if analog_losses else None,
            "bounds": (group_mean(lows), group_mean(highs)),
            "slopes": slopes, "groups": losses, "records": records}


def support(cases):
    complete = [case for case in cases if case.label is not None]
    labels = Counter(case.label for case in complete)
    return len(complete), len({case.group for case in complete}), labels[0], labels[1]


def bootstrap(evaluation):
    gains = list(evaluation["groups"].values())
    random = Random(20261230)
    estimates = sorted(mean(random.choices(gains, k=len(gains))) for _ in range(9999))
    return estimates[int(0.025 * 9998)], estimates[int(0.975 * 9998)]


def enough(counts, minima):
    return all(value >= minimum for value, minimum in zip(counts, minima))


def group_day(group):
    return (date(1970, 1, 1) + timedelta(days=group[0])).isoformat()


def metrics(name, results):
    if results is None:
        print(f"{name}: unavailable")
    else:
        lo, hi = results["bounds"]
        print(f"{name}: prevalence={results['prevalence']:.6f} baseline={results['baseline']:.6f} "
              f"cue={results['cue']:.6f} gain={results['gain']:+.6f} "
              f"missing-bound=[{lo:+.6f}, {hi:+.6f}]")
        if results["analog"] is not None:
            print(f"analog Brier={results['analog']:.6f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    deployments, groups, exclusions, inventory = load()
    cases, counts = cohort(deployments, groups)
    minute_counts = Counter()
    for dep in deployments.values():
        minute_counts.update(dep.issues)
    print("exact tag overlap:", dict(sorted(inventory.items())))
    print(f"deployments accepted={len(deployments)} excluded={len(exclusions)}")
    print("deployment exclusions:", dict(sorted(exclusions.items())))
    print("minute support:", dict(sorted(minute_counts.items())))
    print("roster:", dict(sorted(counts.items())))
    complete, n_groups, negative, positive = nominal_counts = support(cases)
    missing = Counter(case.cue > 0 for case in cases if case.label is None)
    print(f"issued={len(cases)} complete={complete} components={n_groups} "
          f"no_start={negative} start={positive} censored_zero_cue={missing[False]} "
          f"censored_positive_cue={missing[True]}")
    matched = [case for case in cases if case.analog is not None]
    analog_counts = support(matched)
    print(f"censored={sum(missing.values())}; already_restarted={counts['already restarted']}")
    print("primary support (complete, components, no_start, start):", *nominal_counts,
          "required: 30 6 8 8")
    print("analog support (complete, components, no_start, start):", *analog_counts,
          "required: 15 4 4 4")
    nominal, analog = evaluate(cases), evaluate(matched, analog=True)
    metrics("primary", nominal)
    metrics("analog subset", analog)
    for group in sorted({case.group for case in cases}):
        selected = [case for case in cases if case.group == group]
        gain = nominal["groups"].get(group) if nominal else None
        slope = nominal["slopes"].get(group) if nominal else None
        print(f"{group_day(group)} {group[1]}: issued={len(selected)} "
              f"complete, components, no_start, start={support(selected)} "
              f"gain={gain if gain is not None else 'unavailable'} "
              f"slope={slope if slope is not None else 'unavailable'}")

    ci = bootstrap(nominal) if nominal else None
    if ci is not None:
        print(f"component bootstrap=[{ci[0]:+.6f}, {ci[1]:+.6f}]")
    dominant_counts = Counter(case.group for case in cases if case.label is not None)
    dominant = min(dominant_counts, key=lambda group: (-dominant_counts[group], group),
                   default=None)
    variants = []
    if dominant is not None:
        smaller = [case for case in cases if case.group != dominant]
        variants.append((f"omit {group_day(dominant)}", smaller))
    for shift in (-1000, 1000):
        shifted, _ = cohort(deployments, groups, shift)
        variants.append((f"RC {shift:+} ms", shifted))
    variant_gains = []
    for name, variant in variants:
        result = evaluate(variant)
        print(f"{name} complete, components, no_start, start:", *support(variant))
        metrics(name, result)
        if result and support(variant)[1] >= 4:
            variant_gains.append(result["gain"])

    support_gate = (enough(nominal_counts, (30, 6, 8, 8))
                    and enough(analog_counts, (15, 4, 4, 4)) and nominal and analog)
    if not support_gate:
        verdict = "INCONCLUSIVE SUPPORT"
    else:
        majority = sum(slope > 1e-12 for slope in nominal["slopes"].values()) * 2 > len(nominal["slopes"])
        if nominal["gain"] < 0.005 or not majority:
            verdict = "FIXED FORECAST FAILED"
        elif (ci[0] > 0 and nominal["bounds"][0] > 0 and len(variant_gains) == 3
              and min(variant_gains) > 0 and analog["cue"] < min(analog["analog"], analog["baseline"])):
            verdict = "SUPPORTED ON THESE MARKS"
        else:
            verdict = "DIRECTION UNRESOLVED"
    print(f"verdict={verdict}")
    if args.private:
        diagnostics = nominal["records"] if nominal else []
        args.private.write_text(json.dumps({"diagnostics": diagnostics,
                                            "cases": [case.__dict__ for case in cases]},
                                           indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
