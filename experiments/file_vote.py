"""T-882. File, date, pooled and reassigned prototypes for four-click calls."""
import csv
from collections import defaultdict, Counter
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

DRAWS = 999


def read(path):
    if sha256(path.read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
        raise ValueError(path)
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["nclicks"] != "4":
                continue
            day = date(int(r["year"]), int(r["month"]), int(r["day"]))
            gaps = [float(r["ICI"+str(j)]) for j in range(1, 4)]
            assert min(gaps) > 0 and r["loc"] and r["file"]
            yield (day.year, r["loc"], day, r["file"]), i, int(r["codatype"]), gaps


def files(keys, kinds, x):
    cells = defaultdict(lambda: defaultdict(list))
    for i, (key, t) in enumerate(zip(keys, kinds)):
        cells[key[:3], t][key[3]].append(i)
    rng = np.random.default_rng(3802)
    movable = [(k, t) for (k, t), f in cells.items() if len(f) > 1]
    print("shared visits, types within visit, calls", len({k for k, t in movable}),
          len(movable), sum(len(v) for g in movable for v in cells[g].values()))
    profiles = defaultdict(list)
    for (visit, t), bins in sorted(cells.items()):
        # Keep original CSV order within each file, concatenate files by name.
        groups = [rows for f, rows in sorted(bins.items())]
        indices = np.concatenate(groups)
        draws = np.tile(indices, (DRAWS+1, 1))
        if len(groups) > 1:
            draws[1:] = rng.permuted(draws[1:], axis=1)
        split = np.cumsum(list(map(len, groups)))[:-1]
        medians = [np.median(x[u], axis=1) for u in np.split(draws, split, axis=1)]
        profiles[t].append((visit, np.median(x[indices], axis=0), medians))
    return profiles


def predict(rows):
    keys, lines, types, values = zip(*rows)
    x, kinds = np.log(values), np.array(types)
    profiles = files(keys, kinds, x)
    for year, area in sorted({k[:2] for k in keys}):
        def valid(k):
            return k[0] != year and k[1] != area

        train = np.array([valid(k) for k in keys])
        labels = np.array(sorted(t for t, n in Counter(kinds[train]).items() if n >= 5))
        if len(labels) < 2:
            continue
        centers = []
        for t in labels:
            visits = [(v, m) for k, v, m in profiles[t] if valid(k)]
            pooled = np.median(x[train & (kinds == t)], axis=0)
            dated = np.median([v for v, m in visits], axis=0)
            actual_random = np.median([f for v, m in visits for f in m], axis=0)
            centers.append(np.vstack((pooled, dated, actual_random)))
        centers = np.stack(centers)
        for i, key in enumerate(keys):
            if key[:2] != (year, area) or kinds[i] not in labels:
                continue
            distance = ((centers-x[i])**2).sum(axis=2)
            guesses = labels[np.argmin(distance, axis=0)]
            yield key, lines[i], kinds[i], guesses


def report(rows):
    cases = list(predict(rows))
    print("eligible, evaluated, files, visits, dates, years", len(rows), len(cases),
          len({k for k, *_ in cases}), len({k[:3] for k, *_ in cases}),
          len({k[2] for k, *_ in cases}), len({k[0] for k, *_ in cases}))
    print("actual vs pooled", Counter((bool(g[2] == t), bool(g[0] == t)) for k, i, t, g in cases))
    print("misses (line, truth, pooled, date, file)",
          [(i, int(t), *map(int, g[:3])) for k, i, t, g in cases if g[2] != t == g[1]][:4])
    items = [(k, g == t) for k, i, t, g in cases]
    for n in (4, 3, 1):
        cells = defaultdict(list)
        for k, v in items:
            cells[k[:n]].append(v)
        items = [(k, np.mean(group, axis=0)) for k, group in sorted(cells.items())]
        if n == 3:
            for area in ("BAL", "HEL"):
                years = defaultdict(list)
                for (yr, a, day), v in items:
                    if a == area:
                        years[yr].append(v)
                s = np.mean([np.mean(group, axis=0) for group in years.values()], axis=0)
                print(area, len(years), s[:3], s[3:].mean())
    for (year,), v in items:
        print(year, v[:3], v[3:].mean())
    values = np.stack([v for k, v in items])
    a = values.mean(axis=0)
    print("pooled date file random", a[:3], a[3:].mean())
    print("match or beat, 95% range", sum(a[3:] >= a[2]-1e-12), np.quantile(a[3:], [.025, .975]))
    for baseline in (values[:, 0], values[:, 1], values[:, 3:].mean(axis=1)):
        delta = values[:, 2]-baseline
        omit = (delta.sum()-delta)/(len(delta)-1)
        means = np.random.default_rng(3882).choice(delta, (9999, len(delta))).mean(axis=1)
        print("gain", delta.mean(), "wins", sum(delta > 1e-12),
              "95%", np.quantile(means, [.025, .975]), "omit", omit.min(), omit.max())


if __name__ == "__main__":
    rows = list(read(Path(sys.argv[1])))
    report(rows)
    top, size = Counter(r[0][:3] for r in rows).most_common(1)[0]
    print("post hoc refit without largest visit", top[:2], size)
    report([r for r in rows if r[0][:3] != top])
