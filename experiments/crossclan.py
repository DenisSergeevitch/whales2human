"""Compare same-clan and same-area donors for a 27-category opening."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import argparse
import csv

import numpy as np


def load(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("unexpected S02")
    groups = defaultdict(list)
    counts, keys = Counter(), set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, r in enumerate(csv.DictReader(source), 2):
            counts["rows"] += 1
            try:
                d = date.fromisoformat(r["date"])
            except ValueError:
                counts["invalid date"] += 1
                continue
            key = d, r["grpvar"], r["coda_number"]
            if key in keys:
                raise ValueError(f"duplicate on {line}")
            keys.add(key)
            if r["clan_name"] in ("", "#N/A") or r["loc"] in ("", "#N/A"):
                counts["missing labels"] += 1
                continue
            gaps = [Decimal(r[f"ICI{i}"] or "0") for i in range(1, 5)]
            if int(r["nclicks"]) < 5 or min(gaps) <= 0:
                counts["short"] += 1
                continue
            shape = 0
            for a, b in zip(gaps, gaps[1:]):
                shape = shape*3 + (0 if 10*b < 9*a else 2 if 10*b > 11*a else 1)
            groups[r["loc"], r["clan_name"], d.year].append((line, d, shape))
    eligible = {k: rows for k, rows in groups.items() if len(rows) >= 20}
    print(dict(counts), "small cells/rows", len(groups)-len(eligible),
          sum(len(v) for v in groups.values() if len(v) < 20))
    print("eligible cells/rows", len(eligible), sum(map(len, eligible.values())))
    return eligible


def losses(pool, n, rng):
    """Mean log loss over reference sets, retaining every possible target."""
    pool = np.asarray(pool)
    table = np.zeros(27)
    for _ in range(200):
        draw = rng.choice(pool, n, replace=False)
        table -= np.log2((np.bincount(draw, minlength=27)+.5)/(n+13.5))
    return table/200


def libraries(groups):
    tables = {}
    rng = np.random.default_rng(3215)
    sizes = Counter()
    for target in sorted(groups):
        area, clan, year = target
        same_clan, same_area, pooled = [], [], []
        for (a, c, y), rows in sorted(groups.items()):
            if y >= year:
                continue
            shapes = [s for _, _, s in rows]
            pooled.extend(shapes)
            if c == clan and a != area:
                same_clan.extend(shapes)
            if a == area and c != clan:
                same_area.extend(shapes)
        n = min(200, len(same_clan), len(same_area))
        if n == 0:
            sizes[bool(same_clan), bool(same_area)] += 1
            continue
        tables[target] = np.array([losses(pool, n, rng) for pool in (same_clan, same_area, pooled)])
        mean = tables[target][:, [s for _, _, s in groups[target]]].mean(axis=1)
        print("cell", *target, len(groups[target]), len(same_clan), len(same_area), n, *np.round(mean, 6))
    print("excluded cells by (has clan, has area)", dict(sizes))
    return tables


def evaluate(groups, tables, excluded):
    days, areas, cases = defaultdict(list), defaultdict(list), []
    cells = [k for k in tables if k[0] != excluded]
    for key in cells:
        for line, day, shape in groups[key]:
            row = tables[key][:, shape]
            days[day].append(row)
            areas[key[0], day].append(row)
            cases.append((row[1]-row[0], line, day, *row))
    print("excluded", excluded or "none", "cells, dates, calls, areas, clans, years", len(cells),
          len(days), len(cases), *(len({k[i] for k in cells}) for i in range(3)))
    by_area = defaultdict(list)
    for (a, d), v in sorted(areas.items()):
        by_area[a].append(np.mean(v, axis=0))
    for a, values in by_area.items():
        print("area", a, len(values), *np.round(np.mean(values, axis=0), 6))
    matrix = []
    for day, v in sorted(days.items()):
        matrix.append(np.mean(v, axis=0))
        print(day, len(v), *np.round(matrix[-1], 6))
    matrix = np.asarray(matrix)
    gain = matrix[:, 1:]-matrix[:, [0]]
    leave = (gain.sum(axis=0)-gain)/(len(days)-1)
    index = np.random.default_rng(32150).integers(len(days), size=(10000, len(days)))
    print("means clan/area/pooled", matrix.mean(axis=0), "gain", gain.mean(axis=0))
    print("date wins", (gain > 1e-12).sum(axis=0), "ties", (abs(gain) <= 1e-12).sum(axis=0))
    print("95%", np.quantile(gain[index].mean(axis=1), [.025, .975], axis=0))
    print("omit min/max", leave.min(axis=0), leave.max(axis=0))
    print("worst", min(cases), "best", max(cases))


def swap(groups, tables):
    # Exchange labels between complete target cells. Each assigned label
    # selects its own frozen pair of equally sized reference sets.
    blocks = defaultdict(list)
    for key in tables:
        blocks[key[0], key[2]].append(key)
    multi = [b for b in blocks.values() if len(b) > 1]
    counts = Counter(d for block in multi for k in block for _, d, _ in groups[k])
    print("swappable area-years, cells, dates, calls", len(multi), sum(map(len, multi)),
          len(counts), sum(counts.values()))
    if not multi:
        return
    rng = np.random.default_rng(32151)
    observed, shuffled = 0, np.zeros(999)
    for block in multi:
        size = len(block)
        score = np.zeros((size, size))
        for i, target in enumerate(block):
            shape = [s for _, _, s in groups[target]]
            weights = [1/(counts[d]*len(counts)) for _, d, _ in groups[target]]
            for j, donor in enumerate(block):
                gain = tables[donor][1]-tables[donor][0]
                score[i, j] = gain[shape] @ weights
        observed += np.trace(score)
        for r in range(999):
            shuffled[r] += score[np.arange(size), rng.permutation(size)].sum()
    exceeds = sum(shuffled >= observed-1e-12)
    print("swappable gain, shuffled mean, as good or better, upper tail",
          observed, shuffled.mean(), exceeds, (1+exceeds)/1000)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    groups = load(args.source)
    tables = libraries(groups)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("line date shape clan area pooled".split())
        for key, matrix in tables.items():
            for line, day, shape in groups[key]:
                out.writerow([line, day, shape, *matrix[:, shape]])
    for excluded in ("", "GAL"):
        evaluate(groups, tables, excluded)
    swap(groups, tables)


if __name__ == "__main__":
    main()
