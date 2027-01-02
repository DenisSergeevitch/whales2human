"""Replay from the repository root. Python 3.10+ standard library."""

from pathlib import Path
import hashlib
import csv

source = Path("experiments/buzz-search/cases.csv")
assert hashlib.sha256(source.read_bytes()).hexdigest() == "60fd20b8b3921bcbfcead4e779f303de3a99358993849622b74ff4c0b77734a5"
with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

from collections import defaultdict
from fractions import Fraction
from statistics import mean

dates = ["sw18_140", "sw19_241", "sw03_253", "sw19_255", "sw19_259"]


def evaluate(rs):
    strata = defaultdict(list)
    table = [0] * 4
    for r in rs:
        a, b = [int(r[k]) > 0 for k in ("gain", "sham_gain")]
        table[2*a+b] += 1
        strata[r["tag"], r["pair"]].append((a, b))
    expected = Fraction()
    direct = Fraction()
    for cell in strata.values():
        x, y = zip(*cell)
        expected += Fraction(sum(x)*sum(y), len(cell))
        # Every sham has each partner exactly once across cyclic shifts.
        direct += Fraction(sum(a and b for a in x for b in y), len(cell))
    assert direct == expected
    excess = (table[3]-expected) / len(rs)
    print(len(rs), *reversed(table), round(float(expected), 3), round(float(excess), 5))
    return excess


print("raw", len(rows), "outside dates", sum(r["tag"][:-1] not in dates for r in rows))
for stable in [False, True]:
    print("stable", stable, "date listed n both real-only earlier-only neither expected excess-rate")
    scores = {}
    for date in dates:
        orig = [r for r in rows if r["tag"][:-1] == date]
        rs = [r for r in orig if r["real"] == r["sham"] == "ok"
              and (not stable or r["stable"] == "1")]
        if not rs:
            print(date, "unsupported")
            continue
        print(date, len(orig), end=" ")
        scores[date] = evaluate(rs)
    for omit in [None] + list(scores):
        s = mean(v for d,v in scores.items() if d != omit)
        print("omit", omit, round(float(s), 6))
