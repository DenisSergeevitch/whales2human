"""Earlier outside area-years where both donor arms were recorded together."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import comb, fsum, log2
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


def losses(pool, k):
    """Mean log loss for a uniformly sampled k-subset of this arm."""
    n = len(pool)
    normalizer = comb(n, k)
    counts = Counter(pool)

    def expected(h):
        return fsum(comb(h, j)*comb(n-h, k-j)/normalizer * log2((k+13.5)/(j+.5))
                    for j in range(max(0, k+h-n), min(h, k)+1))

    return [expected(counts[i]) for i in range(27)]


def libraries(groups):
    blocks = defaultdict(dict)
    before = Counter()
    for target in sorted(groups):
        a, c, y = target
        if not any(b == a and v != c and t < y for b, v, t in groups):
            continue
        elsewhere = [(b, t) for b, v, t in groups if v == c and b != a and t < y]
        if not elsewhere:
            continue
        before["cells"] += 1
        before["calls"] += len(groups[target])
        for b, t in sorted(elsewhere):
            other = [s for (area, clan, year), rows in groups.items()
                     if (area, year) == (b, t) and clan != c for _, _, s in rows]
            if not other:
                continue
            same = [s for _, _, s in groups[b, c, t]]
            k = min(200, len(same), len(other))
            print("target and donors", *target, len(groups[target]), b, t, len(same), len(other), k)
            blocks[target][b, t] = np.array([losses(pool, k) for pool in (same, other, same+other)])
    print("eligible before matching", dict(before))
    return blocks


def evaluate(groups, blocks, mode, omit=None):
    days, misses, included = defaultdict(list), [], []
    for target, tables in blocks.items():
        if mode == "nonGAL" and target[0] == "GAL":
            continue
        keys = [k for k in tables if k != omit]
        if not keys:
            continue
        if mode == "latest":
            last = max(y for a, y in keys)
            keys = [k for k in keys if k[1] == last]
        included.append(target)
        matrix = np.mean([tables[k] for k in keys], axis=0)
        for line, day, shape in groups[target]:
            row = matrix[:, shape]
            days[day].append(row)
            misses.append((row[1]-row[0], line, day, *row))
    if not days:
        print(mode, omit, "no remaining cases")
        return
    a = []
    for day in sorted(days):
        a.append(np.mean(days[day], axis=0))
        if mode == "all":
            print(day, len(days[day]), *np.round(a[-1], 6))
    a = np.asarray(a)
    gain = a[:, 1:]-a[:, [0]]
    print(mode, omit, "cells,clans,days,calls", len(included), len({c for _, c, _ in included}),
          len(days), len(misses), "means", a.mean(axis=0), "gains", gain.mean(axis=0))
    if mode != "all":
        return
    print("wins, ties", (gain > 1e-12).sum(axis=0), (abs(gain) <= 1e-12).sum(axis=0))
    print("worst", min(misses), "best", max(misses))
    if len(days) > 1:
        leave = (gain.sum(axis=0)-gain)/(len(days)-1)
        index = np.random.default_rng(3290).integers(len(days), size=(10000, len(days)))
        print("95%", np.quantile(gain[index].mean(axis=1), [.025, .975], axis=0))
        print("omit min/max", leave.min(axis=0), leave.max(axis=0))


def challenge(groups, blocks, writer):
    counts = Counter(d for t in blocks for _, d, _ in groups[t])
    contribution = Counter()
    for target, tables in blocks.items():
        for (area, year), matrix in tables.items():
            for line, d, x in groups[target]:
                scores = matrix[:, x]
                writer.writerow([line, area, year, *scores])
                contribution[area, year] += (scores[1]-scores[0])/len(tables)/counts[d]/len(counts)
    if not contribution:
        return
    v = np.array([contribution[k] for k in sorted(contribution)])
    if len(v) <= 16:
        signs = np.array(list(product([-1, 1], repeat=len(v))))
    else:
        signs = np.random.default_rng(32901).choice([-1, 1], size=(9999, len(v)))
        signs = np.vstack((signs, np.ones(len(v))))
    above = (signs @ v >= v.sum()-1e-12)
    print("donor blocks", len(v), "contributions", v, "tail", above.sum(), len(signs), above.mean())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    groups = load(args.source)
    blocks = libraries(groups)
    for mode in ("all", "nonGAL", "latest"):
        evaluate(groups, blocks, mode)
    for omit in sorted({k for v in blocks.values() for k in v}):
        evaluate(groups, blocks, "drop", omit)
    with args.details.open("x", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow("line donor_area donor_year same other pooled".split())
        challenge(groups, blocks, writer)


if __name__ == "__main__":
    main()
