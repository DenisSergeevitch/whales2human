"""Exploratory annual changes in dispersion. Pass the pinned DominicaCodas.csv."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

# Older-era labels and release from role_from_voice.py (#27).
SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
YOUNG = {"5703": "Thumb", "5727": "Scar", "5978": "Oedipus",
         "6035": "Spoon", "6058": "Canopener"}
UNITS = {w: u for u, ids in {
    "F": "5703 5727 5722 5560 5561 5130 5563",
    "U": "6035 6058 5151 5562", "J": "5978 5987 5979 5981",
    "A": "5586 5720 5712"}.items() for w in ids.split()}
STRICT = {"5727": {2005}, "5978": {2007, 2008}}


def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected S01 release")
    counts, keys, cells = Counter(), defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
            if not 2005 <= y <= 2010:
                continue
            counts["older"] += 1
            g = tuple(float(r[f"ICI{i}"]) for i in range(1, 5))
            if r["CodaType"] in ("1+1+3", "5R1") and int(r["nClicks"]) == 5 and min(g) > 0:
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
            counts["young" if w in YOUNG else "adult"] += 1
            cells[w, rows[0]["CodaType"], date].append(gaps)
    print(counts)
    return cells


def close(a, b):
    return max(a, b) <= 1.10 * min(a, b) + 1e-12


def pairs(calls, guard):
    for x, y in combinations(calls, 2):
        a, b = sum(x), sum(y)
        if not guard or close(a, b):
            yield (a+b)/2, sum(abs(i/a-j/b) for i, j in zip(x, y))


def average(values):
    values = list(values)
    return mean(values) if values else None


def matched(early, late):
    differences = []
    n = 0
    for day in early.values():
        supported = []
        for duration, score in day:
            refs = [average(s for d, s in other if close(d, duration))
                    for other in late.values()]
            ref = average(s for s in refs if s is not None)
            if ref is not None:
                supported.append(ref-score)
        if supported:
            differences.append(mean(supported))
            n += len(supported)
    return average(differences), n


def annual(days):
    return mean(mean(s for _, s in day) for day in days.values())


def build(cells, mode="primary"):
    years = defaultdict(dict)
    for (w, kind, day), calls in sorted(cells.items()):
        y = int(day[:4])
        scores = list(pairs(calls, mode == "guard"))
        if mode == "primary" and w in YOUNG:
            print("date", YOUNG[w], kind, day, len(calls), len(scores),
                  average(s for _, s in scores))
        if scores and (mode != "five" or len(calls) >= 5):
            years[w, kind, y][day] = scores
    return years


def evaluate(years, edges, mode="primary", omit=None):
    types, callers = defaultdict(list), defaultdict(list)
    for w, kind, a, b in edges:
        if w == omit or (mode == "contiguous" and b != a+1):
            continue
        if mode == "strict" and w in STRICT and not {a, b} <= STRICT[w]:
            continue

        def days(i, year):
            return {d: v for d, v in years.get((i, kind, year), {}).items() if d != omit}

        early, late = days(w, a), days(w, b)
        if not early or not late:
            continue
        delta = annual(late)-annual(early)
        if mode == "matched":
            delta, n = matched(early, late)
            print("supported earlier pairs", YOUNG[w], kind, a, b, n, sum(map(len, early.values())))
            if delta is None:
                continue
        if mode == "adult":
            refs = {i: (annual(days(i, b))-annual(days(i, a)))/(b-a)
                    for i in UNITS if i not in YOUNG and UNITS[i] == UNITS[w]
                    and days(i, a) and days(i, b)}
            if not refs:
                continue
            print("adult rates", YOUNG[w], kind, a, b, delta/(b-a), refs)
            delta -= mean(refs.values())*(b-a)
        types[w, kind].append(delta/(b-a))
        if omit is None:
            print(mode, YOUNG[w], kind, a, b, len(early), len(late), delta/(b-a))
    for (w, kind), values in types.items():
        callers[YOUNG[w]].append(mean(values))
    rates = {w: mean(v) for w, v in callers.items()}
    print("summary", mode, "omit", omit, sum(map(len, types.values())), rates,
          average(rates.values()))


def main(path):
    cells = select(path)
    years = build(cells)
    edges, supported = [], set()
    for w in YOUNG:
        for kind in ("1+1+3", "5R1"):
            ys = sorted(y for i, k, y in years if (w, kind) == (i, k))
            print("years", YOUNG[w], kind, [(y, len(years[w, kind, y]),
                                            annual(years[w, kind, y])) for y in ys])
            for a, b in zip(ys, ys[1:]):
                edges.append((w, kind, a, b))
                if min(len(years[w, kind, y]) for y in (a, b)) >= 2:
                    supported.add(w)
    print("repeated dates", sorted(supported), sorted({UNITS[w] for w in supported}))
    for mode in ("primary", "contiguous", "strict", "guard", "matched", "five", "adult"):
        evaluate(build(cells, mode) if mode in ("guard", "five") else years, edges, mode)
    dates = {d for w, k, a, b in edges for y in (a, b) for d in years[w, k, y]}
    used = {(w, k, d) for w, k, a, b in edges for y in (a, b) for d in years[w, k, y]}
    print("dates, cells, marks, pairs", len(dates), len(used), sum(len(cells[key]) for key in used),
          sum(len(years[w, k, int(d[:4])][d]) for w, k, d in used))
    for omit in sorted(dates | {w for w, *_ in edges}):
        evaluate(years, edges, omit=omit)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
