"""Recount the six-date decision by tracking the previous shifted row."""

import csv
import hashlib
import itertools
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

U = 200_000_000_000
TAGS = ("106a", "114b", "119a", "078a", "085a", "090a")


def quick(delay):
    return int(U // 4 < delay <= 2 * U)


def cases(path):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("Wrong input")
    recordings = defaultdict(list)
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if not rec.startswith(tuple("sw" + tag for tag in TAGS)):
                continue
            n = int(r["nClicks"])
            start = round(1e9 * float(r["TsTo"]))
            end = start + sum(
                max(0, round(float(r["ICI" + str(j)]) * 1e9)) for j in range(1, n)
            )
            if end > start:
                recordings[rec].append((200 * start, 200 * end, r["Whale"], i))
    for rec, rows in sorted(recordings.items()):
        left = min(x[0] for x in rows) - U
        final = max(x[1] for x in rows)
        width = final + U - left
        if width < 30 * U:
            continue
        for role in sorted({x[2] for x in rows}):
            starts = sorted(x[0] for x in rows if x[2] == role)
            intervals = list(itertools.pairwise(starts))
            for _, e, a, line in rows:
                if a == role or 2 * (final - e) < 7 * U:
                    continue
                for x, y in intervals:
                    if x <= e < y:
                        break
                else:
                    continue
                age = e - x
                donors = [
                    q - p - age
                    for p, q in intervals
                    if p != x and p + age < q and 2 * (final - p - age) >= 7 * U
                ]
                if not donors:
                    continue
                rotated, linear, masked = [], [], []
                joins = short = 0
                for k in range(200):
                    # Move each start forward. Identify the predecessor on the
                    # circle by the smallest backward distance, without moving E.
                    d = (5 * U * 200 + k * (width - 10 * U)) // 200
                    distance = [(b + d - e) % width for b in starts]
                    delay = min(x or width for x in distance)
                    result = quick(delay)
                    rotated.append(result)
                    back, b = min(((-x) % width, b) for x, b in zip(distance, starts))
                    clock = b + back
                    if b == starts[-1] and clock < left + width:
                        joins += result
                        short += result * all(
                            width + starts[0] - starts[-1] < q - p for p, q in intervals
                        )
                        if result and joins == 1 and "--examples" in sys.argv:
                            print(
                                rec,
                                line,
                                role,
                                k,
                                round(delay / U, 6),
                                round((width + starts[0] - starts[-1]) / U, 6),
                                round(min(q - p for p, q in intervals) / U, 6),
                            )
                        continue
                    linear.append(result)
                    if b == starts[-1] or 2 * (final - clock) < 7 * U:
                        continue
                    if any(
                        p != b and p + back < q and 2 * (final - p - back) >= 7 * U
                        for p, q in intervals
                    ):
                        masked.append(result)
                if not masked:
                    raise ValueError("Unexpected six-date abstention")
                yield (
                    rec[2:6],
                    quick(y - e),
                    mean(rotated),
                    mean(linear),
                    mean(masked),
                    mean(map(quick, donors)),
                    200 - len(linear),
                    joins,
                    short,
                    len(masked),
                    sum(masked),
                )


if __name__ == "__main__":
    data = list(cases(Path(sys.argv[1])))
    for tag in (*TAGS, "total"):
        rows = [r[1:] for r in data if tag == "total" or tag == r[0]]
        print(tag, len(rows), *[round(sum(col), 6) for col in zip(*rows)])
