"""T-846: predict the within-day spread of normalized five-click shapes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S01 catalogue")
    counts = Counter()
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
            if not 2005 <= day.year <= 2012:
                continue
            counts["historical"] += 1
            if int(r["nClicks"]) != 5:
                continue
            counts["five"] += 1
            gaps = tuple(Decimal(r[f"ICI{i}"]) for i in range(1, 5))
            rows.append(((day, r["Unit"], r["CodaType"], r["IDN"]), gaps))
    copies = Counter((key[0], g) for key, g in rows)
    cells = defaultdict(list)
    for key, g in rows:
        day, unit, label, code = key
        if len(code) != 4 or not code.isdigit():
            continue
        counts["coded"] += 1
        if not label or label == "5-NOISE" or min(g) <= 0:
            continue
        counts["named"] += 1
        cells[key].append((tuple(float(x / sum(g)) for x in g), copies[day, g]))
    print(counts)
    return cells


def spread(vectors):
    return mean(sum(abs(x-y) for x, y in zip(a, b)) / 2
                for a, b in combinations(vectors, 2))


def scores(data):
    out = {}
    for key, (n, truth) in data.items():
        day, unit, label, code = key
        own, others = [], []
        for (d, u, t, i), (_, value) in data.items():
            if d < day and (u, t) == (unit, label):
                (own if i == code else others).append(value)
        if own and others:
            predictions = [median(x) for x in (own, others, own + others)]
            errors = tuple(abs(x-truth) for x in predictions)
            out[key] = (n, truth, predictions, errors)
    return out


def average(rows, detail=False):
    dates = defaultdict(list)
    for key, (n, truth, preds, errors) in sorted(rows.items()):
        dates[key[0]].append(errors)
        if detail:
            print("cell", *key, n, truth, *preds)
    by_day = []
    for d, values in dates.items():
        by_day.append(tuple(map(mean, zip(*values))))
        if detail:
            print("day", d, len(values), *by_day[-1])
    return tuple(map(mean, zip(*by_day)))


def run(cells, minimum=3, restore=False, split=False, detail=False):
    groups = {k: [v for v, copies in items if restore or copies == 1]
              for k, items in cells.items() if not split or k[2] == "1+1+3"}
    data = {k: (len(v), spread(v)) for k, v in groups.items() if len(v) >= minimum}
    out = scores(data)
    print("minimum restore split", minimum, restore, split)
    print("calls, eligible cells, targets, target calls",
          sum(map(len, groups.values())), len(data), len(out),
          sum(v[0] for v in out.values()))
    print("dates units labels codes", *(len(set(x)) for x in zip(*out)))
    print("errors", *average(out, detail))
    if detail:
        for j in (0, 1):
            for val in sorted({k[j] for k in data}):
                kept = scores({k: v for k, v in data.items() if k[j] != val})
                a, b, c = average(kept)
                print("omit", val, len(kept), b-a, c-a)


if __name__ == "__main__":
    raw = read(Path(sys.argv[1]))
    run(raw, detail=True)
    run(raw, minimum=5)
    run(raw, restore=True)
    run(raw, split=True)
