"""Run on the independently checked T-3240 private case file."""
from collections import Counter, defaultdict
import json
from math import isclose
from statistics import fmean, pvariance
import sys


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def compare(rows, model, prior):
    x = [r["x"] for r in rows]
    y = [r["outcome"] for r in rows]
    f = [r["prediction"][model] for r in rows]
    center = fmean(x)

    def errors(values):
        return [(a - b)**2 for a, b in zip(values, y)]

    def pull(values):
        return errors(.75*a + .25*b for a, b in zip(f, values))

    base = errors(f)
    real = pull(x)
    constant = fmean(pull([center]*len(x)))
    rotated = fmean(fmean(pull(x[k:] + x[:k])) for k in range(len(x)))
    assert isclose(rotated, constant + pvariance(x)/16, abs_tol=1e-12)
    wins = sum(a < b for a, b in zip(real, base))
    losses = sum(a > b for a, b in zip(real, base))
    worst = max(range(len(x)), key=lambda i: real[i] - base[i])
    return (fmean(base), fmean(real), rotated, constant, fmean(pull([prior]*len(x)))), wins, losses, rows[worst]["target"]


with open(sys.argv[1], encoding="utf8") as source:
    cases = [r for r in map(json.loads, source) if r["status"] == "scored"]
assert Counter(r["group"] for r in cases) == {"sw05_199": 46, "sw17_182": 18, "sw17_186": 28}
groups = defaultdict(lambda: defaultdict(list))
for row in cases:
    groups[row["group"]][row["a"], row["b"]].append(row)

means = {g: fmean(fmean(r["x"] for r in rows) for rows in directions.values())
         for g, directions in groups.items()}
for name in ("history", "joint"):
    print(name, "base paired rotated constant training")
    dates = {}
    for group, directions in groups.items():
        prior = fmean(v for g, v in means.items() if g != group)
        scores = []
        for (a, b), rows in directions.items():
            score, wins, losses, target = compare(rows, name, prior)
            scores.append(score)
            print(a, b, len(rows), "W/L", wins, losses, "max cost row", target)
        dates[group] = average(scores)
        print(group, *("%.8f" % n for n in dates[group]))
    for omit in [None, *dates]:
        result = average([v for g, v in dates.items() if g != omit])
        print("omit", omit, *("%.8f" % n for n in result))
