"""Replay the first-short-gap order audit on the three published W03 changes."""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAIRS = "72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4"
MAY = "8f3c8c43e0c4fa672f9eeb92f779effe5d84e0d3e6abd55e12238f6735043284"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MARCH_ROWS = {1784: "sw085a002_9376", 1917: "sw085a003_20590"}
ERROR = 2  # ms per mark, sensitivity scenario


def read_pinned(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected input version: {path.name}")
    return data.decode("utf-8-sig")


def march_trains(path):
    rows = csv.DictReader(read_pinned(path, S01).splitlines())
    calls = {}
    for i, row in enumerate(rows, 2):
        earlier = i if i in MARCH_ROWS else i - 1
        if earlier not in MARCH_ROWS:
            continue
        if row["REC"] != MARCH_ROWS[earlier] or int(row["nClicks"]) != 5:
            raise ValueError(f"Unexpected recording or click count for row {i}")
        calls[i] = row["Whale"], tuple(accumulate(
            (1000 * Q(row[f"ICI{j}"]) for j in range(1, 5)),
            initial=1000 * Q(row["TsTo"]),
        ))
    result = {}
    for i in MARCH_ROWS:
        role_a, a = calls[i]
        role_b, b = calls[i + 1]
        if role_a == role_b or a[0] >= b[0]:
            raise ValueError(f"Unexpected role or order at row {i}")
        result[str(i)] = a, b
    return result


def may_trains():
    page = read_pinned(ROOT / "theories/failed/may-deadline.md", MAY)
    trains = []
    for role in ("Earlier", "Later"):
        marks = re.search(rf"^\| {role} \| ([^|]+)\|", page, re.M)[1]
        trains.append(tuple(Q(int(t.replace(",", "")), 60)
                            for t in marks.split("·")))
    return tuple(trains)


def split(train, allowance):
    gaps = tuple(y - x for x, y in pairwise(train))
    if not all(200 - allowance <= g <= 320 + allowance for g in gaps[:2]):
        return False
    if not all(100 - allowance <= g <= 200 + allowance for g in gaps[2:]):
        return False
    # Perturbing each endpoint by ERROR can change each two-gap span by
    # 2 * ERROR. Relax the ratio inequality by both span allowances.
    return 5 * (train[2] - train[0]) - 7 * (train[4] - train[2]) >= -12 * allowance


def margins(a, b):
    return b[3] - a[3], b[2] - a[3], b[3] - a[2] - 200


def allocations(a, b):
    marks = sorted(a + b)
    if marks[0] + 2 * ERROR >= marks[1]:
        raise ValueError("Earliest track could change under mark-error allowance")
    for later in combinations(range(1, 10), 5):
        first = tuple(t for i, t in enumerate(marks) if i not in later)
        second = tuple(marks[i] for i in later)
        if split(first, 2 * ERROR) and split(second, 2 * ERROR):
            yield margins(first, second)


def pretty(values):
    return ", ".join(f"{float(v):+.3f}" for v in values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path)
    args = parser.parse_args()

    opportunities = list(csv.DictReader(read_pinned(
        ROOT / "experiments/paired-starts.csv", PAIRS).splitlines()))
    cases = [row for row in opportunities if row["both_split"] == "1"]
    print(f"Published opportunities: {len(opportunities)}; selected switches: {len(cases)}")
    print("Margins in ms: B4-A4, B3-A4, B4-(A3+200 ms)")
    trains = march_trains(args.s01) if args.s01 else {}
    trains["A6"] = may_trains()
    for row in cases:
        label = f"{row['date']} {row['earlier']}/{row['later']}"
        if row["earlier"] not in trains:
            print(f"{label}: abstain (S01 CSV not supplied)")
            continue
        a, b = trains[row["earlier"]]
        if row["earlier"] != "A6" and abs(b[0] - a[0] - Q(row["lag_ms"])) > Q("0.001"):
            raise ValueError(f"Unexpected annotated lag: {label}")
        if not (split(a, 0) and split(b, 0)):
            raise ValueError(f"Published grouping is not a strict split: {label}")
        by_margin = tuple(zip(*allocations(a, b)))
        print(f"{label}: annotated {pretty(margins(a, b))}; "
              f"{len(by_margin[0])}/126 relaxed assignments")
        for column, values in enumerate(by_margin, 1):
            print(f"  {column}: [{pretty((min(values) - 2 * ERROR, max(values) + 2 * ERROR))}]")


if __name__ == "__main__":
    main()
