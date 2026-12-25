"""T-828. Expected coverage of later Dominica codas by a fixed type budget."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from math import comb
from pathlib import Path
from statistics import fmean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def panels(path, fives):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 DominicaCodas.csv revision")
    groups = defaultdict(Counter)
    dates, keys = set(), set()
    noise = other = clicks = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["codaNUM2018"])
            if not 1 <= key <= 4930:
                continue
            keys.add(key)
            date = datetime.strptime(row["Date"], "%d/%m/%Y").date()
            dates.add(date)
            label = row["CodaType"]
            if "NOISE" in label:
                noise += 1
            elif fives and int(row["nClicks"]) != 5:
                other += 1
            else:
                groups[row["Unit"], date][label] += 1
                clicks += int(row["nClicks"])
    assert len(keys) == 4930
    print("raw dates, noise, other lengths, retained codas, clicks, unit-days",
          len(dates), noise, other, sum(x.total() for x in groups.values()),
          clicks, len(groups))
    return groups


def miss(sample, label, n):
    size = sample.total()
    return comb(size - sample[label], n) / comb(size, n)


def compare(old, recent, target, n):
    pool = old + recent
    coverage = [0.] * 4
    richness = [0.] * 2
    for label in sorted(pool):
        split = 1 - miss(old, label, n//2) * miss(recent, label, n//2)
        latest = 1 - miss(recent, label, n)
        coin = (latest + 1 - miss(old, label, n)) / 2
        pooled = 1 - miss(pool, label, n)
        for i, hit in enumerate([split, latest, coin, pooled]):
            coverage[i] += hit * target[label] / target.total()
            if i < 2:
                richness[i] += hit
    return coverage + richness


def daily(rows):
    days = defaultdict(list)
    for (unit, date), scores in rows.items():
        days[date].append(scores)
    return {d: list(map(fmean, zip(*v))) for d, v in days.items()}


def contrast(scores):
    return scores[0] - scores[1]


def gain(rows):
    return fmean(map(contrast, daily(rows).values()))


def report(groups, n):
    history = defaultdict(list)
    scores = {}
    origins = {}
    count = 0
    print("unit date old recent targets split latest coin pool split_k latest_k")
    for (unit, date), target in sorted(groups.items()):
        prior = history[unit]
        if len(prior) >= 2:
            a, b = prior[-2:]
            row = compare(groups[unit, a], groups[unit, b], target, n)
            origins[unit, date] = (a.year, b.year, date.year)
            scores[unit, date] = row
            count += target.total()
            print(unit, date, a, b, target.total(), *(f"{x:.9f}" for x in row))
        if target.total() >= n:
            prior.append(date)
    days = daily(scores)
    years = sorted({d.year for d in days})
    units = sorted({u for u, d in scores})
    print("targets, unit-days, dates, units, years, abstained unit-days",
          count, len(scores), len(days), len(units), len(years), len(groups)-len(scores))
    print("means", *map(fmean, zip(*days.values())))
    print("positive, negative, tie dates", *(sum(1 for row in days.values()
          if test(contrast(row))) for test in [lambda x: x > 1e-12,
          lambda x: x < -1e-12, lambda x: abs(x) <= 1e-12]))
    print("gain", gain(scores))
    for group in (units, years):
        for key in group:
            subset = {k: v for k, v in scores.items() if key not in (k[0], k[1].year)}
            print("omit", key, gain(subset))
    # Post hoc diagnostics. Drop complete comparisons without replacing donors.
    for year in sorted({y for origin in origins.values() for y in origin}):
        keep = {k: v for k, v in scores.items() if year not in origins[k]}
        print("omit either side", year, len(daily(keep)), gain(keep))
    print("drop five best", fmean(sorted(map(contrast, days.values()))[:-5]))
    print("pool omission range", *sorted(
        fmean(v[0]-v[3] for d, v in days.items() if d.year != y) for y in years))
    richer = [v for v in days.values() if v[4] > v[5] + 1e-12]
    print("richer dates, richer but worse", len(richer),
          sum(contrast(v) < -1e-12 for v in richer))
    blocks = [[contrast(row) for d, row in days.items() if d.year == y] for y in years]
    rng = random.Random(828)
    draws = sorted(fmean(x for block in rng.choices(blocks, k=len(blocks)) for x in block)
                   for _ in range(10000))
    print("bootstrap", draws[249], draws[9749])


if __name__ == "__main__":
    for budget, five_only in [(10, False), (10, True), (20, False)]:
        print("budget", budget, "five only", five_only)
        report(panels(Path(sys.argv[1]), five_only), budget)
