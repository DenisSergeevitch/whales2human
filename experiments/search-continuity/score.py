"""Forecast the next marked mode from a completed minute of search history."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gzip
from hashlib import sha256
import heapq
import json
from pathlib import Path
import subprocess

REV = "4e9ffafd35d65e3a3d4099c6acf13de3d583d1b1"
EXTRACT = "experiments/dc-blackfish-audit/extract"
AUDIT = ("s2648r_audit_rc_buzz.csv.gz",
         "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d")
MINUTES = ("s2648r_mtabs_c2b.csv.gz",
           "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77")
GROUPS = (
    ("sw05_199a", "sw05_199b", "sw05_199c"), ("sw17_182a", "sw17_182b"),
    ("sw17_186a", "sw17_186b"), ("sw19_241a", "sw19_241b"),
    ("sw19_244a", "sw19_245a"), ("sw19_255b", "sw19_255c"),
    ("sw19_259a", "sw19_259b"),
)
CLASSES = ("BUZZ", "RC", "neither")
M = 60_000
K = 50
ROOT = Path(__file__).resolve().parents[2]


def read(pin):
    name, digest = pin
    blob = subprocess.check_output(["git", "show", f"{REV}:{EXTRACT}/{name}"], cwd=ROOT)
    if sha256(blob).hexdigest() != digest:
        raise ValueError(f"Unexpected extract digest: {name}")
    return csv.DictReader(gzip.decompress(blob).decode("utf-8").splitlines())


def finite(text):
    try:
        x = Decimal(text)
    except InvalidOperation:
        return None
    return x if x.is_finite() else None


def ticks(text):
    x = finite(text)
    return None if x is None else round(x * 1_000)


def union(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def clipped(runs, ends, lo, hi):
    spans = []
    for index in range(bisect_right(ends, lo), len(runs)):
        start, end = runs[index]
        if start >= hi:
            break
        spans.append((max(start, lo), min(end, hi)))
    return spans


def new_cases():
    groups = {tag: i for i, tags in enumerate(GROUPS) for tag in tags}
    counts = [Counter() for _ in GROUPS]
    marks = defaultdict(set)
    minute = defaultdict(list)
    for row in read(AUDIT):
        tag, label = row["ind"], row["label"]
        if tag not in groups:
            continue
        start, duration = ticks(row["sfromtot"]), ticks(row["duration"])
        if start is None or duration is None or duration <= 0:
            counts[groups[tag]]["invalid mark"] += 1
            continue
        if (start, start + duration) in marks[tag, label]:
            counts[groups[tag]]["duplicate mark"] += 1
        marks[tag, label].add((start, start + duration))
    for row in read(MINUTES):
        tag = row["ind"]
        if tag not in groups:
            continue
        start = ticks(row["sfromtot"])
        if start is None:
            counts[groups[tag]]["invalid minute time"] += 1
            continue
        minute[tag, start].append(finite(row["depth_mean"]))

    cases = []
    for tag, group in groups.items():
        times = sorted(t for name, t in minute if name == tag)
        rc, buzz = (union(marks[tag, label]) for label in ("RC", "BUZZ"))
        if not times or not (rc or buzz):
            counts[group]["missing tag"] += 1
        rc_starts, rc_ends = map(list, zip(*rc)) if rc else ([], [])
        buzz_starts, buzz_ends = map(list, zip(*buzz)) if buzz else ([], [])
        # Candidate boundaries come only from the preceding minute.
        for t in (start + M for start in times):
            old = minute.get((tag, t - 2 * M), [])
            recent = minute.get((tag, t - M), [])
            if len(old) != 1 or len(recent) != 1:
                counts[group]["missing or duplicate history"] += 1
                continue
            earlier, latest = old[0], recent[0]
            if earlier is None or latest is None or earlier < 0 or latest < 200:
                counts[group]["depth"] += 1
                continue
            history = clipped(rc, rc_ends, t - M, t)
            if len(history) < 2:
                counts[group]["fewer than two spans"] += 1
                continue
            if len(minute.get((tag, t), [])) != 1:
                counts[group]["missing or duplicate outcome minute"] += 1
                continue
            starts = [
                (start_list[index], label)
                for label, start_list in enumerate((buzz_starts, rc_starts))
                if (index := bisect_left(start_list, t)) < len(start_list)
                and start_list[index] < t + M
            ]
            starts.sort()
            if len(starts) == 2 and starts[0][0] == starts[1][0]:
                counts[group]["tied onset"] += 1
                continue
            lengths = [end - start for start, end in history]
            old_max = max((b - a for a, b in clipped(rc, rc_ends, t - 2 * M, t - M)),
                          default=0)
            buzz_count = bisect_left(buzz_starts, t) - bisect_left(buzz_starts, t - M)
            features = (latest, latest - earlier, sum(lengths), len(lengths),
                        t - history[-1][1], buzz_count, max(lengths), old_max)
            near = False
            label = 2
            if starts:
                when, label = starts[0]
                other_ends = rc_ends if label == 0 else buzz_ends
                i = bisect_left(other_ends, when - 1_000)
                near = i < len(other_ends) and other_ends[i] <= when + 1_000
            cases.append((group, tag, t, features, label, near))
    return cases, counts


def points(cases):
    # Store exact Manhattan coordinates in a shared integer unit.
    divisors = (100, 25, 60_000, 4, 15_000, 2, 20_000, 20_000)
    places = max((max(-x.as_tuple().exponent for x in row[3][:2])
                  for row in cases), default=0)
    multiplier = 60_000 * 10 ** max(0, places)
    return [
        (g, tag, t, tuple(int(x * (multiplier // d)) for x, d in zip(f, divisors)), y)
        for g, tag, t, f, y, _ in cases
    ]


def predictions(cases):
    rows = sorted(points(cases), key=lambda row: row[1:3])
    for group in range(len(GROUPS)):
        training = [(f, y) for g, _, _, f, y in rows if g != group]
        if len(training) < K:
            continue
        for g, tag, t, features, y in rows:
            if g != group:
                continue
            distances = [[], [], []]
            for i, (other, label) in enumerate(training):
                raw = tuple(abs(a - b) for a, b in zip(features, other))
                base = sum(raw[:6])
                distances[0].append((base, i, label))
                distances[1].append((base + raw[6], i, label))
                distances[2].append((base + raw[7], i, label))
            numerators = []
            for candidates in distances:
                votes = Counter(label for _, _, label in heapq.nsmallest(K, candidates))
                numerators.append(sum((votes[j] + 1 - (K + 3) * (j == y)) ** 2
                                      for j in range(3)))
            yield group, tag, t, y, tuple(numerators)


def aggregate(preds):
    by_group = defaultdict(list)
    for row in preds:
        by_group[row[0]].append(row)
    means = [None] * len(GROUPS)
    for group, rows in by_group.items():
        means[group] = tuple(Fraction(sum(col), len(rows) * (K + 3) ** 2)
                             for col in zip(*(row[-1] for row in rows)))
    pooled = tuple(sum(col) / len(col) for col in zip(*(x for x in means if x)))
    return by_group, means, pooled


def summary(main, clean):
    by_group, means, pooled = aggregate(main)
    clean_groups, _, clean_pooled = aggregate(clean)
    gains = [item[0] - item[1] for item in means if item is not None]
    omissions = [sum(gains[:i] + gains[i + 1:]) / (len(gains) - 1)
                 for i in range(len(gains))] if len(gains) >= 2 else []
    support = sum(len(x) >= 30 for x in by_group.values()) >= 5
    clean_support = sum(len(x) >= 30 for x in clean_groups.values()) >= 5
    gain = pooled[0] - pooled[1] if pooled else Fraction()
    stale_gain = pooled[2] - pooled[1] if pooled else Fraction()
    clean_gain = clean_pooled[0] - clean_pooled[1] if clean_pooled else Fraction()
    if not support or not clean_support:
        verdict = "INCONCLUSIVE"
    elif (gain >= Fraction(5, 1_000) and stale_gain > 0
          and sum(x > 0 for x in gains) >= 5 and min(omissions) > 0 and clean_gain > 0):
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    return dict(
        verdict=verdict, gain=float(gain), stale_gain=float(stale_gain),
        omission=[float(x) for x in omissions],
        clean_gain=float(clean_gain), clean_n=len(clean),
        clean_brier=list(map(float, clean_pooled)),
        clean_group_n=[len(clean_groups.get(g, [])) for g in range(len(GROUPS))],
        brier=list(map(float, pooled)), n=len(main),
        per_group=[
            dict(group=g + 1, n=len(by_group[g]),
                 classes=[sum(row[3] == label for row in by_group[g]) for label in range(3)],
                 brier=list(map(float, means[g])) if means[g] is not None else [])
            for g in range(len(GROUPS))
        ],
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--private-misses", type=Path,
                     help="write worse-than-baseline issue keys and exact losses to a new file")
    options = cli.parse_args()
    cases, exclusions = new_cases()
    standard = list(predictions(cases))
    boundary = list(predictions([row for row in cases if not row[-1]]))
    if options.private_misses is not None:
        with options.private_misses.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("group", "tag", "time_ms", "class", "base", "cue", "stale"))
            for group, tag, t, y, loss in standard:
                if loss[1] > loss[0]:
                    writer.writerow((group + 1, tag, t, CLASSES[y], *loss))
    report = summary(standard, boundary)
    report["exclusions"] = list(map(dict, exclusions))
    report["worse_than_baseline"] = sum(row[-1][1] > row[-1][0] for row in standard)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
