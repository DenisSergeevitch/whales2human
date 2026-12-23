"""Exact serial null on finite non-cyclic dates, conditional on balanced words."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase import full_hist, probability
from resolution import save


def classes(n):
    groups = defaultdict(list)
    for s in combinations(range(n), n//2):
        a = sum(1 << j for j in s)
        # Only n-1 linear transitions. Exclude the leading unused bit.
        changes = ((a ^ (a >> 1)) & ((1 << (n-1))-1)).bit_count()
        groups[changes].append(a)
    return groups


def catalog(n):
    # Compress words by the transition counts of a,b and the conditional
    # histogram of intersections with b across all eligible cue words.
    groups = classes(n)
    independent, copied = Counter(), Counter()
    for i, cues in groups.items():
        for j, outcomes in groups.items():
            for b in outcomes:
                hits = Counter((a & b).bit_count() for a in cues)
                h = tuple(hits[k] for k in range(n//2+1))
                for k, count in hits.items():
                    independent[i, j, k, h] += count
                if i == j:
                    assert hits[n//2] == 1
                    copied[i, j, n//2, h] += 1
    size = sum(full_hist(n))
    assert sum(independent.values()) == size**2 and sum(copied.values()) == size
    return independent, copied


def weight(n, q, changes):
    # Common denominator and probability of the first bit cancel.
    return q**(n-1-changes)*(100-q)**changes


def score(days, counts, x, y, method):
    n = 24//days
    ref = full_hist(n)
    one = Counter()
    for (i, j, k, h), count in counts.items():
        w = count*weight(n, x, i)
        if y is not None:
            w *= weight(n, y, j)
        one[k, h if method == "transitions" else ref] += w
    return probability(one, days)


def main(out):
    with (out/"phase.csv").open() as f:
        check = {int(r["dates"]): (Q(r["initial"]), Q(r["joint"]))
                 for r in csv.DictReader(f) if r["law"] == "scatter" and r["test"] == "full"}
    rows = []
    for days in (2, 3, 4, 6, 12):
        independent, copied = catalog(24//days)
        for x, y in ([(q, q) for q in (25, 50, 65, 75, 90)]+[(90, 50)]
                     + [(q, None) for q in (25, 50, 65, 75, 90)]):
            for method in ("full", "transitions"):
                counts = independent if y is not None else copied
                a, b = score(days, counts, x, y, method)
                if method == "full" and y == 50:
                    # The outcome alone being uniform suffices at fixed margins.
                    assert (a, b) == check[days]
                if method == "transitions" and y is not None:
                    assert b <= a <= Q(1, 20)
                rows.append(dict(dates=days, n=24//days, test=method, cue_repeat=x/100,
                                 outcome_repeat=y/100 if y is not None else "copy",
                                 initial=str(a), joint=str(b), p_initial=round(float(a), 9),
                                 p_joint=round(float(b), 9)))
    save(out, "linear.csv", rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
