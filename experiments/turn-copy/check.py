import csv
import math
import sys
from bisect import bisect_right
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat

root = Path(sys.argv[1])
pairs = [
    ("119a", "119b", 187017),
    ("061b", "061c", 383384),
    ("078a", "078c", 246684),
    ("090a", "090b", 144972),
    ("091a", "091b", 201147),
]
offset = {name: delay for a, b, c in pairs for name, delay in [(a, 0), (b, c)]}
other = {a: b for x, y, _ in pairs for a, b in [(x, y), (y, x)]}
names = {k: "sw" + ("14_" if k.startswith("119") else "15_") + k for k in offset}
head = {
    k: loadmat(
        root / "S06" / (n + "prh10.mat"), variable_names=["head"], squeeze_me=True
    )["head"]
    for k, n in names.items()
}
times = {n: [] for n in names.values()}
with (root / "clall.txt").open() as f:
    next(f)
    for line in f:
        _, stamp, tag, _ = line.split()
        if tag.strip('"') in times:
            times[tag.strip('"')].append(Decimal(stamp).quantize(Decimal("1e-9")))
for seq in times.values():
    seq.sort()


def bearing(k, sec):
    end = (100 * sec - offset[k]) // 10 + 1
    h = head[k][end - 10 : end]
    return math.degrees(math.atan2(sum(map(math.sin, h)), sum(map(math.cos, h))))


def rotation(k, start, stop):
    return math.remainder(bearing(k, stop) - bearing(k, start), 360)


def pace(k, sec):
    seq = times[names[k]]
    end = Decimal(sec) - Decimal(offset[k]) / 100
    gaps = [
        seq[i] - seq[i - 1]
        for i in range(max(1, bisect_right(seq, end - 10)), bisect_right(seq, end))
    ]
    return median(g for g in gaps if Decimal(".2") <= g <= Decimal("1.5"))


by_day = {a[:3]: [] for a, _, _ in pairs}
with open(sys.argv[2]) as f:
    for a, t, d, h, y, flag, p, q in list(csv.reader(f))[1:]:
        t, b = int(t), other[a]
        x = rotation(a, t - 10, t)
        z = rotation(b, t + 5, t + 15)
        prior = rotation(b, t, t + 5)
        for val, saved in [(x, d), (z, y), (prior, h)]:
            assert abs(val - float(saved)) < 1e-8
        cue = pace(a, t) * 10 <= pace(a, t - 10) * 9
        assert cue == int(flag)
        prob = float(p)
        update = prob + math.copysign(0.05 * cue, x)
        assert abs(update - float(q)) < 1e-12
        err = prob - (z > 0)
        by_day[a[:3]].append(
            [
                err**2,
                (update - (z > 0)) ** 2,
                (2 * prob - update - (z > 0)) ** 2,
                cue,
                cue and x * z > 0,
                cue and x * prior <= 0,
                (prob >= 0.5) != (z > 0),
                (update >= 0.5) != (z > 0),
            ]
        )
scores = []
for day, cases in by_day.items():
    cols = list(zip(*cases))
    loss = list(map(mean, cols[:3]))
    print(day, len(cases), loss, list(map(sum, cols[3:])))
    if day != "091":
        scores.append(loss)
print("equal date", list(map(mean, zip(*scores))))
print(
    "omit",
    [mean(a - b for i, (a, b, _) in enumerate(scores) if i != j) for j in range(4)],
)
