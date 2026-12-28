"""Independent S23 reconstruction using explicit windows and augmented least squares."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, groupby
import json
from math import isfinite
from pathlib import Path
from random import Random

import numpy as np

SOURCE_HASH = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = (
    "sw05_196a", "sw05_199a", "sw05_199b", "sw05_199c", "sw08_152a", "sw09_141a",
    "sw09_142a", "sw09_153a", "sw09_160a", "sw10_147a", "sw10_149a", "sw10_150a",
)


def date(tag):
    suffix = "149/150" if tag in ("sw10_149a", "sw10_150a") else tag[5:8]
    return "20" + tag[2:4] + "-" + suffix


def numeric(value):
    try:
        value = float(value)
    except ValueError:
        value = float("nan")
    return value


def count_links(positions):
    return sum(position + 1 in positions for position in positions)


def order_residual(flags):
    marked = {i for i, flag in enumerate(flags) if flag == 1}
    if not marked:
        return None
    latest = max(marked)
    fixed = {latest} | (marked & {8, 9})
    free = set(range(min(latest, 8)))
    scores = [count_links(fixed.union(choice))
              for choice in combinations(sorted(free), len(marked) - len(fixed))]
    if len(set(scores)) < 2:
        return None
    return count_links(marked) - sum(scores) / len(scores)


def read_cases(archive):
    if sha256(archive.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Wrong immutable S23 file")
    with archive.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        header = next(reader)
        columns = [header.index(k) for k in ("tagid", "sfromtot", "experiment", "depth", "ODBA", "buzz")]
        records = sorted(
            (r[columns[0]], numeric(r[columns[1]]), r[columns[2]],
             *(numeric(r[c]) for c in columns[3:]))
            for r in reader
        )
    details, observed = [], []
    for tag, rows in groupby(records, key=lambda r: r[0]):
        rows = list(rows)
        labels = [r[2] for r in rows]
        stamp, depth, effort, buzz = (np.array([r[i] for r in rows]) for i in (1, 3, 4, 5))
        if tag not in TAGS or not np.isfinite(stamp).all() or len(np.unique(stamp)) != len(stamp):
            raise ValueError("Invalid tag or timestamp")
        gaps = np.abs(np.diff(stamp) - 60) > .05
        baseline = np.array(labels) == "Baseline"
        deep = baseline & np.isfinite(depth) & (depth >= 100)
        for i in np.flatnonzero(deep):
            i = int(i)
            item = {"tag": tag, "index": i, "time": float(stamp[i])}
            details.append(item)
            first = i - 9
            if first < 0 or gaps[first:i].any() or not deep[first:i + 1].all():
                item["status"] = "incomplete_history"
                continue
            flags = buzz[first:i + 1]
            if not np.isfinite(effort[first:i + 1]).all() or not np.isin(flags, [0, 1]).all():
                item["status"] = "invalid_history"
                continue
            ordering = order_residual(flags)
            if ordering is None:
                item["status"] = "forced_positive" if flags.any() else "no_past_marks"
                continue
            future = slice(i + 1, i + 4)
            if i + 4 > len(stamp):
                item["status"] = "follow_absent"
            elif gaps[i:i + 3].any():
                item["status"] = "follow_gap"
            elif not baseline[future].all():
                item["status"] = "follow_schedule"
            elif not np.isin(buzz[future], [0, 1]).all():
                item["status"] = "follow_invalid_buzz"
            else:
                run = first
                while run > 0 and deep[run - 1] and not gaps[run - 1]:
                    run -= 1
                age = min(i + 1 - run, 40)
                censored = age < 40 and (
                    run == 0 or gaps[run - 1] or not baseline[run - 1] or not isfinite(depth[run - 1])
                )
                d = depth[i] / 100
                delta = depth[i] - depth[i - 1]
                covariates = [
                    d, d*d, delta, depth[i] - depth[i - 4], abs(delta),
                    np.std(depth[first:i + 1]), effort[i], np.mean(effort[first:i + 1]),
                    age, int(censored), np.count_nonzero(flags), flags[9], flags[8],
                    9 - np.flatnonzero(flags)[-1], ordering,
                ]
                target = int(np.count_nonzero(buzz[future]))
                future_depth = depth[future]
                if (np.isfinite(future_depth) & (future_depth < 100)).any():
                    phase = "shallow"
                else:
                    phase = "deep" if np.isfinite(future_depth).all() else "unknown"
                item.update(status="scored", target=target, run=run, phase=phase)
                observed.append((item, covariates, float(stamp[first]), float(stamp[i + 3])))
    return details, observed


def estimate(training, test, y, train_dates):
    counts = Counter(train_dates)
    weight = np.array([1.0 / counts[g] for g in train_dates])
    center = weight @ training / weight.sum()
    deviation = training - center
    scale = np.sqrt(weight @ (deviation**2) / weight.sum())
    active = np.any(training != training[0], axis=0)
    school = deviation[:, active] / scale[active]
    test_school = (test[:, active] - center[active]) / scale[active]
    design = np.column_stack([np.ones(len(school)), school])
    ridge = np.column_stack([np.zeros(design.shape[1] - 1), np.eye(design.shape[1] - 1)])
    root_weight = np.sqrt(weight)
    design = np.vstack([root_weight[:, None] * design, ridge])
    y = np.r_[root_weight * y, np.zeros(ridge.shape[0])]
    fitted, *_ = np.linalg.lstsq(design, y, rcond=None)
    return np.clip(fitted[0] + test_school @ fitted[1:], 0, 3), float(fitted[-1]) if active[-1] else 0.0


def calculate(observed, key=date):
    by_group = defaultdict(list)
    for case in observed:
        by_group[key(case[0]["tag"])].append(case)
    results, predicted = {}, {}
    if len(by_group) < 2:
        return results, predicted
    for held in sorted(by_group):
        test_case = by_group[held]
        learn_case = [c for g in by_group if g != held for c in by_group[g]]
        x = np.array([c[1] for c in learn_case], dtype=float)
        z = np.array([c[1] for c in test_case], dtype=float)
        y = np.array([c[0]["target"] for c in learn_case])
        truth = np.array([c[0]["target"] for c in test_case])
        dates = [key(c[0]["tag"]) for c in learn_case]
        base, _ = estimate(x[:, :-1], z[:, :-1], y, dates)
        plus, effect = estimate(x, z, y, dates)
        base_loss = float(np.abs(truth - base).sum() / len(truth))
        plus_loss = float(np.abs(truth - plus).sum() / len(truth))
        results[held] = [len(test_case), base_loss, plus_loss, base_loss - plus_loss, effect]
        for case, a, b in zip(test_case, base, plus):
            item = case[0]
            predicted[item["tag"], item["index"]] = [float(a), float(b)]
    return results, predicted


def group_averages(stats):
    if stats:
        return np.mean([row[1:4] for row in stats.values()], axis=0).tolist()
    return None


def support(cases):
    by_date, by_target, runs = Counter(), Counter(), set()
    for item, _, _, _ in cases:
        by_date[date(item["tag"])] += 1
        by_target[item["target"]] += 1
        runs.add((item["tag"], item["run"]))
    return {
        "groups": dict(by_date), "targets": {str(y): by_target[y] for y in range(4)},
        "runs": len(runs),
        "adequate": (len(cases) >= 50 and sum(n >= 5 for n in by_date.values()) >= 5
                     and by_target[0] >= 10 and sum(by_target[y] for y in (1, 2, 3)) >= 10),
    }


def summarize(details, cases):
    stats, predicted = calculate(cases)
    overall = group_averages(stats)
    dropped = {}
    for group in stats:
        remaining = [case for case in cases if date(case[0]["tag"]) != group]
        dropped[group] = group_averages(calculate(remaining)[0])
    annual = calculate(cases, key=lambda tag: date(tag)[:4])[0]
    spaced = []
    for _, tag_cases in groupby(cases, key=lambda c: c[0]["tag"]):
        end = float("-inf")
        for case in tag_cases:
            if case[2] > end:
                spaced.append(case)
                end = case[3]
    spaced_stats = calculate(spaced)[0]
    generator = Random(20261226)
    ordered = [row[3] for row in stats.values()]
    bounds = None
    if ordered:
        n = len(ordered)
        samples = sorted(sum(ordered[generator.randrange(n)] for _ in range(n)) / n for _ in range(10000))
        bounds = [samples[249], samples[9749]]
    phases = defaultdict(Counter)
    by_outcome_date = defaultdict(list)
    for item in details:
        if item["status"] != "scored":
            continue
        zero = "zero" if item["target"] == 0 else "positive"
        phases[item["phase"]][zero] += 1
        key = item["tag"], item["index"]
        if key in predicted:
            item["predictions"] = predicted[key]
            item["errors"] = [abs(p - item["target"]) for p in predicted[key]]
            by_outcome_date[zero, date(item["tag"])].append(item["errors"])
    by_outcome = defaultdict(list)
    for (outcome, _), values in by_outcome_date.items():
        by_outcome[outcome].append(np.mean(values, axis=0))
    by_tag = {tag: dict(Counter(i["status"] for i in details if i["tag"] == tag)) for tag in TAGS}
    coverage = support(cases)
    passed = (coverage["adequate"] and overall[2] >= .05
              and sum(r[3] > 0 for r in stats.values()) * 2 > len(stats)
              and sum(r[4] > 0 for r in stats.values()) * 2 > len(stats)
              and all(v and v[2] > 0 for v in dropped.values()))
    return {
        "coverage": coverage, "dispositions": dict(Counter(i["status"] for i in details)),
        "per_tag": by_tag, "future_phase": dict(phases), "primary": overall, "groups": stats,
        "zero_positive_mae": {k: np.mean(v, axis=0).tolist() for k, v in by_outcome.items()},
        "deletion": dropped, "bootstrap": bounds, "years": annual, "year_mean": group_averages(annual),
        "disjoint": spaced_stats, "disjoint_mean": group_averages(spaced_stats),
        "disjoint_coverage": support(spaced),
        "verdict": "insufficient" if not coverage["adequate"] else "positive" if passed else "failed",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", type=Path, help="private output path")
    args = parser.parse_args()
    details, cases = read_cases(args.archive)
    print(json.dumps(summarize(details, cases), sort_keys=True))
    if args.details:
        args.details.write_text(json.dumps(details, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()