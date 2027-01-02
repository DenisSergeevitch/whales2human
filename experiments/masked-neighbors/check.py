"""T-2878. Audit paired window losses. No libraries outside Python required."""

import csv
from pathlib import Path
from statistics import mean
from random import Random

with Path(__file__).with_name("losses.csv").open() as stream:
    rows = list(csv.DictReader(stream))
collections = sorted({r["collection"] for r in rows})
for name in ["all"] + collections:
    group = [r for r in rows if name == "all" or r["collection"] == name]
    scores = [
        mean(float(r[k]) for r in group)
        for k in ("net", "neighbors", "median", "reassigned")
    ]
    exact = [sum(int(r[k]) for r in group) for k in ("net_exact", "neighbors_exact")]
    print(name, len(group), [round(x, 2) for x in scores], exact)
    matched = [r for r in group if r["within"]]
    if matched:
        print(
            "  same recording",
            len(matched),
            *[round(mean(float(r[k]) for r in matched), 2) for k in ("net", "within")],
        )
    if name == "all":
        assert len(group) == 836 and len(matched) == 611 and exact == [130, 190]
        assert [round(x, 2) for x in scores] == [80.62, 67.30, 113.65, 88.73]

gaps = []
for name in collections:
    delta = mean(
        float(r["net"]) - float(r["neighbors"]) for r in rows if r["collection"] != name
    )
    gaps.append(delta)
    print("Omit", name, round(delta, 2))
print("Range in ms", round(min(gaps), 2), round(max(gaps), 2))
assert min(gaps) > 0

# Independent reconstruction from the human-readable decoded sequences.
from math import exp, log, floor
from statistics import median, stdev
from collections import defaultdict


def resample(values, size):
    out = []
    for i in range(size):
        x = i * (len(values) - 1) / (size - 1)
        lo = floor(x)
        out.append(
            values[lo] + (x - lo) * (values[min(lo + 1, len(values) - 1)] - values[lo])
        )
    return out


root = Path(__file__).parent
with (root / "inputs.csv").open() as f:
    files = {(r["source"], r["file"]): r for r in csv.DictReader(f)}
assert len(files) == 1974
by = defaultdict(list)
for r in rows:
    a, b, c, z = [
        list(map(float, r[k + "_ms"].split()))
        for k in ("left", "hidden", "right", "decoded")
    ]
    assert files[r["source"], r["file"]]["date"] == r["date"] != ""
    size = round(10 * ((len(a) / 10 + len(c) / 10) / 2))
    grid = [
        150 * exp((log(max(1, x) / 150) + log(max(1, y) / 150)) / 2)
        for x, y in zip(resample(a, 8), resample(c, 8))
    ]
    near = resample(grid, size)
    for name, p in [("net", z), ("neighbors", near)]:
        assert int(r[name + "_exact"]) == (len(b) == len(p))
        assert abs(float(r[name]) - abs(median(p) - median(b))) < 1e-5
    for level in ("date", "file"):
        by[r["collection"], level, r[level]].append(
            float(r["net"]) - float(r["neighbors"])
        )

with (root / "spread.csv").open() as f:
    spread = list(csv.DictReader(f))
assert len(spread) == len(by)
for r, key in zip(spread, sorted(by)):
    assert key == (r["collection"], r["level"], r["cluster"])
    assert int(r["windows"]) == len(by[key])
    assert abs(float(r["gap_ms"]) - mean(by[key])) < 1e-6
for name in collections:
    for level in ("file", "date"):
        means = [mean(v) for (a, b, _), v in by.items() if (a, b) == (name, level)]
        print(
            name,
            level,
            len(means),
            round(mean(means), 2),
            "sample SD",
            round(stdev(means), 2) if len(means) > 1 else "undefined",
        )
        if level == "date" and len(means) > 1:
            rng = Random(2878)
            means = sorted(means)
            draws = sorted(
                sum(rng.choices(means, k=len(means))) / len(means) for _ in range(10000)
            )
            print(
                name,
                "equal-date 95% bootstrap",
                round(draws[249], 2),
                round(draws[9749], 2),
            )
