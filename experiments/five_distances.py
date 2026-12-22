"""T-841. Exact expected distance to a ten-coda reference library."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from math import comb, isfinite
from pathlib import Path
from statistics import fmean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 DominicaCodas.csv release")
    groups = defaultdict(list)
    lengths = invalid = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if not 1 <= int(row["codaNUM2018"]) <= 4930:
                continue
            if int(row["nClicks"]) != 5:
                lengths += 1
                continue
            gaps = tuple(1000*float(row[f"ICI{i}"]) for i in range(1, 5))
            unit = row["Unit"].strip()
            if not unit or not all(isfinite(t) and t > 0 for t in gaps):
                invalid += 1
                continue
            day = datetime.strptime(row["Date"], "%d/%m/%Y").date()
            groups[unit, day].append(gaps)
    print("wrong length, invalid, included, unit-days", lengths, invalid,
          sum(map(len, groups.values())), len(groups))
    return groups


def transform(gaps, mode):
    if mode == "pace":
        return (fmean(gaps),)
    if mode == "shape":
        return tuple(t*1000/sum(gaps) for t in gaps)
    return gaps


def expected(rows, a, b):
    # Between consecutive distances the survival probability is constant.
    # u and v are the numbers left at or above the next distance.
    u, v = a, b
    split = latest = older = pooled = prev = 0
    for d, old in sorted(rows):
        width = d - prev
        split += width * comb(u, 5) * comb(v, 5)
        latest += width * comb(v, 10)
        older += width * comb(u, 10)
        pooled += width * comb(u+v, 10)
        u -= old
        v -= 1-old
        prev = d
        if max(u, v) < 5:
            break
    latest /= comb(b, 10)
    coin = (latest + older/comb(a, 10))/2
    return split/(comb(a, 5)*comb(b, 5)), latest, coin, pooled/comb(a+b, 10)


def average(scores):
    return tuple(map(fmean, zip(*scores)))


def daily(scores):
    days = defaultdict(list)
    for (_, day), row in scores.items():
        days[day].append(row)
    return {d: average(days[d]) for d in sorted(days)}


def reduction(scores):
    split, latest, *_ = average(daily(scores).values())
    return 100*(1-split/latest)


def compare(old, recent, targets):
    refs = [(x, 1) for x in old] + [(x, 0) for x in recent]
    results = []
    for y in targets:
        ds = [(sum(abs(i-j) for i, j in zip(x, y))/len(y), flag)
              for x, flag in refs]
        results.append(expected(ds, len(old), len(recent)))
    return average(results)


def report(groups, mode):
    data = {k: [transform(g, mode) for g in rows] for k, rows in groups.items()}
    prior = defaultdict(list)
    scores = {}
    paired, specific = defaultdict(list), {}
    count = matched = 0
    print(mode, "unit date old recent targets split latest coin pooled")
    for (unit, day), targets in sorted(data.items()):
        history = prior[unit]
        if len(history) >= 2:
            a, b = history[-2:]
            old, recent = data[unit, a], data[unit, b]
            row = scores[unit, day] = compare(old, recent, targets)
            paired[unit, a, b].append(row)
            alternatives = {(u, d): abs((d-a).days) for (u, d), rows in data.items()
                            if u != unit and d < day and d != b
                            and d.year == a.year and len(rows) >= 10}
            if alternatives:
                tied = [k for k, dt in alternatives.items() if dt == min(alternatives.values())]
                sub = fmean(compare(data[k], recent, targets)[0] for k in tied)
                specific[unit, day] = row[0], sub, row[1]
                matched += len(targets)
                print("contrast", unit, day, sub, *(f"{u}/{d}" for u, d in tied))
            count += len(targets)
            print(unit, day, a, b, len(targets), *scores[unit, day])
        if len(targets) >= 10:
            history.append(day)
    days = daily(scores)
    print("targets, unit-days, abstentions, dates", count, len(scores),
          len(groups)-len(scores), len(days))
    print("means and % reduction", *average(days.values()), reduction(scores))
    gains = []
    for d, row in days.items():
        print("date", d, *row)
        gains.append(row[1]-row[0])
    print("date wins, losses, ties", sum(g > 1e-9 for g in gains),
          sum(g < -1e-9 for g in gains), sum(abs(g) <= 1e-9 for g in gains))
    for key in (lambda u, d: u, lambda u, d: d.year, lambda u, d: d):
        omitted = {k: reduction({p: v for p, v in scores.items() if key(*p) != k})
                   for k in sorted({key(*p) for p in scores})}
        print("omissions", len(omitted), min(omitted.values()), max(omitted.values()))

    thick = {k: v for k, v in scores.items() if len(data[k]) >= 10}
    print("10+ targets", len(thick), len(daily(thick)), *average(daily(thick).values()))
    print("distinct pairs", len(paired), *average(map(average, paired.values())))
    print("matched, unit-days, dates, same, other, latest", matched, len(specific),
          len(daily(specific)), *average(daily(specific).values()))
    by_unit = []
    for u in sorted({u for u, d in specific}):
        kept = {k: v for k, v in specific.items() if k[0] != u}
        by_unit.append(reduction(kept))
        print("omit target unit", u, *average(daily(kept).values()))
    print("same over other, % reduction and unit deletion range",
          reduction(specific), min(by_unit), max(by_unit))


if __name__ == "__main__":
    groups = read(Path(sys.argv[1]))
    for mode in ("intervals", "pace", "shape"):
        report(groups, mode)
