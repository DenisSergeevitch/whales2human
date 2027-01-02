"""Exact chance that every paired bootstrap draw keeps the required events.

Run with no inputs for #2691, or give a headerless numeric CSV with one
row per component and one column per required nonnegative denominator.
Keep original components even when all columns are zero. Use development
or synthetic inputs only. This is a calculation conditional on the table.
"""
import argparse
import csv
import math
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product


def covered(rows, picks=None):
    """Count ordered choices with replacement that cover every column.

    The denominator is len(rows)**picks. Positive means present. A column
    must be positive on at least one chosen row. Do not use signed sums.
    """
    rows = [tuple(row) for row in rows]
    m = len(rows)
    if not m or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("expected a nonempty rectangular table")
    if picks is None:
        picks = m
    if type(picks) is not int or picks < 1:
        raise ValueError("picks must be a positive integer")
    if any(not math.isfinite(x) or x < 0 for row in rows for x in row):
        raise ValueError("contributions must be finite and nonnegative")

    # A hit on a smaller support forces a hit on every superset.
    supports = {sum(1 << i for i, x in enumerate(col) if x > 0)
                for col in zip(*rows)}
    if 0 in supports:
        return 0
    need = []
    for s in sorted(supports, key=int.bit_count):
        if not any(s & t == t for t in need):
            need.append(s)
    # One bits mark requirements STILL missing. Identical rows retain
    # their multiplicity. Only intersections actually reached are visited.
    absent = Counter(sum(1 << j for j, s in enumerate(need) if not s >> i & 1)
                     for i in range(m))
    ways = Counter({(1 << len(need)) - 1: 1})
    for _ in range(picks):
        nxt = Counter()
        for state, n in ways.items():
            for blank, mult in absent.items():
                nxt[state & blank] += n * mult
        ways = nxt
    return ways[0]


def all_clear(good, total, draws):
    """Report a decimal. Threshold comparisons below use integers."""
    with localcontext() as c:
        c.prec = 40
        return (Decimal(good) / total) ** draws


def at_least_80(good, total, draws):
    return 5 * good ** draws >= 4 * total ** draws


def requirements(controls, cues, late_control):
    """Nine paired 120 s denominators, one late control and M."""
    if len(controls) != 9 or len(cues) != 9:
        raise ValueError("expected real and eight shifted risks")
    return (*controls, late_control, sum(cues[1:]))


def panel(spread, swap=False):
    # Every row has 60 pairs per roster. Early outcomes at +30 seconds,
    # late outcomes at +181 seconds, no outcomes in the second minute.
    out = []
    for i in range(6):
        empty = [j % 6 if spread else 0 for j in range(9)]
        if swap:  # Post hoc. Move just the real roster, retaining M support.
            empty[0] = 1
        b = tuple(12 * (i != z) for z in empty)
        a = (b[0] // 2, *b[1:])
        out.append((b, a, 12, 12))
    return out


def demo():
    def sizes(rows):
        return [sum(x > 0 for x in col) for col in zip(*rows)]

    m, B = 6, 9999
    n = m ** m
    for name, spread in (("concentrated", False), ("spread", True)):
        data = panel(spread)
        # Common arm denominators and equal component weights cancel here.
        ratios = [Fraction(sum(a), sum(b)) for b, a in zip(
            zip(*(row[0] for row in data)), zip(*(row[1] for row in data)))]
        q = ratios[0] / (sum(ratios[1:]) / 8)
        late = Fraction(sum(r[3] for r in data), sum(r[2] for r in data))
        print(name, "ratios", *ratios, "Q", q, "late", late)
        rows = [requirements(b, a, l) for b, a, l, _ in data]
        assert sizes(rows) == [5]*9 + [6, 6 if spread else 5]
        print("positive groups per requirement", sizes(rows))
        g = covered(rows)
        print(f"bad {n-g}/{n}  clears 80% ceiling screen {at_least_80(g, n, B)}")
        for draws in (1, 100, 1000, B, 100000):
            print(f"{draws:6d} draws {all_clear(g, n, draws):.10f}")
        for i in range(m):
            g1 = covered(rows[:i] + rows[i+1:])
            n1 = (m - 1) ** (m - 1)
            print(f"omit {i}  bad {n1-g1}/{n1}  clear {all_clear(g1,n1,B):.10f}")
    print(f"one control column {all_clear(n-1,n,B):.10f}")
    print(f"nine independent control columns {all_clear(n-1,n,9*B):.10f}")
    a, b = [[requirements(c, x, l) for c, x, l, _ in panel(False, move)]
            for move in (False, True)]
    assert sizes(a) == sizes(b) == [5]*9 + [6, 5]
    print("post hoc real swap", sizes(b), "bad", n - covered(b),
          "of", n, "clear", f"{all_clear(covered(b), n, B):.10f}")
    for m in (6, 8, 10, 12, 16, 24, 32, 64):
        # One column with z empty components misses on z**m sequences.
        n = m ** m
        lo, hi = 0, m
        while hi - lo > 1:
            z = (lo + hi) // 2
            if at_least_80(n-z**m, n, B):
                lo = z
            else:
                hi = z
        print(f"m={m:2d} max empty {lo:2d}  clear {all_clear(n-lo**m,n,B):.10f}"
              f"  one more {all_clear(n-hi**m,n,B):.10f}")


def self_test():
    for m in (1, 2, 3):
        for bits in product((0, 1), repeat=3*m):
            rows = [bits[i:i+3] for i in range(0, 3*m, 3)]
            brute = sum(all(map(any, zip(*pick))) for pick in product(rows, repeat=m))
            assert covered(rows) == brute
    for j in range(9):
        b = [1] * 9
        b[j] = 0
        assert not covered([requirements(b, [1]*9, 1)])
    assert not covered([requirements([1]*9, [1]*9, 0)])
    assert not covered([requirements([1]*9, [1]+[0]*8, 1)])
    assert covered([requirements([1]*9, [0]*8+[1], 1)]) == 1
    assert covered([[1, 0], [0, 1]], picks=3) == 6
    for bad in ([], [[]], [[1], [1, 0]], [[-1]], [[float("nan")]]):
        try:
            covered(bad)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv", nargs="?")
    cli.add_argument("--draws", type=int, default=9999, help="for CSV input")
    args = cli.parse_args()
    if args.csv:
        if args.draws < 1:
            cli.error("draws must be positive")
        with open(args.csv, newline="") as f:
            table = [[Decimal(x) for x in line] for line in csv.reader(f)]
        good = covered(table)
        total = len(table) ** len(table)
        print("empty on one draw", Fraction(total-good, total))
        print("clear over", args.draws, "draws", all_clear(good, total, args.draws))
    else:
        self_test()
        demo()
