"""Score the frozen post-dive departure forecasts on the pinned S23 table."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import product
import json
from math import fsum, isfinite
import os
from pathlib import Path
from statistics import mean

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np


SHA256 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
TAGS = frozenset("sw05_196a sw08_152a sw09_141a sw09_142a sw09_153a "
                 "sw09_160a sw10_147a sw10_149a sw10_150a".split())


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def group(tag):
    return "sw10_149/150" if tag in ("sw10_149a", "sw10_150a") else tag[:-1]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("S23 input does not match the pinned SHA-256")
    records = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["tagid"]
            if tag in TAGS:
                records[tag].append((number(row["sfromtot"]), row["experiment"],
                                     number(row["depth"]), number(row["ODBA"]),
                                     number(row["buzz"])))
    if records.keys() != TAGS:
        raise ValueError("Missing planned tag")
    for rows in records.values():
        rows.sort(key=lambda row: row[0])
        times = [r[0] for r in rows]
        if not all(map(isfinite, times)) or len(set(times)) != len(times):
            raise ValueError("Nonfinite or duplicate tag clock")
    return records


def extract(records):
    ledger = []
    for tag, rows in sorted(records.items()):
        time, label, depth, odba, buzz = zip(*rows)
        adjacent = [False] + [
            abs(b - a - 60) <= 0.05 for a, b in zip(time, time[1:])
        ]
        first_other = next((j for j, name in enumerate(label) if name != "Baseline"), len(rows))
        for i in range(1, len(rows)):
            if not (label[i] == "Baseline" and isfinite(depth[i]) and depth[i] <= 10
                    and adjacent[i] and isfinite(depth[i - 1]) and depth[i - 1] > 10):
                continue
            item = dict(tag=tag, time=time[i], group=group(tag), status="excursion")
            ledger.append(item)
            j = i - 1
            while j > 0 and adjacent[j] and isfinite(depth[j - 1]) and depth[j - 1] > 10:
                j -= 1
            run = depth[j:i]
            if (j == 0 or not adjacent[j] or not isfinite(depth[j - 1])
                    or len(run) < 10 or max(run) < 100
                    or any(name != "Baseline" for name in label[j - 1:i + 1])):
                continue
            item["status"] = "run fields"
            if not (all(map(isfinite, odba[j:i])) and set(buzz[j:i]) <= {0, 1}):
                continue
            item["status"] = "follow-up"
            if i + 10 >= len(rows) or any(
                not adjacent[k] or label[k] != "Baseline" or not isfinite(depth[k])
                for k in range(i + 1, i + 11)
            ):
                continue
            item.update(
                status="scored",
                y=int(any(z > 10 for z in depth[i + 1:i + 11])),
                before_first_other=i + 10 < first_other,
                x=[depth[i], depth[i] - depth[i - 3], len(run), max(run), mean(run),
                   mean(odba[j:i]), sum(buzz[i - 5:i]), mean(buzz[j:i])],
            )
    return ledger


def predict(train, test):
    x = np.array([r["x"] for r in train])
    y = np.array([r["y"] for r in train])
    counts = Counter(r["group"] for r in train)
    weights = np.array([1 / counts[r["group"]] for r in train])
    centre = np.average(x, weights=weights, axis=0)
    scale = np.sqrt(np.average((x - centre) ** 2, weights=weights, axis=0))
    # Exact constant columns can acquire a tiny nonzero scale when averaged.
    varies = np.ptp(x, axis=0) != 0
    scale[~varies] = 1
    z = (x - centre) / scale
    test_z = (np.array([r["x"] for r in test]) - centre) / scale
    z[:, ~varies] = test_z[:, ~varies] = 0
    reference = float(np.average(y, weights=weights))
    estimates = []
    for width in (7, 8):
        v = z[:, :width]
        beta = np.linalg.solve(
            (v.T * weights) @ v + np.eye(width),
            (v.T * weights) @ (y - reference),
        )
        estimates.append(np.clip(reference + test_z[:, :width] @ beta, 0, 1).tolist())
    return reference, *estimates, float(beta[-1])


def folds(cases, by_year=False):
    bins = defaultdict(list)
    for item in cases:
        key = item["tag"][2:4] if by_year else item["group"]
        bins[key].append(item)
    if len(bins) < 2:
        return {}, [], []
    predictions = defaultdict(list)
    slopes = []
    for key, test in sorted(bins.items()):
        train = [r for name, rs in bins.items() if name != key for r in rs]
        reference, rival, expanded, slope = predict(train, test)
        slopes.append(slope)
        for r, b, a in zip(test, rival, expanded):
            predictions[r["group"]].append((r["tag"], r["time"], r["y"], reference, b, a))
    groups = {}
    for key, rows in sorted(predictions.items()):
        groups[key] = [len(rows), sum(r[2] for r in rows)] + [
            mean((r[j] - r[2]) ** 2 for r in rows) for j in (3, 4, 5)
        ]
    return groups, slopes, sorted(row for rows in predictions.values() for row in rows)


def losses(groups):
    return [mean(row[i] for row in groups.values()) for i in (2, 3, 4)] if groups else []


def gain(groups):
    values = losses(groups)
    return values[1] - values[2] if values else None


def run(ledger):
    cases = [r for r in ledger if r["status"] == "scored"]
    groups, slopes, predictions = folds(cases)
    if not groups:
        return {"verdict": "inconclusive", "dispositions": dict(Counter(r["status"] for r in ledger))}, []
    improvement = gain(groups)
    deltas = [g[3] - g[4] for g in groups.values()]
    sign_count = sum(
        fsum(s * d for s, d in zip(signs, deltas)) >= fsum(deltas) - 1e-12
        for signs in product((-1, 1), repeat=len(deltas))
    )
    omissions = {k: gain(folds([r for r in cases if r["group"] != k])[0]) for k in groups}
    pre = [r for r in cases if r["before_first_other"]]
    before = folds(pre)[0]
    years = folds(cases, by_year=True)[0]
    yes = sum(r["y"] for r in cases)
    negatives = sum(s < 0 for s in slopes)
    enough = len(cases) >= 30 and len(groups) >= 5 and min(yes, len(cases) - yes) >= 8
    supports = (
        improvement >= 0.01 and negatives > len(slopes) / 2
        and all(d is not None and d > 0 for d in omissions.values())
    )
    misses = [sum((r[j] >= 0.5) != bool(r[2]) for r in predictions) for j in (4, 5)]
    by_tag = defaultdict(Counter)
    for r in ledger:
        by_tag[r["tag"]][r["status"]] += 1
    summary = dict(
        dispositions=dict(Counter(r["status"] for r in ledger)), by_tag=by_tag,
        n=len(cases), positives=yes, groups=groups, losses=losses(groups), gain=improvement,
        negative_slopes=negatives, folds=len(slopes), sign_flip=[sign_count, 2 ** len(groups)],
        omissions=omissions, year_losses=losses(years), before_n=len(pre),
        before_groups=len(before), before_losses=losses(before), misses=misses,
        verdict=("supported" if supports else "failed") if enough else "inconclusive",
    )
    return summary, predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, help="private JSON ledger path")
    args = parser.parse_args()
    ledger = extract(load(args.input))
    summary, predictions = run(ledger)
    if args.details:
        args.details.write_text(
            json.dumps(dict(ledger=ledger, predictions=predictions, summary=summary)),
            encoding="utf-8",
        )
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
