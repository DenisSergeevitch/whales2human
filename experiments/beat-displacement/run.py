"""Replay from the repository root. Python 3.10+ standard library."""

from pathlib import Path
import hashlib
import csv

source = Path("experiments/descent-beat/dates.csv")
assert hashlib.sha256(source.read_bytes()).hexdigest() == "04703ec5263b4e62350af4853f8beeee64f4ac10ecbfbed5713a13bf45c1de5a"
with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

from math import sqrt


def measure(rs):
    n = sum(int(r["dives"]) for r in rs)
    total = [0.] * 8
    for r in rs:
        w = int(r["dives"]) / n
        a, b = float(r["rmse_without_beat_m"]), float(r["rmse_with_beat_m"])
        d = b*b-a*a
        low, high = (a-b)**2, (a+b)**2
        best = (a-b)**2/4-a*a
        worst = (a+b)**2/4-a*a
        assert abs(best - (d/2-high/4)) < 1e-7
        assert abs(worst - (d/2-low/4)) < 1e-7
        # Upper bound on best cost, lower bound on worst cost.
        ub = (abs(a-b)+.1)**2/4-(a-.05)**2
        lb = (a+b-.1)**2/4-(a+.05)**2
        terms = [a*a, d, low, high, best, worst, ub, lb]
        for i, x in enumerate(terms):
            total[i] += w*x
    base, d, lo, hi, c1, c2, ub, lb = total
    return [n, 100*d/base, sqrt(max(0,d)), sqrt(max(0,2*d)),
            sqrt(lo), sqrt(hi), c1, c2, ub, lb]


def fmt(x):
    return " ".join(f"{v:.3f}" for v in x)


print("excluded", sum(r["set"] not in ("A","B") for r in rows))
print("dives %loss RMS-limit RMS-half RMS-min RMS-max best worst best-upper worst-lower (m or m²)")
for group in ["A","B"]:
    sub = [r for r in rows if r["set"] == group]
    print(group, len(sub), "dates", fmt(measure(sub)))
    omitted = {}
    for skip in sub:
        omitted[skip["date"]] = measure([r for r in sub if r != skip])
    print("leave-one-date min", fmt(map(min, zip(*omitted.values()))))
    print("leave-one-date max", fmt(map(max, zip(*omitted.values()))))
    if "pm13_057" in omitted:
        print("without pm13_057", fmt(omitted["pm13_057"]))
    print("ambiguous omissions", sum(x[-2] < 0 < x[-1] for x in omitted.values()))
