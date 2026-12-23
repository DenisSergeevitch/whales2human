"""Compare W04 sharpness with an as-of recent-length forecast on S01."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from math import ceil, log, log1p, sqrt
from pathlib import Path
from random import Random
from statistics import mean, pstdev


SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}


@dataclass(frozen=True)
class Row:
    line: int
    role: str
    gaps: tuple
    marks: tuple


@dataclass(frozen=True)
class Case:
    day: str
    rec: str
    line: int
    context: tuple
    sharp: bool
    quick: bool | None
    seven: bool


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned S01 dialogue CSV")
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as stream:
        for line, record in enumerate(csv.DictReader(stream), 2):
            rec = record["REC"]
            if rec[:6] not in DATES:
                continue
            count = int(record["nClicks"])
            gaps = tuple(1000 * Decimal(record[f"ICI{i}"]) for i in range(1, count))
            if count < 1 or any(gap <= 0 for gap in gaps):
                raise ValueError(f"Invalid marks at line {line}")
            marks = tuple(accumulate(gaps, initial=1000 * Decimal(record["TsTo"])))
            groups[rec].append(Row(line, record["Whale"].strip(), gaps, marks))
    return groups


def histories(rows, onset, timeout):
    proxies = []
    for row in rows:
        start = row.marks[0]
        if not onset - 30000 <= start < onset:
            continue
        visible = bisect_left(row.marks, onset)
        if onset - row.marks[visible - 1] >= timeout:
            proxies.append((row, visible))
    return proxies


def cohort(groups, timeout=500, fifth=False):
    cases = []
    flows = defaultdict(Counter)
    for rec, rows in sorted(groups.items()):
        day = DATES[rec[:6]]
        counts = flows[day]
        clock = sorted((t, row.line) for row in rows for t in row.marks)
        times = [t for t, _ in clock]
        for row in rows:
            counts["input"] += 1
            if not row.role or len(row.marks) < 4:
                counts["incomplete"] += 1
                continue
            a, b, c = row.gaps[:3]
            if min(a, b) < 220 or not 15 <= c < 160:
                counts["outside_W04"] += 1
                continue
            if fifth and len(row.marks) < 5:
                counts["no_fifth"] += 1
                continue
            prefix = row.marks[:5 if fifth else 4]
            if any(line != row.line for t in prefix
                   for _, line in clock[bisect_left(times, t - 2):
                                        bisect_right(times, min(prefix[-1], t + 2))]):
                counts["competing"] += 1
                continue
            all_prior = histories(rows, row.marks[0], timeout)
            same = [(prior, n) for prior, n in all_prior if prior.role == row.role]
            if not same:
                counts["no_same_history"] += 1
                continue
            latest = max(prior.marks[0] for prior, _ in same)
            latest_counts = [n for prior, n in same if prior.marks[0] == latest]
            if len(latest_counts) != 1:
                counts["tied_history"] += 1
                continue
            counts["history_instances"] += len(all_prior)
            counts["resuming_instances"] += sum(n < len(prior.marks) for prior, n in all_prior)
            counts["score"] += 1
            context = (log(a), log(b), log1p(len(same)), log1p(len(all_prior)),
                       latest_counts[0] >= 7, mean(n >= 7 for _, n in same),
                       mean(n >= 7 for _, n in all_prior))
            quick = row.gaps[3] < 130 if fifth else None
            cases.append(Case(day, rec, row.line, context, 6 * c < a + b, quick, len(row.marks) >= 7))
    return cases, flows


def solve(matrix, rhs):
    """Eliminate a positive definite ridge system."""
    augmented = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for j, row in enumerate(augmented):
        pivot = row[j]
        for k in range(j, len(row)):
            row[k] /= pivot
        for below in augmented[j + 1:]:
            factor = below[j]
            for k in range(j, len(row)):
                below[k] -= factor * row[k]
    result = [0.] * len(rhs)
    for i in reversed(range(len(rhs))):
        row = augmented[i]
        result[i] = row[-1] - sum(row[j] * result[j] for j in range(i + 1, len(rhs)))
    return result


def predict(training, testing, add_sharp):
    def features(case):
        extra = () if case.quick is None else (case.quick,)
        extra += (case.sharp,) if add_sharp else ()
        return case.context + extra

    inputs = [features(case) for case in training]
    centers = [mean(col) for col in zip(*inputs)]
    scales = [pstdev(col) or 1 for col in zip(*inputs)]

    def standard(row):
        return [(x - m) / s for x, m, s in zip(row, centers, scales)]

    design = list(zip(*(standard(row) for row in inputs)))
    target = [case.seven for case in training]
    intercept = mean(target)
    matrix = [[sum(a * b for a, b in zip(left, right)) + (i == j)
               for j, right in enumerate(design)] for i, left in enumerate(design)]
    rhs = [sum(x * (y - intercept) for x, y in zip(col, target)) for col in design]
    coefficients = solve(matrix, rhs)
    return [min(1, max(0, intercept + sum(x * w for x, w in zip(standard(features(case)), coefficients))))
            for case in testing]


def folds(cases):
    result = {}
    for day in sorted({case.day for case in cases}):
        training = [case for case in cases if case.day != day]
        testing = [case for case in cases if case.day == day]
        if training:
            result[day] = list(zip(testing, predict(training, testing, False),
                                   predict(training, testing, True)))
    return result


def losses(entries):
    return tuple(mean((entry[i] - entry[0].seven)**2 for entry in entries) for i in (1, 2))


def assess(label, cases, flows, details=False):
    split = folds(cases)
    print(f"\n{label}")
    for day, counts in sorted(flows.items()):
        print("flow", day, *[f"{key}={value}" for key, value in sorted(counts.items())])
    if not split:
        print("UNRESOLVED: fewer than two scoreable dates")
        return
    pairs = []
    for day, entries in split.items():
        a, b = losses(entries)
        pairs.append((a, b))
        sharp = sum(c.sharp for c, _, _ in entries)
        sevens = sum(c.seven for c, _, _ in entries)
        print(f"date {day} n={len(entries)} sharp={sharp} seven={sevens} "
              f"baseline={a:.9f} cue={b:.9f} gain={a-b:+.9f}")
        if details:
            for c, base, cue in entries:
                errors = [("false_alarm" if p >= .5 else "miss") if (p >= .5) != c.seven
                          else "correct" for p in (base, cue)]
                print(f"case {c.rec} {c.line} {int(c.sharp)} {c.quick} {int(c.seven)} "
                      f"{base:.9f} {cue:.9f} {' '.join(errors)}")
    a, b = map(mean, zip(*pairs))
    pooled = losses([entry for entries in split.values() for entry in entries])
    print(f"equal_date {a:.9f} {b:.9f} {a-b:+.9f}")
    print(f"pooled {pooled[0]:.9f} {pooled[1]:.9f} {pooled[0]-pooled[1]:+.9f}")
    if label != "primary":
        return
    gains = [a - b for a, b in pairs]
    rng = Random(4031)
    draws = sorted(mean(rng.choices(gains, k=len(gains))) for _ in range(10000))
    low, high = (draws[ceil(p * len(draws)) - 1] for p in (.025, .975))
    dominant = min(split, key=lambda d: (-len(split[d]), d))
    dropped = folds([c for c in cases if c.day != dominant])
    refit = mean(a-b for a, b in map(losses, dropped.values())) if dropped else float("nan")
    support = len(split) >= 4 and sum(c.sharp for c in cases) >= 20 and sum(c.seven for c in cases) >= 20
    verdict = "UNRESOLVED"
    if support and a-b >= .005 and low > 0 and refit > 0:
        verdict = "HOLDS"
    elif support and a-b <= 0:
        verdict = "FAILS"
    print(f"bootstrap {low:+.9f} {high:+.9f}; omit_refit {dominant} {refit:+.9f}; {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    groups = load(args.source)
    assess("primary", *cohort(groups), args.cases)
    assess("history_timeout_1000ms", *cohort(groups, timeout=1000), args.cases)
    assess("click_five_secondary", *cohort(groups, fifth=True), args.cases)


if __name__ == "__main__":
    main()
