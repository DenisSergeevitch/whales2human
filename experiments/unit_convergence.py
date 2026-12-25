"""Compare changes in distance to fixed rosters of own and outside adults."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from math import floor, log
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


def center(vectors):
    return tuple(map(mean, zip(*vectors)))


def distance(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))


def index(cells, mode, omit):
    table = defaultdict(lambda: defaultdict(dict))
    for (w, kind, day), calls in sorted(cells.items()):
        y = int(day[:4])
        if omit in (w, UNITS[w], day):
            continue
        if mode == "strict" and w in STRICT and y not in STRICT[w]:
            continue
        bins = defaultdict(list)
        for g in calls:
            d = sum(g)
            k = floor(log(d, 1.10) * (2 if mode == "half" else 1))
            bins[k].append(tuple(t/d for t in g))
        for k, vectors in bins.items():
            table[kind, y, k][w][day] = (center(vectors), len(vectors))
    return table


def score(cells, edges, mode="main", omit=None, verbose=False):
    data = index(cells, mode, omit)
    kinds, whales = defaultdict(list), defaultdict(list)
    totals, used, repeated = Counter(), {}, set()
    for w, kind, a, b in edges:
        common = set.intersection(*[
            {k for (t, year, k), row in data.items() if t == kind and year == y and w in row}
            for y in (a, b)])
        focal = {d for (i, t, d) in cells if i == w and t == kind}
        scores, dates = [], set()
        counts = Counter()
        for k in sorted(common):
            counts["young"] += 1
            rows = [data[kind, y, k] for y in (a, b)]
            days = {(i, y): {d: v for d, v in row[i].items()
                             if i == w or mode != "disjoint" or d not in focal}
                    for y, row in zip((a, b), rows) for i in row}
            panel = sorted(i for i in rows[0] if i not in YOUNG and
                           days[i, a] and days.get((i, b)))
            units = sorted({UNITS[i] for i in panel})
            own = UNITS[w]
            counts["own"] += own in units
            counts["other"] += bool(set(units) - {own})
            if own not in units or len(units) < 2:
                continue
            counts["both"] += 1
            vectors = {}
            for i in [w] + panel:
                for y in (a, b):
                    vectors[i, y] = center(v for v, n in days[i, y].values())
                    for d, (_, n) in days[i, y].items():
                        used[i, kind, d, k] = n
                        if i == w:
                            dates.add(d)
            values = []
            for y in (a, b):
                ref = a if mode == "frozen" else y
                dist = {u: mean(distance(vectors[w, y], vectors[i, ref])
                                for i in panel if UNITS[i] == u) for u in units}
                values.extend([dist[own], mean(dist[u] for u in units if u != own)])
            scores.append(values)
            if verbose:
                print(" bin", k, panel, *(round(x, 6) for x in values))
        totals.update(counts)
        if verbose:
            print(YOUNG[w], kind, a, b, dict(counts), sorted(dates))
        if scores:
            if all(sum(int(d[:4]) == y for d in dates) >= 2 for y in (a, b)):
                repeated.add(w)
            kinds[w, kind].append(center(scores))
    for (w, kind), values in kinds.items():
        whales[w].append(center(values))
    def report(key, values):
        e, f, g, h = center(values)
        gain = (e-g)-(f-h)
        if verbose:
            print(key, *(round(x, 7) for x in (e, f, g, h, gain)))
        return gain
    if verbose:
        print(totals, "repeated", sorted(repeated))
        for w, v in whales.items():
            report(YOUNG[w], v)
        for young in (True, False):
            subset = {key: n for key, n in used.items() if (key[0] in YOUNG) == young}
            print("young" if young else "adult", sum(subset.values()),
                  sorted({d for _, _, d, _ in subset}))
    gain = report(mode, [center(v) for v in whales.values()]) if whales else None
    return len(whales), totals["both"], gain


def main(path):
    cells = select(path)
    years = defaultdict(set)
    for i, t, d in cells:
        if i in YOUNG:
            years[i, t].add(int(d[:4]))
    edges = [(i, t, a, b) for (i, t), ys in sorted(years.items())
             for a, b in zip(sorted(ys), sorted(ys)[1:])]
    print("years", sorted((YOUNG[w], t, sorted(v)) for (w, t), v in years.items()))
    for mode in ("main", "frozen", "disjoint", "half", "strict"):
        print(mode, score(cells, edges, mode, verbose=mode == "main"))
    for group in (YOUNG, set(UNITS)-set(YOUNG), set(UNITS.values()),
                  {d for _, _, d in cells}):
        for key in sorted(group):
            print("omit", key, score(cells, edges, omit=key))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
