"""The count and the chance once more, written apart from answers.py, standard library only.

    python3 -I check.py

Chance here is a shuffle: the callers of all 56 cases of one length are dealt out again among those cases."""
import csv
import pathlib
import random

here = pathlib.Path(__file__).resolve().parent.parent / "slow-listeners"
cases = []
for year in (2022, 2023, 2024):
    long = {r["recording"]: float(r["seconds"]) > 400 for r in csv.DictReader(open(here / f"{year}-recordings.csv"))}
    found = {}
    for r in csv.DictReader(open(here / f"{year}-bouts.csv")):
        found.setdefault(r["recording"], []).append((float(r["begin"]), float(r["bearing"])))
    for rec, rows in found.items():
        first = []
        for begin, bearing in sorted(rows):
            if all(min((bearing - b) % 360, (b - bearing) % 360) > 15 for _, b in first):
                first.append((begin, bearing))
        if len(first) > 1 and first[0][0] >= 10:
            cases.append((long[rec], [b for b, _ in first]))


def hits(cases):
    return sum(min(b - a for a, b in zip(sorted(x), sorted(x)[1:])) <= 60 for _, x in cases)


seen, rng, more, total, n = hits(cases), random.Random(5), 0, 0, 20000
for _ in range(n):
    dealt = []
    for kind in (True, False):
        pool = [b for k, x in cases if k == kind for b in x]
        rng.shuffle(pool)
        for k, x in cases:
            if k == kind:
                dealt.append((k, [pool.pop() for _ in x]))
    h = hits(dealt)
    total += h
    more += h >= seen
print(f"{seen} of {len(cases)} begin at most 60 s apart, {total / n:.1f} in shuffles, p {(more + 1) / (n + 1):.3f}")
