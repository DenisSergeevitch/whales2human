"""Independent T-882 recount via order statistics and per-call weights."""
from collections import defaultdict, Counter
import csv
from datetime import datetime
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np


def middle(items):
    ordered = np.sort(items, axis=0)
    n = len(ordered)
    return (ordered[n//2]+ordered[(n-1)//2])/2


def run(path):
    assert sha256(path.read_bytes()).hexdigest() == "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    dates = defaultdict(list)
    data = []
    with path.open() as stream:
        table = csv.reader(stream)
        next(table)
        for row in table:
            if row[4] != "4":
                continue
            day = datetime.strptime(row[18], "%m/%d/%Y").date()
            key = day.year, row[3], day, row[1]
            t = int(row[22])
            gaps = tuple(log(float(v)) for v in row[6:9])
            dates[key[:3], t].append((key[3], gaps))
            data.append((key, t, gaps))

    rng = np.random.default_rng(3802)
    library = defaultdict(list)
    for (d, t), blocks in sorted(dates.items()):
        blocks.sort(key=lambda v: v[0])
        sizes = Counter(file for file, _ in blocks)
        x = np.asarray([gap for file, gap in blocks])
        ids = np.tile(np.arange(len(x)), (1000, 1))
        if len(sizes) > 1:
            for index in ids[1:]:
                rng.shuffle(index)
        medians = []
        offset = 0
        for size in sizes.values():
            medians.append(middle(x[ids[:, offset:offset+size].T]))
            offset += size
        library[t].append((d, x, medians))

    trials = []
    for year, area in sorted({k[:2] for k, t, g in data}):
        profiles = {}
        for t, entries in sorted(library.items()):
            sub = [(x, m) for d, x, m in entries if d[0] != year and d[1] != area]
            if sum(len(x) for x, m in sub) < 5:
                continue
            files = middle([f for x, m in sub for f in m])
            pooled = middle([g for x, m in sub for g in x])
            by_date = middle([middle(x) for x, m in sub])
            profiles[t] = np.vstack((pooled, by_date, files))
        if len(profiles) < 2:
            continue
        groups = defaultdict(list)
        for k, t, g in data:
            if k[:2] == (year, area) and t in profiles:
                groups[t].append((k, g))
        for actual, records in groups.items():
            values = np.array([v for k, v in records])
            def distance(t):
                diff = values[:, None, :]-profiles[t]
                return sum(diff[:, :, j]**2 for j in range(3))
            dist = distance(actual)
            success = np.ones_like(dist, bool)
            for t in profiles:
                if t != actual:
                    success &= (dist < distance(t)) if t < actual else (dist <= distance(t))
            trials.extend((k, m) for (k, v), m in zip(records, success))

    sizes = Counter(k for k, m in trials)
    files = Counter(k[:3] for k in sizes)
    visits = Counter(k[0] for k in files)
    score = sum(m/(sizes[k]*files[k[:3]]*visits[k[0]]*len(visits)) for k, m in trials)
    print(len(trials), len(visits), "pooled date file", score[:3], "random", score[3:].mean())
    print("match or beat", sum(score[3:] >= score[2]-1e-12),
          "range", np.quantile(score[3:], [.025, .975]))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
