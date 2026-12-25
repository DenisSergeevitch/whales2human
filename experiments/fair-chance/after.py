"""Counts made after scoring: numbers per page, distance to a fair test, and the two rules.

python3 after.py first.csv     run in this folder; a later row for a page replaces an earlier one
"""
import sys
from collections import Counter
from math import ceil

from score import UNFAIR, VERDICTS, number, plausible, read, verdict


def state(row):
    want, mde = plausible(row), number(row, "mde")
    if row["ceiling"] == "yes":
        return "pass rule out of reach"
    if not want or mde is None:
        return "not computable"
    return "could find it" if mde <= want else "could not find it"


def excludes(row):
    want, high = plausible(row), number(row, "high")
    return row["bound"] == "yes" or bool(want and high is not None and high < want)


tests = {p: r for p, r in read(sys.argv[1]).items() if verdict(r) in VERDICTS[:5]}
print(len(tests), "whale tests:", dict(Counter(map(state, tests.values()))))
flat = {p: r for p, r in tests.items() if r["wording"] == "no_effect"}
missing = [p for p, r in flat.items() if not excludes(r)]
print(f"rule a: {len(flat)} retired without a caution, {len(missing)} of them exclude nothing:", *missing)
print("rule b: planted effect", dict(Counter(r["planted"] for r in tests.values())))
print("units needed for the planned size:")
for p, r in tests.items():
    want, mde = plausible(r), number(r, "mde")
    if verdict(r) in (UNFAIR, "left open and said so"):
        need = str(ceil(int(r['units']) * (mde / want) ** 2)) if want and mde is not None else "not computable"
        print(f"  {p:26s} used {r['units']:>2s} {r['unit']}, needs {need}")
