"""Can a fixed detection threshold per buzz reproduce the attenuation series?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from itertools import product

FILES = {
    "experiments/louder-sea/singles.csv":
        "efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def fit(path):
    costs = [tuple(int(bit != (j < last)) for j, bit in enumerate(path))
             for last in range(5)]
    best = min(map(sum, costs))
    return best, [row for row in costs if sum(row) == best]


def disjoint_violations(path):
    misses = matches = 0
    for hit in path:
        if not hit:
            misses += 1
        elif misses:
            matches += 1
            misses -= 1
    return matches


for example in product((0, 1), repeat=4):
    assert fit(example)[0] == disjoint_violations(example)
assert fit((1, 0, 1, 0))[0] == 1 and fit((1, 1, 0, 0))[0] == 0

paths = Counter()
days = defaultdict(Counter)
lo, hi = Counter(), Counter()
omitted = incomplete = ambiguous = 0
steps = (3, 6, 9, 12)
for row in table1:
    if row["place"] != "Blake Escarpment":
        omitted += 1
        continue
    flags = [row[f"again_{db}"] for db in steps]
    if not set(flags) <= {"yes", "no"}:
        incomplete += 1
        print("incomplete", row["date"], flags)
        continue
    path = tuple(int(x == "yes") for x in flags)
    minimum, choices = fit(path)
    ambiguous += int(len(choices) > 1)
    for db, edits in zip(steps, zip(*choices)):
        lo[db] += min(edits)
        hi[db] += max(edits)
    paths["".join(map(str, path))] += 1
    days[row["date"]].update(n=1, bad=int(minimum > 0), flips=minimum)

total = sum(days.values(), Counter())
if not total:
    raise ValueError("No complete paths")
print("complete, incompatible, flips", total["n"], total["bad"], total["flips"])
print("other place, incomplete, multiple optima", omitted, incomplete, ambiguous)
print("path:count", " ".join(f"{p}:{paths[p]}" for p in sorted(paths)))
print("dB:possible edits", " ".join(f"{d}:{lo[d]}-{hi[d]}" for d in steps))
print(len(days), "dates, affected", sum(r["bad"] > 0 for r in days.values()))
shares = []
print("date:traces/violations/flips")
for day, r in sorted(days.items()):
    print(f"{day}:{r['n']}/{r['bad']}/{r['flips']}")
    if r["n"] < total["n"]:
        shares.append((total["flips"] - r["flips"]) / (4 * (total["n"] - r["n"])))
if shares:
    print(f"omit-date edit fraction {min(shares):.6f} to {max(shares):.6f}")
