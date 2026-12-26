"""Score the frozen S23 buzz-adjacency forecast."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from statistics import mean, pstdev

import numpy as np

DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
GROUPS = {
    "sw05_196a": "2005-196",
    **dict.fromkeys(("sw05_199a", "sw05_199b", "sw05_199c"), "2005-199"),
    "sw08_152a": "2008-152", "sw09_141a": "2009-141",
    "sw09_142a": "2009-142", "sw09_153a": "2009-153",
    "sw09_160a": "2009-160", "sw10_147a": "2010-147",
    **dict.fromkeys(("sw10_149a", "sw10_150a"), "2010-149/150"),
}


def number(value):
    try:
        value = float(value)
    except ValueError:
        return None
    return value if np.isfinite(value) else None


def read_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S23 input hash mismatch")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = row["tagid"]
            clock = number(row["sfromtot"])
            if tag not in GROUPS or clock is None:
                raise ValueError("Unknown tag or invalid clock")
            tags[tag].append((clock, row["experiment"], number(row["depth"]),
                              number(row["ODBA"]), number(row["buzz"])))
    for records in tags.values():
        records.sort(key=lambda row: row[0])
        if len({row[0] for row in records}) != len(records):
            raise ValueError("Duplicate tag timestamp")
    return tags


def signature(bits):
    last = max((index for index, bit in enumerate(bits) if bit), default=-1)
    return sum(bits), bits[-2], bits[-1], last


def adjacency(bits):
    return sum(left * right for left, right in zip(bits, bits[1:]))


def step(previous, current):
    return abs(current[0] - previous[0] - 60) <= 0.05


def deep(row):
    return row[1] == "Baseline" and row[2] is not None and row[2] >= 100


def select(tags):
    arrangements = defaultdict(list)
    for bits in product((0, 1), repeat=10):
        arrangements[signature(bits)].append(adjacency(bits))
    details = []
    cases = []
    for tag, rows in sorted(tags.items()):
        start = 0
        for i, row in enumerate(rows):
            if not deep(row):
                continue
            if not i or not deep(rows[i - 1]) or not step(rows[i - 1], row):
                start = i
            age = min(i - start + 1, 40)
            censor = int(age < 40 and (
                start == 0 or not step(rows[start - 1], rows[start])
                or rows[start - 1][1] != "Baseline" or rows[start - 1][2] is None
            ))
            detail = {"tag": tag, "index": i, "time": row[0]}
            details.append(detail)
            if i - start < 9:
                detail["status"] = "incomplete_history"
                continue
            history = rows[i - 9:i + 1]
            if any(r[3] is None or r[4] not in (0, 1) for r in history):
                detail["status"] = "invalid_history"
                continue
            bits = [int(r[4]) for r in history]
            key = signature(bits)
            allowed = arrangements[key]
            if min(allowed) == max(allowed):
                detail["status"] = "forced_positive" if key[0] else "no_past_marks"
                continue
            follow = rows[i + 1:i + 4]
            if len(follow) != 3:
                detail["status"] = "follow_absent"
            elif not all(step(a, b) for a, b in zip([row] + follow, follow)):
                detail["status"] = "follow_gap"
            elif any(r[1] != "Baseline" for r in follow):
                detail["status"] = "follow_schedule"
            elif any(r[4] not in (0, 1) for r in follow):
                detail["status"] = "follow_invalid_buzz"
            else:
                depth = [r[2] for r in history]
                delta = depth[-1] - depth[-2]
                feature = [depth[-1] / 100, (depth[-1] / 100) ** 2,
                           delta, depth[-1] - depth[-5], abs(delta),
                           pstdev(depth), row[3], mean(r[3] for r in history),
                           age, censor, key[0], key[2], key[1], 9 - key[3],
                           adjacency(bits) - mean(allowed)]
                target = int(sum(r[4] for r in follow))
                phase = "deep" if all(r[2] is not None for r in follow) else "unknown"
                if any(r[2] is not None and r[2] < 100 for r in follow):
                    phase = "shallow"
                detail.update(status="scored", target=target, run=start, phase=phase)
                cases.append((detail, feature, history[0][0], follow[-1][0]))
    return details, cases


def fit(training, testing, targets, weights):
    center = np.average(training, weights=weights, axis=0)
    scale = np.sqrt(np.average((training - center)**2, weights=weights, axis=0))
    constant = np.ptp(training, axis=0) == 0
    scale[constant] = 1
    fitted = (training - center) / scale
    future = (testing - center) / scale
    fitted[:, constant] = future[:, constant] = 0
    design = np.column_stack((np.ones(len(fitted)), fitted))
    penalty = np.eye(design.shape[1])
    penalty[0, 0] = 0
    coefficients = np.linalg.solve(design.T @ (design * weights[:, None]) + penalty,
                                   design.T @ (weights * targets))
    predictions = np.clip(coefficients[0] + future @ coefficients[1:], 0, 3)
    return predictions, float(coefficients[-1])


def folds(cases, annual=False):
    groups = np.array([GROUPS[c[0]["tag"]][:4] if annual else GROUPS[c[0]["tag"]]
                       for c in cases])
    counts = Counter(groups)
    if len(counts) < 2:
        return {}, {}
    features = np.array([c[1] for c in cases], dtype=float)
    targets = np.array([c[0]["target"] for c in cases], dtype=float)
    weight = np.array([1 / counts[group] for group in groups])
    metrics, predictions = {}, {}
    for group in sorted(counts):
        test = groups == group
        errors = []
        outputs = []
        for width in (features.shape[1] - 1, features.shape[1]):
            p, slope = fit(features[~test, :width], features[test, :width],
                           targets[~test], weight[~test])
            outputs.append(p)
            errors.append(float(np.mean(abs(targets[test] - p))))
        metrics[group] = [counts[group], *errors, errors[0] - errors[1], slope]
        for index, pair in zip(np.flatnonzero(test), zip(*outputs)):
            detail = cases[index][0]
            predictions[detail["tag"], detail["index"]] = list(map(float, pair))
    return metrics, predictions


def disjoint(cases):
    result = []
    ends = {}
    for case in cases:
        tag = case[0]["tag"]
        if case[2] > ends.get(tag, -float("inf")):
            result.append(case)
            ends[tag] = case[3]
    return result


def aggregate(metrics):
    return [mean(row[i] for row in metrics.values()) for i in (1, 2, 3)] if metrics else None


def coverage(cases):
    groups = Counter(GROUPS[case[0]["tag"]] for case in cases)
    targets = Counter(case[0]["target"] for case in cases)
    return {
        "groups": dict(groups), "targets": {str(i): targets[i] for i in range(4)},
        "runs": len({(case[0]["tag"], case[0]["run"]) for case in cases}),
        "adequate": (len(cases) >= 50 and sum(n >= 5 for n in groups.values()) >= 5
                     and targets[0] >= 10 and len(cases) - targets[0] >= 10),
    }


def summarize(details, cases):
    metrics, forecasts = folds(cases)
    primary = aggregate(metrics)
    variations = {group: aggregate(folds([c for c in cases if GROUPS[c[0]["tag"]] != group])[0])
                  for group in metrics}
    annual, _ = folds(cases, annual=True)
    separated = disjoint(cases)
    separate_metrics, _ = folds(separated)
    group_differences = [row[3] for row in metrics.values()]
    bounds = None
    if group_differences:
        rng = random.Random(20261226)
        size = len(group_differences)
        draws = sorted(mean(group_differences[rng.randrange(size)] for _ in range(size))
                       for _ in range(10_000))
        bounds = [draws[249], draws[9749]]
    per_tag = defaultdict(Counter)
    phases = defaultdict(Counter)
    outcomes = defaultdict(lambda: defaultdict(list))
    for detail in details:
        per_tag[detail["tag"]][detail["status"]] += 1
        if detail["status"] != "scored":
            continue
        target = detail["target"]
        sign = "positive" if target else "zero"
        phases[detail["phase"]][sign] += 1
        key = (detail["tag"], detail["index"])
        if key in forecasts:
            detail["predictions"] = forecasts[key]
            detail["errors"] = [abs(target - p) for p in forecasts[key]]
            outcomes[sign][GROUPS[detail["tag"]]].append(detail["errors"])
    by_outcome = {}
    for sign, by_group in outcomes.items():
        by_outcome[sign] = [mean(mean(pair[i] for pair in pairs) for pairs in by_group.values())
                            for i in (0, 1)]
    support = coverage(cases)
    positive = (support["adequate"] and primary[2] >= 0.05
                and sum(row[3] > 0 for row in metrics.values()) > len(metrics) / 2
                and sum(row[4] > 0 for row in metrics.values()) > len(metrics) / 2
                and all(value is not None and value[2] > 0 for value in variations.values()))
    return {
        "coverage": support, "dispositions": dict(Counter(row["status"] for row in details)),
        "per_tag": {tag: dict(per_tag[tag]) for tag in GROUPS}, "future_phase": dict(phases),
        "primary": primary, "groups": metrics, "zero_positive_mae": by_outcome,
        "deletion": variations, "bootstrap": bounds,
        "years": annual, "year_mean": aggregate(annual),
        "disjoint": separate_metrics, "disjoint_mean": aggregate(separate_metrics),
        "disjoint_coverage": coverage(separated),
        "verdict": "insufficient" if not support["adequate"] else "positive" if positive else "failed",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", type=Path, help="private output path")
    args = parser.parse_args()
    details, cases = select(read_rows(args.archive))
    print(json.dumps(summarize(details, cases), sort_keys=True))
    if args.details:
        args.details.write_text(json.dumps(details, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()