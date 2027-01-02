"""Audit the published sound-overlap result with equal UTC-group weights."""

from __future__ import annotations

import hashlib
import re
import sys
from bisect import bisect_left
from pathlib import Path
from statistics import fmean, median

EXPECTED_BLOB = "1ebe912a0219538752612a45de8be3960ac3ec37"
ROW = re.compile(
    r"^(\d{4}-\d{2}-\d{2}) (\d{4}-\d{2}-\d{2}) ([^ ]+) pp "
    r"\[\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+"
    r"([+-]?\d+(?:\.\d+)?)\s*\]$"
)


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def read(path: Path):
    data = path.read_bytes()
    if git_blob(data) != EXPECTED_BLOB:
        raise ValueError("unexpected sound-results.txt Git blob")
    rows = []
    for line in data.decode().splitlines():
        match = ROW.match(line)
        if match:
            rows.append(
                (
                    match.group(1),
                    match.group(2),
                    match.group(3).split(","),
                    tuple(map(float, match.groups()[3:])),
                )
            )
    tags = [tag for row in rows for tag in row[2]]
    if len(rows) != 23 or len(tags) != 32 or len(set(tags)) != 32:
        raise ValueError("expected 23 groups and 32 unique tags")
    return rows


def signed_sums(values):
    out = [0.0]
    for value in values:
        out = [old - value for old in out] + [old + value for old in out]
    return out


def main(path: str = "experiments/transit-dive-boundaries/sound-results.txt"):
    rows = read(Path(path))
    group = [fmean(row[3][column] for row in rows) for column in range(3)]
    expanded = [row for row in rows for _ in row[2]]
    tag = [fmean(row[3][column] for row in expanded) for column in range(3)]
    adjusted = [row[3][1] for row in rows]
    leave = [fmean(value for j, value in enumerate(adjusted) if j != i) for i in range(23)]

    left = signed_sums(adjusted[:11])
    right = sorted(signed_sums(adjusted[11:]))
    observed = sum(adjusted)
    extreme = sum(len(right) - bisect_left(right, observed - value - 1e-12) for value in left)
    total = 2 ** len(adjusted)

    print("Input Git blob", EXPECTED_BLOB)
    print("Groups, tags", len(rows), sum(len(row[2]) for row in rows))
    print("Group-equal original, adjusted, change (pp)", *[f"{x:.7f}" for x in group])
    print("Tag-equal original, adjusted, change (pp)", *[f"{x:.7f}" for x in tag])
    print("Adjusted group-equal minus tag-equal (pp)", f"{group[1] - tag[1]:.7f}")
    print("Delete one group min/max (pp)", f"{min(leave):.7f}", f"{max(leave):.7f}")
    print(
        "Median, positive, zero, negative",
        f"{median(adjusted):.7f}",
        sum(value > 0 for value in adjusted),
        sum(value == 0 for value in adjusted),
        sum(value < 0 for value in adjusted),
    )
    for start, end, tags, values in rows:
        if len(tags) > 1:
            print("Multi-tag", start, end, len(tags), f"{values[1]:.7f}")
    print("Exact one-sided sign-flip", extreme, total, f"{extreme / total:.12f}")
    print("Group-equal rule", "passes" if group[1] >= 2 and extreme / total < 0.05 else "does not pass")


if __name__ == "__main__":
    main(*sys.argv[1:])
