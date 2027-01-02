"""Post hoc. Which four rows alone force a large range of common pace?"""
import sys
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import DAYS, design, matrix, read
from joint import blocks, certify, inequalities


def nearest(rows, p):
    return min(map(abs, matrix(*(rows[i].times for i in p)).values()))


def regions(rows, p, bound):
    # Millisecond offsets of B split where a comparison changes its active slope.
    cuts = {a - b + endpoint for a in rows[p[0]].times for b in rows[p[1]].times
            for endpoint in (-4, 4)}
    xs = [F(-bound)] + sorted(x for x in cuts if abs(x) < bound) + [F(bound)]
    return list(pairwise(x / 1000 for x in xs))


def possible(rows, pair, bound):
    for ranges in product(*(regions(rows, p, bound) for p in pair)):
        shifts = dict(zip(pair, ranges))
        if certify(*inequalities(rows, pair, 2, True, 2, shifts)):
            return True
    return False


def short(rows):
    _, units = design(rows)
    return {u for u in units if all(nearest(rows, p) > 2 for p in u)
            and not certify(*inequalities(rows, u, 2, True, 2))}


def report(rows, label, units):
    keys = {rows[u[0][0]].bout for u in units}
    days = sorted({DAYS[b[0]] for b in keys})
    print(label, len(units), len(keys), len(days), *days)


def scales(rows):
    # A constructive fit with independent scales, chosen after seeing the failures.
    for factors in ({}, {352: F(103, 100)}):
        failed = [key for key, group, _ in blocks(rows)
                  if not certify(*inequalities(rows, group, 2, True, 2, factors=factors))]
        print("duration factors", factors, "failed blocks", failed)


def example(rows):
    # Lower bound from the onset, B4 vs A5 and B2 vs B1.
    (a, b, c, d) = [rows[i].times for i in (1664, 1665, 1669, 1670)]
    p = b[0] - a[0] + 4
    q = d[0] - c[0] - 4
    s = b[3] - a[4] - 4
    t = c[4] - d[3] - 4
    ratio = (b[1] - b[0] - 4) / (d[1] - d[0] + 4)
    assert min(p, q, s, t, ratio) > 0
    assert 8 * (8 * p - s) < ratio * (q + t)
    print("at K=8", float(8 * (8 * p - s)), "<", float(ratio * (q + t)))


if __name__ == "__main__":
    path = Path(sys.argv[1])
    rows = read(path)
    example(rows)
    alternative = read(path, "decision_tree_coda_type")
    for name, panel in (("main", rows), ("tree", alternative)):
        print(name)
        scales(panel)
    main = short(rows)
    other = short(alternative)
    print("units / bouts / date groups")
    report(rows, "main", main)
    report(rows, "tree", other)
    common = main & other
    report(rows, "in both", common)
    isolated = common.intersection(design(rows, isolated=True)[1])
    report(rows, "both and isolated", isolated)
    for ms in (5, 10, 20):
        report(rows, f"also screen {ms} ms",
               {u for u in isolated if all(nearest(rows, p) > ms for p in u)})
    keep = common
    for ms in (5, 10, 25, 50):
        keep = {u for u in keep if not possible(rows, u, ms)}
        report(rows, f"both after allowing {ms} ms", keep)
        report(rows, "and isolated", keep & isolated)
