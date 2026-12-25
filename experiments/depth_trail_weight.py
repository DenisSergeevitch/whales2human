"""Exact development-only sensitivity to shrinking the transfer."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys


def read(path):
    groups = defaultdict(list)
    for line in Path(path).read_text().splitlines():
        if line.startswith("trial "):
            f = line.split()
            target, h, truth = map(float, (f[11], f[13], f[16]))
            groups[f[1][:3]].append((h-truth, (target-h)*(f[8] == "True")))
    return groups


def loss(groups, weight):
    return mean(mean(abs(r+weight*d) for r, d in rows) for rows in groups.values())


dev = read(sys.argv[1])
assert set(dev) == {"119", "078", "090"}
for drop in [None, *dev]:
    data = {k: v for k, v in dev.items() if k != drop}
    weights = {0., .1} | {-r/d for rows in data.values() for r, d in rows
                          if d and 0 < -r/d < .1}
    best, w = min((loss(data, w), w) for w in weights)
    print("omit", drop, "weight", w, "base", loss(data, 0), "best", best)
    if drop is None and len(sys.argv) > 2:
        separate = read(sys.argv[2])
        assert set(separate) == {"091"}
        print("separate", loss(separate, 0), loss(separate, w))
