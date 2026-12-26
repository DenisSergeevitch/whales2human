"""Quadratic timing contrast on two published coda tables. Python 3.10+."""
import argparse
import csv
import hashlib
import io
import math
import random
import statistics
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path

HASHES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
PANELS = ("base", "four", "longer", "floor", "pooled", "unpaired")
MISSING = {"", "NA", "#N/A", "NAN", "NONE"}
mean = statistics.fmean


def read(path, key):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[key]:
        raise SystemExit(f"SHA-256 mismatch for {key}")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))


def rows(path, archive):
    excluded, kept = Counter(), []
    for line, row in enumerate(read(path, archive), 2):
        if archive == "S02":
            d, g, t, n = (row[k].strip() for k in ("date", "grpvar", "coda_type", "nclicks"))
        else:
            d, g, t, n = (row[k].strip() for k in ("Date", "Unit", "CodaType", "nClicks"))
            d = "-".join(reversed(d.replace("/", "-").split("-")))
        try:
            day = date(*map(int, d.split("-"))).isoformat()
        except (TypeError, ValueError):
            excluded["date"] += 1
            continue
        if g.upper() in MISSING or t.upper() in MISSING:
            excluded["group_or_type"] += 1
            continue
        m = int(float(n)) - 1
        if m < 4:
            excluded["short"] += 1
            continue
        try:
            gaps = [float(row[f"ICI{k}"]) for k in range(1, m + 1)]
        except (KeyError, ValueError):
            gaps = []
        if len(gaps) != m or not all(math.isfinite(x) and x > 0 for x in gaps):
            excluded["invalid_gaps"] += 1
            continue
        kept.append((line, day, g, t, m, gaps))
    return excluded, kept


def quadratic(z):
    """Return Q, W and the numerator of the original statistic."""
    pace = mean(z)
    x = [a - pace for a in z]
    w = math.fsum(a * a for a in x)
    b = x[0] ** 2 + x[-1] ** 2
    lag = math.fsum(a * b for a, b in zip(x, x[1:]))
    return lag + (w - b) / (len(z) - 2), w, lag + w / len(z)


def self_test():
    for m in range(4, 31):
        def weight(i, j):
            return (j == i + 1) - ((i > 0) + (j < m - 1)) / (m - 2)
        basis = [[int(i == k) for k in range(m)] for i in range(m)]
        for e in basis:
            assert abs(quadratic(e)[0]) < 1e-12
        for i, j in combinations(range(m), 2):
            v = [a + b for a, b in zip(basis[i], basis[j])]
            assert abs(quadratic(v)[0] - weight(i, j)) < 1e-12
            assert weight(i, j) >= 0 if j == i + 1 else weight(i, j) <= 0
        for k in range(m + 1):
            displaced = [int(i + 1 == k) - int(i == k) for i in range(m)]
            assert quadratic(displaced)[0] <= 1e-12
        q, w, original = quadratic(basis[0])
        assert abs(original / w - (m - 2) / (m * (m - 1))) < 1e-12


def analyze(records, panel, paired):
    cells = defaultdict(list)
    for line, d, g, t, m, gaps in records:
        if panel == "four" and m != 4 or panel == "longer" and m < 5:
            continue
        if panel == "floor" and min(gaps) <= 0.05 or panel == "unpaired" and line in paired:
            continue
        cells[d, g, "*" if panel == "pooled" else t, m].append(list(map(math.log, gaps)))
    scores = {}
    for key, mat in sorted(cells.items()):
        n, m = len(mat), key[-1]
        if n < 10:
            continue
        template = list(map(mean, zip(*mat)))
        values = [quadratic([x - u for x, u in zip(row, template)]) for row in mat]
        primary = math.fsum(q for q, w, a in values) / ((n - 1) * (m - 3))
        old = [a / w for q, w, a in values if w > 1e-18]
        part = [q / w for q, w, a in values if w > 1e-18]
        scores[key] = n, primary, mean(old), mean(part), n - len(old)
    return scores, sum(map(len, cells.values()))


def bootstrap(values):
    rng = random.Random(29553511)
    n = len(values)
    samples = sorted(mean(values[rng.randrange(n)] for _ in range(n)) for _ in range(10000))
    def quantile(f):
        k = f * (len(samples) - 1)
        i = int(k)
        return samples[i] + (k - i) * (samples[i + 1] - samples[i])
    return quantile(.025), quantile(.975)


