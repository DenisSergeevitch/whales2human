"""Grade blind submissions against the frozen targets.

Usage: python3 -I experiments/plan-only/grade.py
Reads targets.csv and blind.csv beside this file. Standard library only.
"""
import collections
import csv
import math
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
CONTROL = "53"
SIGNED = [
    ("2", "held-out log loss without the cue", "held-out log loss with the cue"),
    ("4", "Context Brier on 061b", "Context plus cue"),
    ("6", "loss at X before interactions", "loss at X with interactions"),
    ("6", "loss at 250 ms before interactions", "loss at 250 ms with interactions"),
    ("8", "shared Brier over equal pairs", "shared plus lull Brier"),
    ("13", "own nearest completed and guarded errors 248a to b", None),
    ("13", "own nearest completed and guarded errors 250a to b", None),
    ("14", "context C on 1 July", "pace F on 1 July"),
    ("14", "context C on 5 July", "pace F on 5 July"),
    ("18", "forward difference in seconds", None),
    ("23", "pooled skill", None),
    ("24", "C log loss", "F log loss"),
    ("26", "equal-date concordance in percent", "rotation reference in percent"),
]


def rows(name):
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def agrees(kind, published, blind):
    if kind != "score":
        return published == blind
    pairs = list(zip(published.split(), blind.split(), strict=True))
    return all(abs(Decimal(b) - Decimal(p)) <= Decimal(1).scaleb(Decimal(p).as_tuple().exponent)
               for p, b in pairs)


def wilson(k, n, z=1.959964):
    centre = (k + z * z / 2) / (n + z * z)
    half = z / (n + z * z) * math.sqrt(k * (n - k) / n + z * z / 4)
    return f"{k}/{n} ({100 * (centre - half):.0f} to {100 * (centre + half):.0f}%)"


def effect(values, rank, first, second):
    """Baseline minus update, own minus nearest errors, or the signed score itself."""
    numbers = [Decimal(x) for x in values[rank, first].split()]
    if second:
        return numbers[0] - Decimal(values[rank, second])
    return numbers[0] - numbers[1] if len(numbers) > 1 else numbers[0]


def signs(published, blind):
    same = collections.defaultdict(list)
    for item in SIGNED:
        a, b = effect(published, *item), effect(blind, *item)
        same[item[0]].append(a * b > 0)
        print(f"{item[0]:>2}  published {a:+}  blind {b:+}  {item[1]}")
    return sum(map(all, same.values())), len(same)


def main():
    blind = {(r["rank"], r["quantity"]): r["blind"] for r in rows("blind.csv")}
    checks = collections.defaultdict(list)
    for t in rows("targets.csv"):
        value = blind[t["rank"], t["quantity"]]
        ok = bool(value) and agrees(t["kind"], t["published"], value)
        checks[t["rank"]].append((t, value, ok))
    grades = {}
    for rank, items in checks.items():
        if any(not value for _, value, _ in items):
            grade = "D"
        elif not all(ok for t, _, ok in items if t["kind"] == "verdict"):
            grade = "C"
        else:
            grade = "A" if all(ok for *_, ok in items) else "B"
        grades[rank] = grade
        print(f"{rank:>2}  {grade}  {sum(ok for *_, ok in items)}/{len(items)} targets agree")
        for t, value, ok in items:
            if not ok:
                print(f"      {t['quantity']}: published {t['published']}, blind {value or 'none'}")
    print("control", grades[CONTROL])
    for label, left_out in (("12 plans", {CONTROL}), ("without rank 13", {CONTROL, "13"})):
        sample = [g for rank, g in grades.items() if rank not in left_out]
        numbers = [ok for rank, items in checks.items() if rank not in left_out
                   for t, _, ok in items if t["kind"] != "verdict"]
        print(label)
        print("  same verdict", wilson(sum(g in "AB" for g in sample), len(sample)))
        print("  every number", wilson(sample.count("A"), len(sample)))
        print(f"  numbers that agree {sum(numbers)}/{len(numbers)}")
    published = {(r["rank"], r["quantity"]): r["published"] for r in rows("targets.csv")}
    print("signed effects")
    print("same sign in {} of {} plans".format(*signs(published, blind)))


if __name__ == "__main__":
    main()
