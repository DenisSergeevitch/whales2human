"""Replay the exploratory maternal rhythm plan on S01 DominicaCodas.csv."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
# Older labels from #27, maternity from S27K Tables 3.1 and 4.5.
YOUNG = {"5703": "Thumb", "5727": "Scar", "5978": "Oedipus",
         "6035": "Spoon", "6058": "Canopener"}
MOTHER = {"5703": "5722", "5727": "5560", "5978": "5987", "6035": "5151"}
UNITS = {w: u for u, ids in {
    "F": "5703 5727 5722 5560 5561 5130 5563",
    "U": "6035 6058 5151 5562", "J": "5978 5987 5979 5981",
    "A": "5586 5720 5712"}.items() for w in ids.split()}
STRICT = {"5727": {"2005"}, "5978": {"2007", "2008"}}
TYPES = ("1+1+3", "5R1")


def center(vectors):
    return tuple(map(mean, zip(*vectors)))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected S01 release")
    counts, keys, calls = Counter(), defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
            if not 2005 <= y <= 2010:
                continue
            counts["older"] += 1
            g = tuple(float(r[f"ICI{i}"]) for i in range(1, 5))
            if r["CodaType"] in TYPES and int(r["nClicks"]) == 5 and min(g) > 0:
                keys[f"{y}-{m:02}-{d:02}", g].append(r)
    for (date, gaps), rows in keys.items():
        w = rows[0]["IDN"].strip()
        if len(rows) > 1:
            counts["duplicate"] += len(rows)
        elif w not in UNITS:
            counts["unknown" if w == "0" else "unlabelled"] += 1
        elif UNITS[w] != rows[0]["Unit"]:
            counts["unit mismatch"] += 1
        else:
            counts[YOUNG.get(w, "adult "+UNITS[w])] += 1
            calls[w, rows[0]["CodaType"], date].append(tuple(x/sum(gaps) for x in gaps))
    print(counts, len(calls), "cells")
    daily = defaultdict(dict)
    for (w, kind, day), values in sorted(calls.items()):
        print("cell", w, kind, day, len(values))
        daily[w, kind][day] = center(values)
    return daily


def distance(x, y):
    return sum(abs(a-b) for a, b in zip(x, y))


def compare(daily, minimum, strict=False, drop=None):
    slopes = defaultdict(list)
    for child, mom in MOTHER.items():
        adults = [w for w in UNITS if w not in YOUNG and UNITS[w] == UNITS[child]]
        for kind in TYPES:
            # Keep all child dates out of templates even under the strict age guard.
            exclude = set(daily[child, kind]) | {drop}
            years, templates, support = defaultdict(list), {}, {}
            for day, vector in daily[child, kind].items():
                if day != drop and (not strict or day[:4] in STRICT.get(child, {day[:4]})):
                    years[day[:4]].append(vector)
            for w in adults:
                values = [v for d, v in daily[w, kind].items() if d not in exclude]
                support[w] = len(values)
                if len(values) >= minimum:
                    templates[w] = center(values)
            name = YOUNG[child], kind
            if drop is None:
                shared = sorted(d for d in daily[child, kind] if d[:4] in years
                                and d in daily[mom, kind]
                                and any(d in daily[w, kind] for w in adults if w != mom))
                print(name, {y: len(v) for y, v in years.items()}, support, "shared", shared)
            eligible = sorted(y for y in years if len(years[y]) >= minimum)
            if len(eligible) < 2 or mom not in templates or len(templates) < 2:
                continue
            scores = []
            for year in (eligible[0], eligible[-1]):
                x = center(years[year])
                distances = {w: distance(x, t) for w, t in templates.items()}
                maternal = distances.pop(mom)
                scores.append((maternal, mean(distances.values()) - maternal))
                if drop is None:
                    print(name, year, maternal, distances)
            gap = int(eligible[-1]) - int(eligible[0])
            change = tuple((b-a)/gap for a, b in zip(*scores))
            slopes[child].append(change)
            if drop is None:
                print(name, "annual maternal, advantage", change)
    print("summary", minimum, strict, drop, list(slopes),
          center([center(s) for s in slopes.values()]) if slopes else None)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    dates = sorted({d for cell in data.values() for d in cell})
    print(len(dates), "dates")
    for threshold in (2, 1):
        compare(data, threshold)
        compare(data, threshold, strict=True)
        for omitted in dates:
            compare(data, threshold, drop=omitted)
