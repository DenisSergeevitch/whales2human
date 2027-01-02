"""Tally reported seven-date win counts. See seven-date-screen-plan.md.

python -I experiments/seven_date_screen.py
Standard library only. Reads the tracked table. No whale data needed.
"""
import csv
import random
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

# Counts #250 to #274 changed when their owner fixed overlapping cues on
# 2026-12-22. The table keeps the counts read on 21 December.
# Rows with an "added" date fit the plan's rule but were missed at selection.
# They were found in review, after the tally of the first 39 was known.
CORRECTED = {"252": 4, "256": 5, "258": 1, "261": 6, "262": 2}
COIN = Fraction(sum(comb(7, k) for k in (5, 6, 7)), 2**7)


def share(rows):
    return sum(w >= 5 for _, w, _ in rows) / len(rows)


def interval(rows, draws=10_000, seed=7):
    """Percentile interval resampling PR owners with all their rows."""
    groups = defaultdict(list)
    for row in rows:
        groups[row[0]].append(row)
    owners, rng = sorted(groups), random.Random(seed)
    out = sorted(share([r for o in rng.choices(owners, k=len(owners)) for r in groups[o]])
                 for _ in range(draws))
    return out[int(.025 * draws)], out[int(.975 * draws) - 1]


def report(rows):
    owners = Counter(r[0] for r in rows)
    n, hits = len(rows), sum(w >= 5 for _, w, _ in rows)
    low, high = interval(rows)
    print(f"{n} screens, {len(owners)} owners, largest {max(owners.values())}")
    print("wins observed expected")
    seen = Counter(w for _, w, _ in rows)
    for k in range(8):
        print(f"{k:4} {seen[k]:8} {n * comb(7, k) / 128:8.2f}")
    print(f"at least five: {hits}/{n} = {hits / n:.1%} vs coin {float(COIN):.1%}"
          f" ({float(n * COIN):.2f} expected)")
    print(f"95% owner interval {low:.1%} to {high:.1%}")
    print(f"mean wins {sum(w for _, w, _ in rows) / n:.3f} vs 3.5")
    if n < 30 or len(owners) < 8:
        verdict = "inconclusive (support)"
    elif low > COIN:
        verdict = "joint signal"
    elif high < COIN:
        verdict = "fewer wins than a coin"
    else:
        verdict = "inconclusive"
    print("verdict:", verdict)
    by_owner = [[r for r in rows if r[0] == o] for o in owners]
    print(f"equal owner weight {sum(map(share, by_owner)) / len(by_owner):.1%}")
    big = owners.most_common(1)[0][0]
    for name, part in (("without largest owner", [r for r in rows if r[0] != big]),
                       ("largest owner only", [r for r in rows if r[0] == big]),
                       ("ties ruled out only", [r for r in rows if r[2]])):
        print(f"{name}: {sum(w >= 5 for _, w, _ in part)}/{len(part)} = {share(part):.1%},"
              f" mean wins {sum(w for _, w, _ in part) / len(part):.3f}")


def main():
    path = Path(__file__).with_name("seven-date-screen.csv")
    with path.open(encoding="utf-8", newline="") as stream:
        table = list(csv.DictReader(stream))
    first = [r for r in table if not r["added"]]
    for label, part, fix in (("first selection, counts of 21 December", first, {}),
                             ("completed selection, counts of 21 December", table, {}),
                             ("first selection, corrected counts (post hoc)", first, CORRECTED),
                             ("completed selection, corrected counts (post hoc)", table, CORRECTED)):
        print(f"\n== {label}")
        report([(r["owner"], fix.get(r["pr"], int(r["wins"])), r["ties_ruled_out"] == "1") for r in part])


if __name__ == "__main__":
    main()
