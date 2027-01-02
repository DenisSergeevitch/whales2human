"""Recount from target keys, using integer half steps and explicit weights."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
assert (
    hashlib.sha256(path.read_bytes()).hexdigest()
    == "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5"
)
starts, bearings = {}, {}
for line in (here / "inputs.sha256").read_text().splitlines():
    sha, src = line.split()
    if "/" not in src:
        continue
    f = here.parent / "whale-minutes" / src
    assert hashlib.sha256(f.read_bytes()).hexdigest() == sha
    with gzip.open(f, "rt") as source:
        for x in csv.DictReader(source):
            key = f.name.split(".")[0], x["recording"], x["whale"]
            if "first" in x:
                starts[key] = int(x["first"])
            elif x["bearing"] and int(x["clicks"]) >= 12:
                bearings[key, int(x["minute"])] = int(x["bearing"].replace(".", ""))

items = []
with path.open() as sheet:
    for row in csv.DictReader(sheet):
        if (
            row["y"] not in ("0", "1")
            or sum(bool(row[k]) for k in ("plus", "minus")) != 1
        ):
            continue
        rec, t, b = row["rec"], row["file"], row["B"]
        m = int(row["m"])
        a = row["minus"] + row["plus"]
        if any(starts.get((rec, t, k), 10**6) + 90 > 60 * m for k in (a, b)):
            continue
        d = bearings[(rec, t, b), m + 3] - bearings[(rec, t, b), m + 2]
        if abs(d) > 1800:
            d += 3600 if d < 0 else -3600
        assert d and int(d > 0) == int(row["y"])
        items.append((rec, t, row["block"], d, float(row["motion"]), float(row["cue"])))

dates = defaultdict(set)
count = Counter()
for rec, t, block, *_ in items:
    dates[block].add(t[:8])
    count[t[:8]] += 1


def limits(n, level):
    # Each half-tenth between consecutive cuts represents all rates in that cell.
    grid = range(1 - 2 * n, 2 * n, 2) if n else [0]
    totals = defaultdict(Counter)
    for rec, t, block, d, p, q in items:
        weight = 1 / (len(dates) * len(dates[block]) * count[t[:8]])
        for i in grid:
            totals[(rec, t)[:level]][i] += weight * (p - q) * (p + q - 2 * (2 * d > i))
    return tuple(sum(fn(x.values()) for x in totals.values()) for fn in (min, max))


print(len(items), "scores", len(count), "dates", len(dates), "blocks")
for n in (0, 4, 5, 20):
    for level in (0, 1, 2):
        print(
            n / 10,
            ("panel", "deployment", "file")[level],
            *(f"{v:+.6f}" for v in limits(n, level)),
        )
print(
    "first radius in tenths",
    next((n for n in range(101) if limits(n, 2)[1] >= 0.01), None),
)
