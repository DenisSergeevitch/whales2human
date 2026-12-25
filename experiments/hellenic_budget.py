"""T-845. Expected type coverage in a second recording archive."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import fmean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
COMPOUND = {"KeriUNK", "PylosUNK", "Zakpylos", "PylosVeneti"}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S782M analyzed codas")
    seen, valid, files = set(), [], {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            key = row["codanum"]
            if not key or key in seen:
                raise ValueError("Missing or repeated coda number")
            seen.add(key)
            d = date(*(int(row[f]) for f in ("year", "month", "day")))
            n = int(row["nclicks"])
            if row["codatype"] in ("", "NA") or any(
                    float(row[f"ICI{i}"]) <= 0 for i in range(1, n)):
                continue
            rec = row["loc"], row["grpvar"], row["file"]
            if files.setdefault(rec, d) != d:
                raise ValueError("Recording key reused across dates")
            valid.append((d, row))
    print("rows, excluded, recording keys", len(seen), len(seen)-len(valid), len(files))
    return valid


def miss(group, label, n):
    return comb(group.total() - group[label], n) / comb(group.total(), n)


def expected(old, new, target):
    scores = [0.] * 4
    pool = old + new
    for label, count in target.items():
        latest = miss(new, label, 10)
        losses = (miss(old, label, 5) * miss(new, label, 5), latest,
                  (miss(old, label, 10) + latest)/2, miss(pool, label, 10))
        for i, loss in enumerate(losses):
            scores[i] += (1-loss) * count / target.total()
    return scores


def by_date(rows):
    groups = defaultdict(list)
    for (name, day), scores in rows.items():
        groups[day].append(scores)
    return {d: list(map(fmean, zip(*v))) for d, v in sorted(groups.items())}


def gain(scores):
    return scores[0] - scores[1]


def report(data, mode):
    print(mode, "group, target, old, latest, n, split, latest, coin, pool")
    groups = defaultdict(Counter)
    clicks = 0
    for day, r in data:
        unit = r["socunit"]
        if mode in ("BAL", "HEL"):
            if r["loc"] != mode:
                continue
            unit = mode
        elif not unit or r["loc"] != "HEL":
            continue
        elif mode == "clean" and r["codacontam"] != "clean":
            continue
        elif mode == "simple" and unit in COMPOUND:
            continue
        groups[unit, day][r["codatype"]] += 1
        clicks += int(r["nclicks"])
    history = defaultdict(list)
    scores, years = {}, {}
    for (unit, d), target in sorted(groups.items()):
        prev = history[unit]
        if len(prev) >= 2:
            a, b = prev[-2:]
            s = expected(groups[unit, a], groups[unit, b], target)
            scores[unit, d] = s
            years[unit, d] = {d.year, a.year, b.year}
            print(unit, d, a, b, target.total(), *(f"{x:.10f}" for x in s))
        if target.total() >= 10:
            prev.append(d)
    days = by_date(scores)
    units = sorted({u for u, d in scores})
    yy = sorted({d.year for d in days})
    print("codas, clicks, group-days, abstained, target codas, dates, groups, years",
          sum(v.total() for v in groups.values()), clicks, len(groups),
          len(groups)-len(scores), sum(groups[k].total() for k in scores),
          len(days), len(units), len(yy))
    print("means", *map(fmean, zip(*days.values())))
    gains = [gain(s) for s in days.values()]
    print("gain, wins, losses", fmean(gains), sum(x > 1e-12 for x in gains),
          sum(x < -1e-12 for x in gains))
    for labels, omit in [
            (units, lambda k, x: k[0] == x),
            (yy, lambda k, x: k[1].year == x),
            (sorted(set.union(*years.values())), lambda k, x: x in years[k])]:
        for x in labels:
            subset = by_date({k: v for k, v in scores.items() if not omit(k, x)})
            if subset:
                print("omit", x, len(subset), fmean(map(gain, subset.values())))
        print("---")
    if mode == "all":
        for index in (1, 3):
            pairs = []
            for pair in combinations(units, 2):
                keep = by_date({k: v for k, v in scores.items() if k[0] not in pair})
                pairs.append((fmean(v[0]-v[index] for v in keep.values()), pair))
            weights = [fmean(v[0]-v[index] for (u, _), v in scores.items() if u == x)
                       for x in units]
            print("against", index, "equal unit", fmean(weights), "pair bounds",
                  min(pairs), max(pairs), "negative", sum(x < 0 for x, _ in pairs))
    blocks = [[gain(v) for d, v in days.items() if d.year == y] for y in yy]
    rng = random.Random(845)
    sims = sorted(fmean(x for block in rng.choices(blocks, k=len(yy)) for x in block)
                  for _ in range(10000))
    print("target year bootstrap", sims[249], sims[9749])


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for mode in ("all", "clean", "simple", "HEL", "BAL"):
        report(data, mode)
