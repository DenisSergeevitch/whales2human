"""Exact design limits for the #325 conditional exchange. Standard library."""
import csv
import sys
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, prod
from pathlib import Path


def save(out, name, rows):
    with (out/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def tie(n, f):
    """Largest number equally good after changing one answer in this cell."""
    return max(n-f+1 if f else 1, f+1 if f < n else 1)


def capacity(cells, error):
    """Each cell is (size, fast count, prior descent bit). Ideal outcomes."""
    m = prod(comb(n, f) for n, f, _ in cells)
    worst = max(tie(n, f) for n, f, _ in cells) if error else 1
    d = sum(n-f if down else f for n, f, down in cells)
    return Q(worst, m), d-2*min(error, d)


def passes(test):
    return test[0] <= Q(1, 20) and test[1] > 0


def guard(dates, error, any_date=False):
    counts = [sum(n for n, _, _ in day) for day in dates]
    if len(counts) < 2 or sum(counts) < 10:
        return False
    omit = list(range(len(dates))) if any_date else [counts.index(max(counts))]
    return all(passes(capacity([c for j, day in enumerate(dates) if j != i for c in day], error))
               for i in [-1, *omit])


@cache
def most(n, upper):
    """Best placement count splitting n cases into cells with tie <= upper."""
    if not n:
        return 1
    # Mixed cells are best balanced. Pure cells can be split into singletons.
    return max(comb(k, k//2)*most(n-k, upper)
               for k in range(1, n+1) if tie(k, k//2) <= upper)


@cache
def ceiling(date_sizes, error):
    # Best reciprocal tail after deleting the largest date. Ignoring the
    # movement rival and full-sample checks is a safe relaxation here.
    retained = date_sizes[1:]
    if not error:
        return Q(prod(comb(n, n//2) for n in retained))
    return max(Q(prod(most(n, u) for n in retained), u) for u in range(1, max(retained)+1))


def layouts(n, limit):
    if n == 0:
        yield ()
    for first in range(min(n, limit), 0, -1):
        for more in layouts(n-first, first):
            yield (first,)+more


def balanced(sizes):
    return [[(n, (n+1)//2, 0)] for n in sizes]


def frontier(out):
    rows, frontier_rows = [], []
    found = set()
    for n in range(10, 19):
        choices = [z for z in layouts(n, n) if len(z) >= 2]
        for error in (0, 1):
            cap = {s: ceiling(s, error) for s in choices}
            survivors = [s for s in choices if cap[s] >= 20]
            rows.append(dict(n=n, errors=error, layouts=len(choices), best_reciprocal=str(max(cap.values())),
                             survive_resolution=len(survivors),
                             minimum_layouts=" ".join("+".join(map(str, s)) for s in survivors)
                             if n == (14 if error else 12) else ""))
            for k in range(2, 8):
                if (k, error) in found:
                    continue
                possible = [s for s in survivors if len(s) == k]
                if not possible:
                    continue
                # Check attainability with an actual assignment in every cell.
                witness = next(s for s in possible if guard(balanced(s), error, True))
                found.add((k, error))
                frontier_rows.append(dict(dates=k, errors=error, cases=n, allocation="+".join(map(str, witness))))
            if n == (14 if error else 12):
                assert all(guard(balanced(s), error, True) for s in survivors)
    assert len(found) == 12
    save(out, "bounds.csv", rows)
    save(out, "frontier.csv", sorted(frontier_rows, key=lambda r: (r["errors"], r["dates"])))


@cache
def label_counts(d, n):
    """Collapse equal-size dates by the multiset of fast counts."""
    counts = Counter()
    for f in combinations_with_replacement(range(n+1), d):
        multiplicity = Counter(f)
        orders = factorial(d)//prod(factorial(v) for v in multiplicity.values())
        ways = orders*prod(comb(n, u) for u in f)
        days = [[(n, u, 0)] for u in f]  # one non-descending cell each
        for errors in (0, 1):
            if not passes(capacity(sum(days, []), errors)):
                continue
            valid = sum(freq for u, freq in multiplicity.items()
                        if passes(capacity(sum(days[:f.index(u)]+days[f.index(u)+1:], []), errors)))
            counts[errors, sum(f), "first"] += Q(ways*valid, d)
            counts[errors, sum(f), "any"] += ways*int(valid == d)
    return counts


def chances(out):
    rows = []
    for total in (12, 14, 24, 36):
        for n in range(1, total//2+1):
            if total % n:
                continue
            d = total//n
            counts = label_counts(d, n)
            for q in (Q(1, 5), Q(1, 2), Q(4, 5)):
                probs = [q**i*(1-q)**(total-i) for i in range(total+1)]
                row = dict(total=total, dates=d, per_date=n, fast=float(q))
                for errors, name in enumerate(("perfect", "one_error")):
                    for which in ("first", "any"):
                        p = sum(counts[errors, i, which]*w for i, w in enumerate(probs))
                        row[name+"_"+which] = round(float(p), 9)
                        assert 0 <= p <= 1
                rows.append(row)
    save(out, "chances.csv", rows)


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    # #325's primary by-date table. No within-tag pressure reconstruction.
    report = [(1, 0), (1, 1), (7, 4), (3, 3)]
    print("published counts and fast", tuple(map(sum, zip(*report))))
    print("best after deletion at reported fast counts", prod(comb(n, f) for n, f in report if n != 7))
    print("same date sizes but free fast counts", ceiling((7, 3, 1, 1), 0))
    before, after = [[(6, 0, 0)], [(6, 3, 0)]], [[(6, 0, 0)], [(7, 4, 0)]]
    assert guard(before, 0) and not guard(before, 0, True) and not guard(after, 0)
    frontier(out)
    chances(out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
