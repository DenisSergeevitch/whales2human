#!/usr/bin/env python3
"""Do the two draws of a level differ by more than their study seeds would give?

By the supervisor, after the results were seen; not in the plan. It reads between.txt
only and runs no study.

Draw a and draw b of a level differ in two things: which hunts are locked, and the
seeds of the 2,000 studies. If the locks did not matter, the two counts would be two
samples of one rate, and their difference would seldom be more than 1.96 times

    sqrt(2 * n * p * (1 - p))      with p = (ka + kb) / (2 * n)

which is the spread of a difference of two counts of n studies at that one rate. This file prints
that ratio for each comparison, size and level, and how many of them are at or over
1.96. About 1 in 20 would be, from the seeds alone. The comparisons of one cell are
read on the same 2,000 studies, so the pairs are not 90 separate trials: one unusual
batch of studies can mark several comparisons at once. A mark cannot say whether the
locks or the seeds made the difference, and the count is a description, not a test.

Each line also gives the two draws added together, of 4,000 studies, with a Wilson
interval at z = 1.96 and the bench's word for it. That is the reading under which
the two draws are two samples of one rate.

It prints and writes nothing:

    python3 -I -B experiments/tag-world-between/draws.py | diff experiments/tag-world-between/draws.txt -
"""
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 2000
ORDER = ("Zb", "Zf", "Zs", "Zt", "Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr")
LEVELS = (25, 50, 75)


def read_cells(text):
    cells = {}
    current = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:])
            current = (fields["world"], int(fields["size"]))
            if int(fields["studies"]) != N:
                raise SystemExit(f"{current}: not {N} studies")
            cells[current] = {}
        elif line.startswith("READ "):
            current = None
        elif current is not None:
            found = re.match(r"^(\w+) (\d+)/(\d+) ", line)
            if found and found.group(1) in ORDER:
                if int(found.group(3)) != N:
                    raise SystemExit(f"{current} {found.group(1)}: not of {N}")
                cells[current][found.group(1)] = int(found.group(2))
    return cells


def ratio(ka, kb, n=N):
    p = (ka + kb) / (2 * n)
    spread = math.sqrt(2 * n * p * (1 - p))
    return (ka - kb) / spread


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def word(k, n, rate=0.05):
    low, high = wilson(k, n)
    if low > rate:
        return "too-generous"
    if high < rate:
        return "too-strict"
    return "holds"


def main():
    cells = read_cells((HERE / "between.txt").read_text())
    lines = ["tag-world-between draws"]
    for size in (7, 29):
        over = 0
        pairs = 0
        for comp in ORDER:
            for level in LEVELS:
                try:
                    ka = cells[(f"L{level}a", size)][comp]
                    kb = cells[(f"L{level}b", size)][comp]
                except KeyError:
                    raise SystemExit(f"missing: size {size} {comp} level {level}")
                r = ratio(ka, kb)
                pairs += 1
                mark = ""
                if abs(r) >= 1.96:
                    over += 1
                    mark = " over"
                low, high = wilson(ka + kb, 2 * N)
                lines.append(
                    f"size={size} {comp} level={level} a={ka} b={kb} difference={ka - kb} ratio={r:.3f}{mark} "
                    f"together={ka + kb}/{2 * N} Wilson {100 * low:.2f}-{100 * high:.2f} {word(ka + kb, 2 * N)}"
                )
        lines.append(f"SUMMARY size={size} pairs={pairs} at_or_over_1.96={over}")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
