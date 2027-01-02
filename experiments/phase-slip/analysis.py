"""Does steady pace at four landmarks keep each click within half a beat of a uniform train?"""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from itertools import accumulate
from random import Random
from statistics import mean

FILES = {
    "experiments/own-clicks/calls-1.csv":
        "654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f",
    "experiments/own-clicks/calls-2.csv":
        "ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def twice_median(g, pos):
    v = sorted(g[pos:pos + 6])
    return v[2] + v[3]


def max_slip(g):
    total = sum(g)
    n = len(g)
    residual = max(abs(t * n - j * total) for j, t in enumerate(accumulate(g), 1))
    return residual


def row_check(g, positions, rng):
    total = sum(g)
    n = len(g)
    slip = max_slip(g)
    assert slip == max(map(abs, accumulate(x * n - total for x in g)))
    cuts = sorted({0, n, *positions, *(a + 6 for a in positions)})
    blocks = [g[a:b] for a, b in zip(cuts, cuts[1:])]
    good = 0
    for j in range(399):
        trial = []
        for block in blocks:
            part = block.copy()
            rng.shuffle(part)
            trial.extend(part)
        if j == 0:
            assert [twice_median(trial, a) for a in positions] == [twice_median(g, a) for a in positions]
        good += 2 * max_slip(trial) <= total
    return slip / total, 2 * slip <= total, good / 399


rng = Random(5028)
panels = defaultdict(list)
seen = Counter()
excluded = 0
for row in table1 + table2:
    assert not ("_s9" in row["deployment"] and row["file"][:8] >= "20200402")
    clicks = int(row["clicks"])
    if not 36 <= clicks <= 120:
        excluded += 1
        continue
    g = [round(float(x)*10) for x in row["gaps_ms"].split()[:-8]]
    assert len(g) == clicks - 9
    key = row["sea"], "36-60" if clicks <= 60 else "61-120"
    seen[key] += 1
    starts = [2 + i*(len(g)-8)//3 for i in range(4)]
    reference = twice_median(g, starts[0])
    if all(20*reference <= 23*twice_median(g, a)
           and 20*twice_median(g, a) <= 23*reference for a in starts):
        slip, passed, baseline = row_check(g, starts, rng)
        panels[key].append((slip, passed, baseline, row["encounter"], row["file"]))
print("rows", len(table1) + len(table2), "outside length", excluded)
for key, total in sorted(seen.items()):
    rows = panels[key]
    print(*key, "considered, excluded by pace, selected", total, total-len(rows), len(rows))
    if not rows:
        continue
    print("passed", sum(x[1] for x in rows), "mean permuted count %.4f" % sum(x[2] for x in rows))
    worst = max(rows)
    print("largest error %.4f beats in encounter %s file %s" % (worst[0], *worst[3:]))
    units = sorted({x[3] for x in rows})
    estimates = []
    for u in units:
        left = [x[1] for x in rows if x[3] != u]
        if left:
            estimates.append((mean(left), u))
    if estimates:
        print(len(units), "encounters, delete-one pass rates %.4f (%s) to %.4f (%s)"
              % (*min(estimates), *max(estimates)))
