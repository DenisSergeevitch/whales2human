"""Exploratory two-name catalogue match. Python 3.10+, standard library."""
import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from datetime import datetime
from math import dist
from pathlib import Path
from statistics import mean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
# Early cohorts from role_from_voice.py (#27), only IDs used in comparisons.
YOUNG = {"5703", "5727", "5978", "6035", "6058"}
ADULT = {"5560", "5561", "5562", "5979", "5981"}
EPS = 1e-10


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 release in SOURCES.md")
    counts = Counter()
    rows = []
    copies = Counter()
    with path.open(encoding="utf-8-sig") as source:
        for r in csv.DictReader(source):
            counts["input"] += 1
            if not 2005 <= int(r["Date"][-4:]) <= 2010:
                counts["outside"] += 1
                continue
            day = datetime.strptime(r["Date"], "%d/%m/%Y").date()
            n = int(r["nClicks"])
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            copies[day, gaps] += 1
            unit, kind, name = r["Unit"], r["CodaType"], r["IDN"]
            if len(name) != 4 or not name.isdigit() or not int(name):
                counts["no clear ID"] += 1
            elif len(unit) != 1 or not unit.isalpha() or not kind or "NOISE" in kind:
                counts["unit/type"] += 1
            elif not 3 <= n <= 10 or min(gaps) <= 0 or float(r["Duration"]) <= 0:
                counts["timing"] += 1
            else:
                rows.append(((unit, kind, n), day, name, gaps, float(r["Duration"])))
    groups = defaultdict(list)
    for key, day, name, gaps, duration in rows:
        if copies[day, gaps] > 1:
            counts["duplicate"] += 1
        else:
            groups[key, day, name].append((*[g / sum(gaps) for g in gaps], duration))
    print(counts, "retained", sum(map(len, groups.values())))
    return groups


def margin(early, later):
    """Signed relative advantage of order as supplied over reverse order."""
    costs = [sum(dist(a, b)**2 for a, b in zip(early, order))
             for order in (later, later[::-1])]
    return (costs[1] - costs[0]) / sum(costs) if sum(costs) else 0.


def trials(groups):
    eligible = defaultdict(list)
    for (key, day, name), calls in groups.items():
        if len(calls) >= 2:
            eligible[key, day].append(name)
    dates = defaultdict(list)
    for (key, day), names in eligible.items():
        for pair in itertools.combinations(sorted(names), 2):
            dates[key, pair].append(day)
    used = set()
    for (key, pair), days in sorted(dates.items()):
        for start, end in itertools.combinations(sorted(days), 2):
            if (end - start).days < 2:
                continue
            assert set(pair) <= YOUNG | ADULT
            bundles = []
            for day in (start, end):
                bundles.append([])
                for name in pair:
                    used.add((key, day, name))
                    bundles[-1].append(tuple(map(mean, zip(*groups[key, day, name]))))
            scores = tuple(margin(*[[v[s] for v in day] for day in bundles])
                           for s in (slice(None, -1), slice(-1, None)))
            print(key, pair, start, end, *[round(x, 6) for x in scores])
            yield key[0], pair, start, end, scores
    print("used", len(used), "bundles", sum(len(groups[k]) for k in used),
          "calls", sum(k[0][2]*len(groups[k]) for k in used), "clicks")


def credit(x):
    return .5 if abs(x) <= EPS else float(x > 0)


def summary(rows, flip=None):
    days = defaultdict(list)
    for _, pair, start, end, scores in rows:
        sign = -1 if flip in ((pair, start), (pair, end)) else 1
        days[end].append([credit(sign*x) for x in scores])
    return tuple(mean(mean(v[i] for v in values) for values in days.values())
                 for i in range(2))


def report(label, rows):
    if rows:
        print(label, len(rows), len({r[3] for r in rows}),
              *(round(x, 6) for x in summary(rows)))
    else:
        print(label, "none")


def main(path):
    rows = list(trials(load(path)))
    report("all", rows)
    cross = [r for r in rows if r[2].year != r[3].year]
    same = [r for r in rows if set(r[1]) <= YOUNG or set(r[1]) <= ADULT]
    report("cross-year", cross)
    report("same cohort", same)
    report("both", [r for r in same if r in cross])
    for day in sorted({d for r in rows for d in r[2:4]}):
        report(str(day), [r for r in rows if r[3] == day])
        report(f"omit {day}", [r for r in rows if day not in r[2:4]])
    for unit in sorted({r[0] for r in rows}):
        report(unit, [r for r in rows if r[0] == unit])
        report("omit " + unit, [r for r in rows if r[0] != unit])
    for i, method in enumerate(("shape", "duration")):
        for cutoff in (EPS, .10, .25):
            accepted = [r[4][i] for r in rows if abs(r[4][i]) > cutoff]
            print(method, cutoff, "correct / assigned", sum(x > 0 for x in accepted),
                  len(accepted))
    flips = {(r[1], d) for r in rows for d in r[2:4]}
    stress = [summary(rows, f) for f in flips]
    for values in (*zip(*stress), [a-b for a, b in stress]):
        print("flip range", len(flips), min(values), max(values))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
