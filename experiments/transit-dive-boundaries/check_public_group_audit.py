"""Independent Decimal/integer recount of the public UTC-group audit."""

from __future__ import annotations

import hashlib
import re
import sys
from decimal import Decimal
from pathlib import Path

EXPECTED_BLOB = "1ebe912a0219538752612a45de8be3960ac3ec37"
ROW = re.compile(
    r"^\d{4}-\d{2}-\d{2} \d{4}-\d{2}-\d{2} ([^ ]+) pp "
    r"\[\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+"
    r"([+-]?\d+(?:\.\d+)?)\s*\]$"
)
SCALE = Decimal("10000000")


def main(path: str = "experiments/transit-dive-boundaries/sound-results.txt"):
    data = Path(path).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != EXPECTED_BLOB:
        raise ValueError("unexpected input blob")

    rows = []
    for line in data.decode().splitlines():
        match = ROW.match(line)
        if match:
            tags = match.group(1).split(",")
            values = tuple(int(Decimal(text) * SCALE) for text in match.groups()[1:])
            rows.append((tags, values))
    tags = [tag for row in rows for tag in row[0]]
    if (len(rows), len(tags), len(set(tags))) != (23, 32, 32):
        raise ValueError("cohort guard failed")

    sums = [sum(row[1][column] for row in rows) for column in range(3)]
    expanded = [row for row in rows for _ in row[0]]
    tag_sums = [sum(row[1][column] for row in expanded) for column in range(3)]
    leave = [(sums[1] - row[1][1]) / Decimal(22) / SCALE for row in rows]

    group = [Decimal(value) / Decimal(23) / SCALE for value in sums]
    tag = [Decimal(value) / Decimal(32) / SCALE for value in tag_sums]
    print("Group-equal", *[f"{value:.12f}" for value in group])
    print("Tag-equal", *[f"{value:.12f}" for value in tag])
    print("Delete one", f"{min(leave):.12f}", f"{max(leave):.12f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
