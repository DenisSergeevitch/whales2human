"""Score the frozen T-2706 mirror audit using only the published derived rows."""

import csv
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import ceil, floor, isclose, isfinite
from random import Random
from subprocess import check_output

SOURCE = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/ship-passes/results/rows.csv"
DIGEST = "c081b667b1fd91f31209f56d4b1f687256a60271d04ce5fa19939108735ce115"
RECORDINGS = ("MC-2015", "MC-2016", "N-2015", "S-2015", "W-2015", "S-2016")
DIRECTIONS = ("after", "before")


def load():
    data = check_output(["git", "cat-file", "blob", SOURCE])
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Published CSV checksum differs from the plan")
    passages = {}
    counts = Counter()
    for row in csv.DictReader(data.decode("utf-8").splitlines()):
        recording = row["recording"]
        timestamp = datetime.strptime(row["closest_approach"], "%Y-%m-%dT%H:%M")
        week = int(row["week"])
        direction = row["direction"]
        counts[direction] += 1
        measured = (float(row["observed"]), float(row["expected"]))
        if (
            recording not in RECORDINGS
            or direction not in DIRECTIONS
            or timestamp.minute % 5
            or week != (timestamp - datetime(1970, 1, 1)).days // 7
            or not all(isfinite(value) and value >= 0 for value in measured)
        ):
            raise ValueError("Invalid row")
        _, sides = passages.setdefault((recording, timestamp), (week, {}))
        if direction in sides:
            raise ValueError("Duplicate passage direction")
        sides[direction] = measured
    if counts != {"after": 757, "before": 775}:
        raise ValueError("Unexpected directional counts")
    return passages


def totals(records):
    all_after, all_before, paired_after, paired_before = [], [], [], []
    for _, sides in records:
        if "after" in sides:
            all_after.append(sides["after"])
        if "before" in sides:
            all_before.append(sides["before"])
        if len(sides) == 2:
            paired_after.append(sides["after"])
            paired_before.append(sides["before"])
    return tuple(
        sum(row[index] for row in rows)
        for rows in (all_after, all_before, paired_after, paired_before)
        for index in (0, 1)
    )


def contrasts(pools):
    oa, ea, ob, eb, pa, qa, pb, qb = pools
    if min(ea, eb, qa, qb) <= 0:
        raise ZeroDivisionError("No positive expected aggregate for a direction")
    full = ob / eb - oa / ea
    same = pb / qb - pa / qa
    common = 2 * ((qa - pa) - (qb - pb)) / (qa + qb)
    membership, normalization = full - same, same - common
    if not isclose(full, membership + normalization + common, abs_tol=1e-12):
        raise ArithmeticError("Decomposition does not close")
    return full, same, common, membership, normalization


def print_counts(label, records):
    kinds = Counter(tuple(sorted(sides)) for _, sides in records)
    paired = kinds[DIRECTIONS]
    weeks = len({week for week, _ in records})
    only_after, only_before = kinds[("after",)], kinds[("before",)]
    print(f"{label}: {len(records)} passages, {weeks} weeks, {paired} paired, "
          f"{only_after} after-only, {only_before} before-only")


def print_scores(label, values):
    print(label + ": " + ", ".join(
        f"{name} {value * 100:+.3f} pp" for name, value in zip(
            ("D", "C", "P", "membership", "normalization"), values
        )
    ))


def main():
    passages = load()
    records = list(passages.values())
    primary = totals(records)
    print_counts("All", records)
    print(f"Full loss: after {(1 - primary[0] / primary[1]) * 100:+.3f}%, "
          f"before {(1 - primary[2] / primary[3]) * 100:+.3f}%")
    print_scores("Point", contrasts(primary))
    for recording in RECORDINGS:
        print_counts(recording, [
            row for key, row in passages.items() if key[0] == recording
        ])
        print_scores(f"Without {recording}", contrasts(totals(
            row for key, row in passages.items() if key[0] != recording
        )))

    weeks = sorted({week for week, _ in records})
    weekly = {week: [] for week in weeks}
    for week, sides in records:
        weekly[week].append((week, sides))
    busiest = max(weeks, key=lambda week: sum(len(sides) for _, sides in weekly[week]))
    print_scores(f"Without busiest week {busiest}", contrasts(totals(
        row for row in records if row[0] != busiest
    )))

    weekly_totals = [totals(weekly[week]) for week in weeks]
    rng = Random(54)
    draws = []
    for _ in range(4000):
        drawn = rng.choices(weekly_totals, k=len(weeks))
        try:
            draws.append(contrasts(tuple(map(sum, zip(*drawn)))))
        except ZeroDivisionError:
            continue
    n = len(draws)
    print(f"Bootstrap: {n} valid, {4000 - n} invalid")
    verdict = "uncertain"
    if n >= 3800:
        for label, values in zip(("D", "C", "P", "membership", "normalization"), zip(*draws)):
            ordered = sorted(values)
            low, high = ordered[floor(0.025 * n)], ordered[ceil(0.975 * n) - 1]
            print(f"{label} interval: {low * 100:+.3f} to {high * 100:+.3f} pp")
            if label == "membership":
                if low > 0.02 or high < -0.02:
                    verdict = "materially influential"
                elif low >= -0.02 and high <= 0.02:
                    verdict = "stable"
    print(f"Membership verdict: {verdict}")


if __name__ == "__main__":
    main()
