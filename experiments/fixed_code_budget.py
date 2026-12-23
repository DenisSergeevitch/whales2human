"""T-842. Fix the individual code across both reference dates and target."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from math import comb
from pathlib import Path
from statistics import fmean


def records(path):
    sha = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError("Expected S01 DominicaCodas.csv")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if 1 <= int(row["codaNUM2018"]) <= 4930:
                day = datetime.strptime(row["Date"], "%d/%m/%Y").date()
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                rows.append((day, gaps, row["Unit"], row["IDN"], row["CodaType"]))
    return rows


def panels(rows, strict):
    vectors = Counter((d, g) for d, g, *_ in rows)
    unit = defaultdict(Counter)
    code = defaultdict(Counter)
    counts = Counter()
    for day, gaps, group, who, label in rows:
        if strict and vectors[day, gaps] > 1:
            counts["repeated"] += 1
            continue
        if "NOISE" in label:
            counts["noise"] += 1
            continue
        unit[group, day][label] += 1
        if len(who) == 4 and who.isdecimal() and int(who) > 0:
            code[group, who, day][label] += 1
            counts["coded"] += 1
            counts["coded clicks"] += len(gaps) + 1
        else:
            counts["other IDs"] += 1
    print("strict", strict, counts, "code-days", len(code))
    return unit, code


def miss(donor, label, n):
    return comb(donor.total()-donor[label], n) / comb(donor.total(), n)


def coverage(a, b, target):
    pool = a + b
    result = [0., 0., 0.]
    for label, count in target.items():
        misses = (miss(a, label, 5)*miss(b, label, 5),
                  miss(b, label, 10), miss(pool, label, 10))
        for j, m in enumerate(misses):
            result[j] += (1-m)*count/target.total()
    return result


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def report(rows, title):
    cells, days = defaultdict(list), defaultdict(list)
    for (group, who, date, a, b, same), scores in rows.items():
        cells[group, date].append(scores)
    for (group, date), values in cells.items():
        days[date].append(average(values))
    if not days:
        print(title, "no targets")
        return
    by_date = [average(day) for day in days.values()]
    means = average(by_date)
    changes = [s[0]-s[1] for s in by_date]
    wins = sum(d > 1e-12 for d in changes)
    losses = sum(d < -1e-12 for d in changes)
    if title == "all":
        for d, day in sorted(days.items()):
            print("date", d, *average(day))
        omitted = sorted(days, key=lambda d: average(days[d])[0]-average(days[d])[1])[-2:]
        print("drop", *omitted, *average(average(v) for d, v in days.items() if d not in omitted))
    shown = means[:6] if title.startswith("omit") else means
    print(title, "code-days, unit-days, dates, wins, losses",
          len(rows), len(cells), len(days), wins, losses, "scores", *shown,
          "gains", means[0]-means[1], means[3]-means[4])


def evaluate(unit, code):
    dates = defaultdict(list)
    for group, day in sorted(unit):
        if unit[group, day].total() >= 10:
            dates[group].append(day)
    history = defaultdict(list)
    rows = {}
    counts = Counter()
    weighted = []
    print("unit IDN target old latest same n fixed(3) unit(3) original(3) calendar")
    for (group, who, day), target in sorted(code.items()):
        previous = history[group, who]
        if len(previous) >= 2:
            a, b = previous[-2:]
            c, d = [v for v in dates[group] if v < day][-2:]
            same = (a, b) == (c, d)
            scores = coverage(code[group, who, a], code[group, who, b], target)
            scores += coverage(unit[group, a], unit[group, b], target)
            scores += coverage(unit[group, c], unit[group, d], target)
            weighted.extend([scores]*target.total())
            key = group, who, day, a, b, same
            rows[key] = scores
            counts[same] += target.total()
            print(*key, target.total(), *scores, c, d)
        if target.total() >= 10:
            previous.append(day)
    print("target codas by same", counts, "abstained code-days", len(code)-len(rows))
    print("coda weights", *average(weighted))
    report(rows, "all")
    report({k: v for k, v in rows.items() if k[-1]}, "same dates")
    for i in (0, 1, 2):
        def label(key):
            return key[i].year if i == 2 else key[i]
        for value in sorted(set(map(label, rows))):
            report({k: v for k, v in rows.items() if label(k) != value},
                   f"omit {value}")
    for year in sorted({d.year for k in rows for d in k[2:5]}):
        report({k: v for k, v in rows.items() if year not in {d.year for d in k[2:5]}},
               f"omit anywhere {year}")


if __name__ == "__main__":
    data = records(Path(sys.argv[1]))
    for strict in (False, True):
        evaluate(*panels(data, strict))
