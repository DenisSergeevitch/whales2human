"""Rebuild run and gap selection with scalar loops and refit by augmented least squares."""
import argparse
from collections import Counter, defaultdict
import importlib.util
from math import cos, isfinite, log, log1p, pi, sin
from pathlib import Path
from statistics import mean, median
import sys

spec = importlib.util.spec_from_file_location(
    "hunt_score", Path(__file__).with_name("score.py"))
shared = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = shared
spec.loader.exec_module(shared)
import numpy as np


def split_marks(rows):
    result = []
    for row in sorted(rows):
        if not result or row[0] - result[-1][-1][0] > 300:
            result.append([])
        result[-1].append(row)
    return result


def thin(rows):
    if not rows:
        return []
    return [rows[0]] + [b for a, b in zip(rows, rows[1:]) if b[0] - a[0] > .02]


def qualifying(rows, depth_gate):
    values = []
    for (start, z), (end, d) in zip(rows, rows[1:]):
        duration = end - start
        support = not depth_gate or (isfinite(z) and isfinite(d) and min(z, d) >= 150)
        values.append(log(duration) if support and .3 < duration < 1.5 else None)
    chosen = []
    for i, x in enumerate(values):
        if x is None:
            continue
        adjacent = values[max(0, i - 1):i] + values[i + 1:i + 2]
        if any(y is not None and abs(x - y) < .12 for y in adjacent):
            chosen.append(x)
    return chosen


