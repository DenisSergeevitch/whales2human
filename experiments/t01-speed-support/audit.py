"""T01 #4489. Run with Python 3.10+ from the repository root."""
import csv
import hashlib
from decimal import Decimal
from pathlib import Path

path = Path("experiments/t01-listener-events.csv")
if hashlib.sha256(path.read_bytes()).hexdigest() != (
    "95b89c5076d2f372b1fe1b3776d468ccae54cd2e18d51787ebeb9278c2dd78d6"
):
    raise ValueError("Unexpected #172 manifest")
with path.open() as f:
    raw = list(csv.DictReader(f))
screen = [r for r in raw if r["overlap"] == "0"]
rows = [r for r in screen if r["cross_tag_dup"] == "0"]
print("input, overlaps, extra views, kept", len(raw), len(raw)-len(screen),
      len(screen)-len(rows), len(rows))
dives = {"223": 1, **dict.fromkeys("932 935 938 940".split(), 2)}
cases = [r for r in rows if r["departed"] == "1"]
assert {r["dialogue_row"] for r in cases} == dives.keys()
assert all(r["fast"] == "0" for r in cases)


def speed(row):
    return Decimal(row["speed"])


def label(row):
    return row["dialogue_row"] + "=" + row["speed"]


def audit(sample, role, verbose=False):
    fields = ["date", "tag", "rec", "descending"] + (["whale"] if role else [])

    def cell(r):
        return tuple(r[k] for k in fields)

    supported, controls = [], {}
    reversals, bracket, robust = [], [], []
    for r in sample:
        if r["departed"] != "1":
            continue
        fast = [s for s in sample if cell(s) == cell(r) and s["fast"] == "1"]
        if verbose:
            print(label(r), "vs", " ".join(map(label, fast)) or "abstain")
        if not fast:
            continue
        supported.append(r)
        controls.update({s["dialogue_row"]: s for s in fast})
        low, high = min(map(speed, fast)), max(map(speed, fast))
        if high >= speed(r):
            reversals.append(r)
        if low <= speed(r) <= high:
            bracket.append(r)
        if high - speed(r) > Decimal(".001"):
            robust.append(r)

    def count(group):
        return len(group), len({dives[r["dialogue_row"]] for r in group})

    print("support, reversal, bracket, robust (rows,dives)",
          *map(count, [supported, reversals, bracket, robust]))
    if verbose and supported:
        threshold = min(map(speed, supported))
        cells = set(map(cell, supported))
        slow = [r for r in sample if cell(r) in cells
                and r["fast"] == r["departed"] == "0"]
        print("min departure", threshold)
        for group in [controls.values(), slow]:
            print("stays, max, at/above min", len(group), label(max(group, key=speed)),
                  sum(speed(r) >= threshold for r in group))


for role in (True, False):
    print("fix role", role)
    audit(rows, role, True)
    for date in sorted({r["date"] for r in rows}):
        day = [r for r in rows if r["date"] == date]
        print(date, "kept, fast, departures", len(day), sum(int(r["fast"]) for r in day),
              sum(int(r["departed"]) for r in day), "omit:", end=" ")
        audit([r for r in rows if r["date"] != date], role)

print("post hoc: omit 923, fix role")
audit([r for r in rows if r["dialogue_row"] != "923"], True, True)