def summary(archive, panel, scores, eligible, dates_only):
    dates = defaultdict(list)
    for k in scores:
        dates[k[0]].append(k)
    units = defaultdict(list)
    daily = {}
    for d, keys in dates.items():
        unit = "2015-03-31" if archive == "S01" and d == "2015-04-01" else d
        units[unit].append(d)
        daily[d] = mean(scores[k][1] for k in keys)
        if dates_only:
            print(archive, panel, d, unit, len(keys), sum(scores[k][0] for k in keys),
                  format(daily[d], ".15g"), sep="\t")
    if dates_only:
        return
    values = {u: mean(daily[d] for d in units[u]) for u in sorted(units)}
    def original(field):
        return mean(mean(scores[k][field] for k in keys) for keys in dates.values())
    low, high = bootstrap(list(values.values()))
    omit_unit, omit_cell = [], []
    for u, block in units.items():
        others = [v for key, v in values.items() if key != u]
        omit_unit.append(mean(others))
        for d in block:
            for k in dates[d]:
                left = [daily[e] for e in block if e != d]
                if len(dates[d]) > 1:
                    left.append(mean(scores[t][1] for t in dates[d] if t != k))
                omit_cell.append(mean(others + ([mean(left)] if left else [])))
    used = sum(v[0] for v in scores.values())
    print(archive, panel, "eligible", eligible, "small_cell", eligible - used, "used", used,
          "cells", len(scores), "dates", len(dates), "units", len(units), "positive",
          sum(v > 0 for v in values.values()), "W dropped from ratios", sum(v[4] for v in scores.values()))
    print(f"  original {original(2):+.8f} = endpoints {original(2) - original(3):+.8f}"
          f" + Q/W {original(3):+.8f} (calendar days)")
    print(f"  contrast {mean(values.values()):+.9f} interval {low:+.9f} {high:+.9f}"
          f" omit-unit {min(omit_unit):+.9f} {max(omit_unit):+.9f}"
          f" omit-cell {min(omit_cell):+.9f} {max(omit_cell):+.9f}")


def later(archive, records, scores):
    """After scoring. See posthoc.md."""
    data = defaultdict(list)
    by_day = defaultdict(list)
    by_unit = defaultdict(set)
    by_year = defaultdict(list)
    for line, d, g, t, m, gaps in records:
        if (d, g, t, m) in scores:
            data[d, g, t, m].append(list(map(math.log, gaps)))
    for key in scores:
        d = key[0]
        u = "2015-03-31" if archive == "S01" and d == "2015-04-01" else d
        by_day[d].append(scores[key][1])
        by_unit[u].add(d)
    for u in sorted(by_unit):
        by_year[u[:4]].append(mean(mean(by_day[d]) for d in by_unit[u]))
    years = sorted(by_year)
    omitted = [mean(x for y in years if y != a for x in by_year[y]) for a in years]
    print(archive, "years", len(years), "equal-year", mean(mean(by_year[y]) for y in years),
          "omit years", min(omitted), max(omitted))
    rng = random.Random(29553511)
    samples = []
    for _ in range(10000):
        draws = [by_year[years[rng.randrange(len(years))]] for _ in years]
        samples.append(mean(x for rows in draws for x in rows))
    endpoints = statistics.quantiles(samples, n=40, method="inclusive")
    print("year blocks, same unit weights", endpoints[0], endpoints[-1])

    def scatter(mat):
        template = list(map(mean, zip(*mat)))
        return [quadratic([x - u for x, u in zip(row, template)])[0] for row in mat]
    overall = mean(x for y in years for x in by_year[y])
    outcomes = []
    for key, mat in data.items():
        d, _, _, m = key
        u = "2015-03-31" if archive == "S01" and d == "2015-04-01" else d
        weight = 1 / (len(by_day[d]) * len(by_unit[u]) * len(by_unit))
        terms, n = scatter(mat), len(mat)
        total = math.fsum(terms)
        for i, term in enumerate(terms):
            revised = (total - n * term / (n - 1)) / ((n - 2) * (m - 3))
            value = overall + (revised - scores[key][1]) * weight
            outcomes.append((value, key, i, revised))
    for value, key, i, revised in (min(outcomes), max(outcomes)):
        subset = data[key][:i] + data[key][i + 1:]
        check = math.fsum(scatter(subset)) / ((len(subset) - 1) * (key[-1] - 3))
        assert abs(revised - check) < 1e-10
        print("single deletion", key[0], "cell", scores[key][1], "to", check, "overall", value)
    h = math.sqrt(3)
    for pattern in ((-3, -1, 1, 3), (-h, -h, h, h)):
        assert abs(quadratic(pattern)[0] - 6) < 1e-10


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("S02", type=Path)
    p.add_argument("S01", type=Path)
    p.add_argument("--pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--cells", action="store_true", help="Private tab-separated cell scores")
    modes.add_argument("--dates", action="store_true", help="Calendar dates and their analysis units")
    modes.add_argument("--posthoc", action="store_true", help="Year blocks and row influence")
    args = p.parse_args()
    self_test()
    paired = {int(r[k]) for r in read(args.pairs, "pairs") if r["table"] == "DominicaCodas"
              for k in ("line", "other_line")}
    for archive, path in (("S02", args.S02), ("S01", args.S01)):
        excluded, records = rows(path, archive)
        if not args.cells and not args.dates:
            print(archive, "excluded before grouping", dict(excluded), "eligible", len(records))
        if args.posthoc:
            later(archive, records, analyze(records, "base", paired)[0])
            continue
        for panel in PANELS:
            if panel == "unpaired" and archive != "S01":
                continue
            scores, eligible = analyze(records, panel, paired)
            if args.cells:
                for key, (n, primary, *_) in scores.items():
                    print(archive, panel, *key, n, format(primary, ".15g"), sep="\t")
            else:
                summary(archive, panel, scores, eligible, args.dates)


if __name__ == "__main__":
    main()
