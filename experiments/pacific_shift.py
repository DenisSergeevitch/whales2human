"""T-875. Equivalent timing displacements on the two shared inner clicks."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S02 Pacific v2")
    groups = defaultdict(lambda: {5: [], 6: []})
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            n = int(row["nclicks"])
            if n not in (5, 6):
                counts["other"] += 1
                continue
            try:
                d = date.fromisoformat(row["date"])
                if d.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                counts["date", n] += 1
                continue
            g = [float(row[f"ICI{j}"]) for j in range(1, n)]
            if min(g) <= 0:
                counts["invalid", n] += 1
                continue
            groups[row["loc"], d][n].append((i, np.array(g)))
            counts[n] += 1
    print(counts)
    return groups


def comparison(g, bank, step, swap):
    # Each variant keeps the first, second, fifth and sixth marks fixed.
    variants = np.repeat(g[None, :], 5, axis=0)
    for i in (1, 2):
        for sign, index in [(1, 2*i-1), (-1, 2*i)]:
            if swap:
                variants[index, i:i+2] = g[i:i+2][::-1]
            else:
                variants[index, i] += sign*step
                variants[index, i+1] -= sign*step

    def nearest(x):
        rel = x/x.sum(axis=1, keepdims=True)
        return np.abs(rel[:, None, :]-bank).sum(axis=2).min(axis=1)

    margin = nearest(variants[:, 1:])-nearest(variants[:, :-1])
    scores = np.where(abs(margin) <= 1e-12, .5, (margin > 0).astype(float))
    change = abs(scores[1:]-scores[0]).reshape(2, 2).mean(axis=1)
    return scores, change


def summarize(rows):
    daily = defaultdict(list)
    for (site, d, old, line), (scores, change) in rows.items():
        daily[d].append(change)
    by_date = np.array([np.mean(day, axis=0) for day in daily.values()])
    a, b = 100*by_date.mean(axis=0)
    diff = by_date[:, 0]-by_date[:, 1]
    return len(rows), len(daily), a, b, a-b, int(sum(diff > 0)), int(sum(diff < 0))


def run(groups, ms, reverse=False, swap=False):
    previous, rows = {}, {}
    missing = excluded = 0
    for (site, d), calls in sorted(groups.items()):
        if site in previous:
            old, bank = previous[site]
            for line, g in calls[6]:
                if min(g[1:4]) <= ms/1000:
                    excluded += 1
                    continue
                rows[site, d, old, line] = comparison(g, bank, ms/1000, swap)
        else:
            missing += len(calls[6])
        if calls[5]:
            h = np.stack([v for _, v in calls[5]])
            h = h/h.sum(axis=1, keepdims=True)
            previous[site] = d, h[:, ::-1] if reverse else h
    print(ms, "reverse", reverse, "swap", swap, "no donor, short", missing, excluded)
    print("targets, dates, third%, fourth%, delta, higher dates, lower dates", *summarize(rows))
    if ms != 10 or reverse or swap:
        return
    print("wins before, ties by variant", Counter(s[0] for s, _ in rows.values()),
          sum((s == .5).astype(int) for s, _ in rows.values()))
    print("per-call difference", Counter(a-b for _, (a, b) in rows.values()))
    for key in [lambda k: {k[0]}, lambda k: {k[1].year, k[2].year}]:
        for x in sorted(set.union(*(key(k) for k in rows))):
            keep = {k: v for k, v in rows.items() if x not in key(k)}
            print("omit", x, *summarize(keep))
    if "--details" in sys.argv:
        for (site, d, old, line), (scores, change) in rows.items():
            print("case", line, d, old, *scores, *change)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for step in (10, 5, 20):
        run(data, step)
    run(data, 10, reverse=True)
    run(data, 10, swap=True)
