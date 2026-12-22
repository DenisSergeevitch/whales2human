"""Locate the hidden first gap among six cyclically ordered intervals."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}


def load(folder, source):
    relative = source + "/" + FILES[source]
    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    path = folder / relative
    if hashlib.sha256(path.read_bytes()).hexdigest() + "  " + relative not in manifest:
        raise ValueError(f"Check version of {relative}")
    counts, seen, rows = Counter(), defaultdict(list), []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            if source == "S01":
                day = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
                if not 2005 <= day.year <= 2012:
                    counts["other year"] += 1
                    continue
                n = int(r["nClicks"])
            elif source == "S02":
                if len(r["date"]) != 10 or r["date"][:4] != r["year"]:
                    counts["bad date"] += 1
                    continue
                day = date.fromisoformat(r["date"])
                n = int(r["nclicks"])
            else:
                day = datetime.strptime(r["date"], "%Y%m%d").date()
                n = 1 + max(int(k[3:]) for k, v in r.items()
                            if k.startswith("ICI") and F(v or 0))
            if n != 7:
                counts["other length"] += 1
                continue
            gaps = tuple(F(r[f"ICI{i}"] or 0) * 1000 for i in range(1, 7))
            if min(gaps) < 15:
                counts["short"] += 1
                continue
            if any(all(abs(x-y) < 2 for x, y in zip(gaps, old)) for old in seen[day]):
                counts["near copy"] += 1
                continue
            seen[day].append(gaps)
            rows.append((day.isoformat(), line, gaps, r.get("loc")))
    print(source, dict(counts), "kept", len(rows), "dates", len(seen))
    return rows


def ranks(gaps):
    return tuple(sum(v < g for v in gaps) + F(1 + gaps.count(g), 2) for g in gaps)


def average(vectors):
    return tuple(map(mean, zip(*vectors)))


def fit(rows, by_date=True):
    groups = defaultdict(list)
    for day, _, gaps, _ in rows:
        groups[day if by_date else "all"].append(ranks(gaps))
    w = average(map(average, groups.values()))
    pooled = (w[0],) + (mean(w[1:5]),) * 4 + (w[5],)
    return w, pooled


def choices(gaps, weights):
    ranks_here = ranks(gaps)
    values = []
    for j in range(6):
        rotated = ranks_here[j:] + ranks_here[:j]
        dots = [sum(a*b for a, b in zip(rotated, w)) for w in weights]
        values.append([*dots, gaps[j-1], gaps[j-1] / gaps[j]])
    # All best offsets. Only the evaluator knows that 0 is the catalogue cut.
    return [tuple(j for j, v in enumerate(col) if v == max(col)) for col in zip(*values)]


def fmt(vec):
    return " ".join(f"{float(x):.6f}" for x in vec)


def summary(label, rows, weights, details=False):
    groups, outcomes = defaultdict(list), []
    for day, line, gaps, _ in rows:
        offsets = choices(gaps, weights)
        scores = tuple(F(0 in js, len(js)) for js in offsets)
        groups[day].append(scores)
        outcomes.append(scores)
        if details:
            print("row", label, day, line, *["".join(map(str, js)) for js in offsets])
    days = {d: average(groups[d]) for d in sorted(groups)}
    print(label, "rows", len(rows), "dates", len(days), "score", fmt(average(days.values())))
    print("unique hit/shared hit/miss",
          *[(x.count(1), len(x)-x.count(1)-x.count(0), x.count(0)) for x in zip(*outcomes)])
    largest = max(days, key=lambda d: len(groups[d]))
    print("omit", largest, len(groups[largest]), fmt(average(days[d] for d in days if d != largest)))
    if details:
        for d, s in days.items():
            print("date", label, d, len(groups[d]), fmt(s))
    if label != "S02":
        return
    # Descriptive checks after the primary score.
    for col in (1, 3):
        print("full beats / loses to", ("", "pool", "", "ratio")[col],
              sum(x[0] > x[col] for x in outcomes), sum(x[0] < x[col] for x in outcomes))
    gain = {d: x[0]-x[1] for d, x in days.items()}
    years = sorted({d[:4] for d in days})
    drops = [mean(g for d, g in gain.items() if d[:4] != y) for y in years]
    print("omit year", len(years), fmt([min(drops), max(drops)]))
    rng = random.Random(275)
    data = list(map(float, gain.values()))
    draws = sorted(sum(rng.choices(data, k=len(data))) / len(data) for _ in range(10000))
    print("paired gain", fmt([mean(data), draws[249], draws[9749]]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true", help="include all winning offsets and dates")
    args = parser.parse_args()
    train = load(args.folder, "S01")
    weights, alt = fit(train), fit(train, False)
    print("date weights", fmt(weights[0]), "row weights", fmt(alt[0]))
    largest, count = Counter(r[0] for r in train).most_common(1)[0]
    print("largest training date", largest, count)
    smaller = [r for r in train if r[0] != largest]
    print("columns: full pooled longest ratio")
    for source in ("S02", "S03"):
        rows = load(args.folder, source)
        summary(source, rows, weights, args.rows)
        summary(source + " row fit", rows, alt)
        # Added after scoring: isolate the influence of one training date.
        summary(source + " omit largest training date", rows, fit(smaller))
        if source == "S02":
            summary("outside GAL", [r for r in rows if r[3] != "GAL"], weights)


if __name__ == "__main__":
    main()
