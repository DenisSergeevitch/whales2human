"""Parameter-free check on the first and third changes in each contrast."""
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

api = run_path(str(Path(__file__).with_name("check.py")))


def polarity(i):
    return int(i > 0) - int(i < 0)


def product_sign(a, b):
    left = polarity(a[1]*b[0]-a[0]*b[1])
    right = polarity(a[3]*b[2]-a[2]*b[3])
    return left*right


def exact_gaps(path, tag, keep):
    rows = {i:[Decimal(row[f"ICI{k}"]) for k in range(1,5)]
            for i,row in api["read"](path,tag) if i in keep}
    exponent = max(-g.as_tuple().exponent for seq in rows.values() for g in seq)
    return {i:tuple(int(Fraction(g)*10**exponent) for g in seq) for i,seq in rows.items()}


def summary(archive, panel, totals, counts):
    dates = sorted(totals)
    if "--units" in sys.argv:
        for k in dates:
            count, total, tied = totals[k]
            print(archive, panel, k, total/count, tied/count, sep="\t")
        return
    values = np.array([float(totals[k][1]/totals[k][0]) for k in dates])
    ties = np.mean([float(totals[k][2]/totals[k][0]) for k in dates])
    rng = np.random.default_rng(352301)
    sims = rng.choice(values, size=(10_000,len(values))).mean(axis=1)
    ci = np.quantile(sims,[.025,.975])
    drop = [np.mean([v for d,v in zip(dates,values) if d[:4] != y])
            for y in sorted({d[:4] for d in dates})]
    print(archive, panel, *counts, len(values), int(np.sum(values>0)), int(np.sum(values<0)),
          *(f"{x:.8f}" for x in [values.mean(), *ci, min(drop), max(drop), ties,
                                 values.mean()-ties, values.mean()+ties]))


def compute(archive, path, excluded):
    cells = api["collect"](path, archive, excluded)
    gaps = exact_gaps(path, archive, {i for rows in cells.values() for i,_ in rows})
    random = np.random.default_rng(352325)
    panels = {p:defaultdict(lambda:[0,0,0]) for p in ("random","order","census")}
    raw = {p:[0,0] for p in panels}
    for key in sorted(cells):
        unit = key[0]
        if archive == "S01" and unit == "2015-04-01":
            unit = "2015-03-31"
        rows = cells[key]
        n = len(rows)
        perm = random.permutation(n)
        for panel in panels:
            if panel == "census":
                candidates = combinations(range(n),2)
                w = Fraction(1, n-1+n%2)
            else:
                indexes = perm if panel == "random" else range(n)
                candidates = zip(indexes[::2], indexes[1::2])
                w = Fraction(1)
            count, delta, ties = 0,0,0
            for i,j in candidates:
                a,x = rows[i]
                b,y = rows[j]
                if api["direction"](x,y) is None:
                    continue
                s = product_sign(gaps[a],gaps[b])
                count += 1
                delta += s
                ties += s == 0
            raw[panel][0] += count
            raw[panel][1] += ties
            for k, value in enumerate((count, delta, ties)):
                panels[panel][unit][k] += w*value
    for panel, values in panels.items():
        summary(archive,panel,values,raw[panel])


if __name__ == "__main__":
    # Shift only click three later or earlier while preserving total duration.
    for delta in (-1, 1):
        assert product_sign([100,100+delta,100-delta,100],[100]*4) == 1
    exclude = {int(r[k]) for _,r in api["read"]("tools/coda-pairs.csv","pairs")
               if r["table"]=="DominicaCodas" for k in ("line","other_line")}
    if "--units" not in sys.argv:
        print("archive panel pairs ties units positive negative mean lo hi drop_min drop_max tie_fraction worst_low worst_high")
    pacific, dominica = [s for s in sys.argv[1:] if s != "--units"]
    compute("S02", pacific, exclude)
    compute("S01", dominica, exclude)
