"""Independently recount the printed pairs using intervals between mask endpoints."""

import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path
from statistics import mean

source = Path(__file__).resolve().parents[1] / "male-slow-clicks-events.tsv"
if (
    hashlib.sha256(source.read_bytes()).hexdigest()
    != "a94d1139a207525109c329b183a763bc681afed07439004411651a1a2ca286a1"
):
    raise ValueError("events digest")
data = defaultdict(list)
with source.open() as f:
    for r in csv.DictReader(f, delimiter="\t"):
        if r["stream"] == "real":
            loud = (
                1800 <= D(r["f_pk"]) <= 5500
                and D(r["f_c"]) >= D(".55")
                and D(r["f_vl"]) <= D(".25")
                and D(r["f_vh"]) <= D(".15")
                and D(r["dur25"]) <= 18
                and D(r["pk_pre"]) >= 8
            )
            data[r["date"]].append((D(r["t"]), D(r["az"]), loud))


def recount(day, q, b, sham, other):
    assert sham + D("60.5") <= q
    cones = [[], []]
    masks = set()
    known = set()
    for i, (start, direction) in enumerate(((q, b), (sham, other))):
        for t, az, loud in data[day]:
            offset = t - start
            if D("-40.5") <= offset < 20:
                if loud:
                    masks.add(offset)
                    if t < q:
                        known.add(offset)
                if abs(az - direction) % 360 <= 6 or abs(az - direction) % 360 >= 354:
                    cones[i].append(offset)

    def segment(side, left, right, blocked):
        cuts = sorted(
            {left, right}
            | {u for t in blocked for u in (t, t + D(".5")) if left < u < right}
        )
        count = duration = 0
        for a, end in pairwise(cuts):
            if all(a - t < 0 or a - t >= D(".5") for t in blocked):
                duration += end - a
                count += sum(a <= v < end for v in cones[side])
        return count, D(duration)

    halves = [segment(i, a, a + 10, masks)[0] for i in range(2) for a in (-20, -10)]
    parts = [segment(i, a, a + 20, masks) for i in range(2) for a in (-40, -20, 0)]
    rates = [n / t for n, t in parts]
    n, t = segment(1, 0, 20, known)
    basic = max(0, rates[1] - rates[4] + n / t)
    adjusted = max(0, basic - D(".15"))
    gap = rates[2] - basic
    error = abs(rates[2] - adjusted)
    return (
        halves,
        [*rates, basic, adjusted, gap, abs(gap), error, abs(gap) - error],
        parts,
    )


days = defaultdict(list)
checks = 0
exposure = []
for line in sys.stdin:
    if not line.startswith("pair "):
        continue
    _, arm, day, *fields = line.split()
    values = list(map(D, fields))
    halves, scores, parts = recount(day, *values[:4])
    assert halves == values[4:8]
    assert len(scores) == len(values[9:]) and all(
        abs(x - y) <= D(".00000051") for x, y in zip(scores, values[9:])
    )
    checks += 1
    if arm == "second":
        days[day].append(scores)
        exposure.append(parts[2][1])
        print(
            day,
            values[0],
            values[1],
            "post count/seconds",
            parts[2][0],
            parts[5][0],
            parts[2][1],
        )
assert checks == 90 and [len(days[k]) for k in sorted(days)] == [8, 1, 2]
print(
    "pairs checked",
    checks,
    "post seconds per side",
    sum(exposure),
    "minimum",
    min(exposure),
)
for j in range(8, 12):
    result = mean(mean(v[j] for v in group) for group in days.values())
    print(("residual", "base MAE", "adjusted MAE", "gain")[j - 8], f"{result:.6f}")
