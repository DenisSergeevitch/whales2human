"""T03. How soon does the next call start after a call ends, by label?

Follows endings-floor-plan.md. All times are in seconds.
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

# source: (file column, label column, start column, highest gap column)
COLUMNS = {"dominica": ("REC", "Whale", "TsTo", 28), "birth": ("Recording", "SegmentWhale", "TfS", 39)}
HASHES = {
    "dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}


def calls(source, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")
    rec, who, at, n = COLUMNS[source]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            start = float(row[at])
            yield row[rec], row[who], start, start + sum(float(row[f"ICI{i}"]) for i in range(1, n + 1))


def intervals(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row[2:])
    out = []
    for v in groups.values():
        v.sort()
        out += [b[0] - a[1] for a, b in zip(v, v[1:]) if b[0] > a[0]]
    return sorted(out)


def report(source, path):
    rows = list(calls(source, path))
    print(f"{source}: {len(rows)} calls")
    for name, key in (("same label", lambda r: (r[0], r[1])), ("any label", lambda r: r[0])):
        xs = intervals(rows, key)
        tight = sum(0 <= x < .3 for x in xs)
        print(f"  {name}: {len(xs)} pairs, min {xs[0]:.3f}, 1st percentile {xs[len(xs) // 100]:.3f}, "
              f"overlaps {sum(x < 0 for x in xs)}, [0, 0.3) {tight} ({tight / len(xs):.2%}), "
              f"[0.3, 0.5) {sum(.3 <= x < .5 for x in xs)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in COLUMNS:
        parser.add_argument("--" + key, type=Path, metavar="CSV")
    args = vars(parser.parse_args())
    if not any(args.values()):
        parser.error("Provide at least one source. See experiments/README.md")
    for name, file in args.items():
        if file:
            report(name, file)