def minute_pace(rows, start, a, b, need):
    minutes = defaultdict(list)
    for t, d in thin(rows):
        if start + a * 60 <= t < start + b * 60:
            minutes[int((t - start) // 60)].append((t, d))
    medians = []
    for entries in minutes.values():
        intervals = qualifying(entries, True)
        if len(intervals) >= 15:
            medians.append(median(intervals))
    return mean(medians) if len(medians) >= need else None


def reconstruct(rows_by_tag, all_tags, masks):
    keep = {
        tag: meta for tag, meta in all_tags.items()
        if any(len(run) >= 500 and len(qualifying(thin(run), False)) >= 15
               for run in split_marks(rows_by_tag[tag]))}
    group_for = shared.groups(keep, masks)
    cases, counts = [], Counter()
    for tag, meta in sorted(keep.items()):
        if tag not in masks:
            continue
        on, off = masks[tag]
        by_time = defaultdict(set)
        for t, d in rows_by_tag[tag]:
            if on <= t < off:
                by_time[t].update([d] if isfinite(d) else [])
        rows = [(t, next(iter(d)) if len(d) == 1 else float("nan"))
                for t, d in by_time.items()]
        runs = split_marks(rows)
        counts["worn_runs"] += len(runs)
        for i, run in enumerate(runs):
            t0 = run[0][0]
            cutoff = t0 + 600
            prefix = [p for p in run if p[0] < cutoff]
            if i == 0 or (i == 1 and runs[0][0][0] < on + 300):
                continue
            prev = runs[i - 1]
            if off <= cutoff or cutoff - prefix[-1][0] > 300 or cutoff - prev[-1][0] <= 300:
                continue
            a = minute_pace(prev, prev[0][0], 5, 10, 3)
            b = minute_pace(prefix, t0, 5, 10, 3)
            d1 = [d for t, d in prefix if t0 + 480 <= t < t0 + 540 and isfinite(d) and d >= 150]
            d2 = [d for t, d in prefix if t0 + 540 <= t < t0 + 600 and isfinite(d) and d >= 150]
            if a is None or b is None or min(len(d1), len(d2)) < 15:
                continue
            clock = meta.clock
            angle = (0 if clock is None else (clock + cutoff) / 86400 * 2 * pi)
            features = (a, log1p(cutoff - prev[-1][0]), b, log(median(d2)),
                        (median(d2) - median(d1)) / 60,
                        sin(angle), cos(angle) if clock is not None else 0,
                        int(clock is None))
            target = None
            if t0 + 1200 <= off and run[-1][0] >= t0 + 1200:
                target = minute_pace(run, t0, 10, 20, 8)
            cases.append(shared.Case(tag, meta.whale, meta.day, group_for[meta.day],
                                     cutoff, features, target))
    return keep, group_for, cases, counts


def regression(rows):
    counts = Counter(c.group for c in rows)
    weight = np.array([1 / counts[r.group] for r in rows])
    columns = list(zip(*(r.features for r in rows)))
    centers = np.array([np.dot(x, weight) / sum(weight) for x in columns])
    scales = np.array([
        (np.dot((np.asarray(x) - avg) ** 2, weight) / sum(weight)) ** .5
        if min(x) < max(x) else 1.0 for x, avg in zip(columns, centers)])
    standardized = (np.array(columns).T - centers) / scales
    augmented = np.column_stack((np.ones(len(rows)), standardized)) * np.sqrt(weight[:, None])
    penalty = np.column_stack((np.zeros(len(columns)), np.eye(len(columns))))
    actual = np.r_[[r.target * w ** .5 for r, w in zip(rows, weight)], np.zeros(len(columns))]
    coefficients = np.linalg.lstsq(np.vstack((augmented, penalty)), actual, rcond=None)[0]
    return lambda x: coefficients[0] + np.dot(coefficients[1:], (x - centers) / scales)


def chronological(cases, group_for, families):
    observed = [c for c in cases if c.target is not None]
    matched = {}
    for case in observed:
        earlier_groups = {g for d, g in group_for.items()
                          if all(k < case.group for k, group in group_for.items() if group == g)}
        train = [r for r in observed if r.group in earlier_groups]
        groups = {r.group for r in train}
        if len(groups) < 4:
            continue
        base = regression(train)(case.features)
        references = defaultdict(lambda: defaultdict(list))
        for r in train:
            references[r.whale][r.day].append(r)
        recent = {w: max(usable) for w, history in references.items()
                  if (usable := [day for day, hunts in history.items() if len(hunts) >= 2])}
        if case.whale not in recent:
            continue
        day = recent[case.whale]
        allowed = [w for w, d in recent.items()
                   if w != case.whale and d.year == day.year and abs((day - d).days) <= 60]
        if not allowed:
            continue
        predicted = {}
        for w in [case.whale] + allowed:
            hunts = sorted(references[w][recent[w]], key=lambda r: (-r.cutoff, r.tag))[:2]
            archive_fit = regression([r for r in train if r.group != hunts[0].group])
            predicted[w] = base + sum(r.target - archive_fit(r.features) for r in hunts) / 4
        wrong = [(w, predicted[w]) for w in sorted(allowed)]
        family = families.get(case.whale)
        same = [p for w, p in wrong if family and families.get(w) == family]
        matched[case.tag, case.cutoff] = case, base, predicted[case.whale], wrong, same
    return matched


def summary(records):
    by_date = defaultdict(list)
    for case, base, true, wrong, _ in records:
        actual = case.target
        by_date[case.group].append((abs(actual - base), abs(actual - true),
                                    mean(abs(actual - p) for _, p in wrong)))
    return [mean(mean(r[i] for r in rows) for rows in by_date.values()) for i in range(3)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs=3, metavar="INPUT")
    args = parser.parse_args()
    shared.verified(args.inputs)
    all_tags, families = shared.metadata(args.inputs[1])
    rows = shared.load_clicks(args.inputs[0], all_tags)
    masks = shared.deployment_bounds(args.inputs[2])
    tags, group_for, cases, counts = reconstruct(rows, all_tags, masks)
    fast_cases, fast_counts, _, _ = shared.make_cases(rows, tags, masks, group_for)
    assert counts["worn_runs"] == fast_counts["worn_runs"]
    key = lambda c: (c.tag, c.cutoff)
    independent = {key(c): c for c in cases}
    fast = {key(c): c for c in fast_cases}
    assert independent.keys() == fast.keys()
    for k, case in independent.items():
        other = fast[k]
        np.testing.assert_allclose(case.features, other.features, atol=1e-12, rtol=0)
        assert (case.target is None) == (other.target is None)
        if case.target is not None:
            np.testing.assert_allclose(case.target, other.target, atol=1e-12, rtol=0)
    expected, _ = shared.evaluate(fast_cases, families, {
        g: max(d for d in group_for if group_for[d] == g) for g in group_for.values()})
    observed = chronological(cases, group_for, families)
    assert observed.keys() == {key(r[0]) for r in expected if r[3]}
    for case, base, true, wrong, same in expected:
        if wrong:
            _, b, n, w, s = observed[key(case)]
            assert [v for v, _ in w] == [v for v, _ in wrong]
            np.testing.assert_allclose([b, n, *[p for _, p in w], *s],
                                       [base, true, *[p for _, p in wrong], *same],
                                       atol=1e-12, rtol=0)
    print("verified tags, nominal dates, groups, runs, forecasts, targets:",
          len(tags), len(group_for), len(set(group_for.values())), counts["worn_runs"],
          len(cases), sum(c.target is not None for c in cases))
    matched = list(observed.values())
    print("verified three-way hunts/groups/wearers:", *shared.support(matched))
    if matched:
        results = summary(matched)
        np.testing.assert_allclose(results, shared.errors(matched, "all"), atol=1e-12, rtol=0)
        print("independent context/own/wrong MAE:", *(f"{v:.9f}" for v in results))
        wins = sum(abs(c.target - own) < abs(c.target - base) for c, base, own, _, _ in matched)
        ties = sum(abs(c.target - own) == abs(c.target - base) for c, base, own, _, _ in matched)
        print("own versus context hunt wins/ties/losses:", wins, ties, len(matched) - wins - ties)


if __name__ == "__main__":
    main()
