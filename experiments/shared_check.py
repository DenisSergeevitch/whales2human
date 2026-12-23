"""T-873 follow-up and independent check by counting subsets per winning row."""
from itertools import permutations
from math import comb
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import pandas as pd


def parse(path, dom):
    df = pd.read_csv(path, keep_default_na=False)
    df.columns = df.columns.str.lower()
    if dom:
        df = df.loc[df.codanum2018.between(1, 4930)]
    else:
        df = df.loc[df["loc"] == "HEL"]
    for i, row in df.loc[df.nclicks.isin([5, 6])].iterrows():
        day = pd.to_datetime(row.date, format="%d/%m/%Y" if dom else "%m/%d/%Y")
        g = np.array([float(row[f"ici{k}"]) for k in range(1, int(row.nclicks))])
        if min(g) > 0:
            yield day, i+2, g


def count(a, b):
    # For a strict win by reference i, allow only larger opposite
    # distances and no better same-side match. Break same-side ties by index.
    candidates = np.where(a < b-1e-12)[0]
    x = a[candidates, None]
    tie = (np.abs(a-x) <= 1e-12) & (np.arange(len(a)) > candidates[:, None])
    allowed = ((a > x+1e-12) | tie) & (b > x+1e-12)
    return sum(comb(n, 9) for n in allowed.sum(axis=1))


def evaluate(g, bank):
    def distances(v):
        return np.abs(bank-v/v.sum()).sum(axis=1)
    a, b = distances(g[:-1]), distances(g[1:])
    total = comb(len(bank), 10)
    far = int(np.sum(np.minimum(a, b) > 0.10+1e-12))
    return 0.5+(count(a, b)-count(b, a))/(2*total), 2*comb(far, 10) <= total


def report(groups, mode):
    cells = []
    for source in range(2):
        for target in range(2):
            days = defaultdict(list)
            for (area, day, line), (values, flags) in groups.items():
                if area != target:
                    continue
                if mode == "original" and not flags[:, 0].all():
                    continue
                if mode == "all" and not flags.all():
                    continue
                days[day].append(values[source])
            print(mode, source, target, sum(map(len, days.values())), "targets", len(days), "dates")
            if not days:
                return
            cells.append(np.mean([np.mean(v, axis=0) for v in days.values()], axis=0))
    a, b, c, d = cells
    scores = 100*(a-b-c+d)
    print("interactions", scores, "mean", scores.mean(), "drop", scores[0]-scores.mean())


if __name__ == "__main__":
    regions = [list(parse(Path(sys.argv[i]), i == 1)) for i in (1, 2)]
    banks = [np.array([g/g.sum() for d, _, g in area if d.year <= 2005 and len(g) == 4])
             for area in regions]
    groups = {}
    for j, area in enumerate(regions):
        for d, line, g in area:
            if d.year <= 2005 or len(g) != 5:
                continue
            values = np.zeros((2, 6))
            flags = np.zeros((2, 6), dtype=bool)
            for i, bank in enumerate(banks):
                for k, order in enumerate(permutations([1, 2, 3])):
                    values[i,k], flags[i,k] = evaluate(g[[0, *order, 4]], bank)
                if "--details" in sys.argv:
                    print("case", i, j, d.date(), line, *values[i])
            groups[j, d, line] = values, flags
    for mode in ("full", "original", "all"):
        report(groups, mode)
