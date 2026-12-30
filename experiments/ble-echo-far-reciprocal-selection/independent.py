"""Recount the 350 m primary comparison without the main implementation."""

import csv
import gzip
import hashlib
import io
import subprocess
from fractions import Fraction
from itertools import groupby

OBJECT = (
    "17a427defdd6b1d084c02b253203027dbef7eb91:"
    "experiments/two-landers/table.csv.gz"
)
DIGEST = "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"


def cents(value):
    return int(value.replace(".", ""))


def count():
    blob = subprocess.check_output(["git", "show", OBJECT])
    if hashlib.sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Input digest differs from the plan")
    rows = list(csv.reader(io.StringIO(gzip.decompress(blob).decode("ascii"))))
    if rows[0][6:10] != ["distance_384", "depth_384", "bearing_705", "distance_705"]:
        raise ValueError("Unexpected table columns")
    selectors = [[], []]
    for row in rows[1:]:
        first, second = cents(row[6]), cents(row[9])
        difference = first - second
        vote = 1 if difference > 35_000 else -1 if difference < -35_000 else 0
        for side, distance in enumerate((first, second)):
            if distance >= 500_000:
                selectors[side].append((row[1].split(".")[1][:8], row[0], vote))
    by_side = []
    for label, selection in zip(("384", "705"), selectors):
        by_date = {}
        tracks = 0
        for date, marks in groupby(sorted(selection), key=lambda mark: mark[0]):
            averages = []
            for _, track in groupby(marks, key=lambda mark: mark[1]):
                votes = [mark[2] for mark in track]
                averages.append(Fraction(sum(votes), len(votes)))
            by_date[date] = sum(averages) / len(averages)
            tracks += len(averages)
        votes = [mark[2] for mark in selection]
        print(
            f"{label} far: {len(votes)} windows, {tracks} tracks, {len(by_date)} dates; "
            f"+/-/0 {votes.count(1)}/{votes.count(-1)}/{votes.count(0)}"
        )
        by_side.append(by_date)
    a, b = by_side
    common = a.keys() & b.keys()
    both = sum(a[date] > 0 > b[date] for date in common)
    left, right = (sum(scores[date] for date in common) / len(common) for scores in by_side)
    print(f"Common dates: {len(common)}; scores {float(left):+.4f} / {float(right):+.4f}; both signs {both}/{len(common)}")


if __name__ == "__main__":
    count()
