"""Does the caller label help correct T-4413's phase expectation on other days?"""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

TABLE = Path(__file__).resolve().parents[1] / "who-turns" / "sums.csv"
DIGEST = "d9067dc697391476a1b77ce8ec82d001d0d9b61348bc4a2e1010d1b7e5f35dcd"
ROLES = ("own", "other")
DAYS = ("sw15_061", "sw15_085", "sw15_090", "sw15_091", "sw15_100", "sw16_103", "sw16_133")
EXTRA = ("sw14_106", "sw14_114", "sw15_078")
CROSS = "sw15_090"
SKIP = "sw15_091"
EMPTY = "sw16_133"


def mean(xs):
    return sum(xs, F(0)) / len(xs)


def show(xs):
    return " ".join(f"{float(x):+.7f}" for x in xs)


def read():
    if sha256(TABLE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected version of sums.csv")
    cells = {"cycle": {}, "minute": {}}
    with TABLE.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            group = cells[row["way"]]
            role, day = key = row["whose_call"], row["day"]
            assert role in ROLES and key not in group
            n = int(row["days"])
            assert n == (10 if role == "own" else 7)
            group[key] = int(row["calls"]), n*F(row["seen"]), n*F(row["foretold"])
    a, b = cells.values()
    assert set(a) == set(b) == set(product(ROLES, DAYS)) | {("own", d) for d in EXTRA}
    assert all(a[key][:2] == b[key][:2] for key in a)
    return cells


def evaluate(pairs):
    """Corrections of zero, common, separate, and separate in reversed roles."""
    losses = []
    for i, test in enumerate(pairs):
        train = pairs[:i] + pairs[i+1:]
        fitted = tuple(mean(column) for column in zip(*train))
        common = mean(fitted)
        choices = [(0, 0), (common, common), fitted, fitted[::-1]]
        losses.append([mean([(r-q)**2 for r, q in zip(test, shifts)]) for shifts in choices])
    summary = tuple(mean(col) for col in zip(*losses))
    return losses, summary


def gap_gain(gaps):
    # Each cell has the same pooled forecast. Separate fits add and subtract
    # half the mean training gap. Summing the resulting squares cancels midpoints.
    n, total = len(gaps), sum(gaps)
    total_squares = sum(g*g for g in gaps)
    return ((2*n-2)*(total**2-total_squares) -
            ((n-2)*total**2 + total_squares)) / (4*n*(n-1)**2)


def assess(group):
    print("Full estimates: label calls days seen expected residual")
    residuals = {}
    original = []
    for role in ROLES:
        daily = {d: row for (r, d), row in group.items() if r == role}
        observed = mean([v[1] for v in daily.values()])
        expected = mean([v[2] for v in daily.values()])
        print(role, sum(v[0] for v in daily.values()), len(daily),
              show([observed, expected, observed-expected]))
        original.append(observed-expected)
        for day, (_, y, f) in daily.items():
            residuals[day, role] = y-f
    pairs = [tuple(residuals[d, r] for r in ROLES) for d in DAYS]
    gaps = [x-y for x, y in pairs]
    print("Full gap, shared gap, shared minus full:",
          show([original[0]-original[1], mean(gaps), mean(gaps)-original[0]+original[1]]))
    print("Shared counts own/other:", *(sum(group[r, d][0] for d in DAYS) for r in ROLES))
    print("Date  n-own n-other residual-own residual-other gap  "
          "MSE: phase pooled separate reversed  gain")
    losses, summary = evaluate(pairs)
    for d, pair, gap, loss in zip(DAYS, pairs, gaps, losses):
        print(d, *(group[r, d][0] for r in ROLES), show([*pair, gap, *loss, loss[1]-loss[2]]))

    observed = summary[1] - summary[2]
    print("Swaps with gain at least observed (including ties):",
          sum(gap_gain([g*u for g, u in zip(gaps, signs)]) >= observed
              for signs in product((-1, 1), repeat=7)), "/ 128")
    passed = True
    print("Omitted: remaining days, mean gap, MSE phase pooled separate reversed, gain")
    for omit in [(), *((d,) for d in DAYS), (CROSS, SKIP, EMPTY), (CROSS, SKIP)]:
        keep = [p for d, p in zip(DAYS, pairs) if d not in omit]
        diff = [a-b for a, b in keep]
        _, scores = evaluate(keep)
        phase, pooled, separate, reverse = scores
        gain = pooled - separate
        assert gain == gap_gain(diff)
        if omit in ((), (CROSS,)):
            passed &= mean(diff) > 0 and separate < min(phase, pooled, reverse)
        print(",".join(omit) or "none", len(keep), show([mean(diff), *scores, gain]))
    return passed


if __name__ == "__main__":
    assert evaluate([(F(0), F(0))]*3)[1] == (0, 0, 0, 0)
    assert evaluate([(F(1), F(-1))]*3)[1] == (1, 1, 0, 4)
    outcomes = []
    for name, table in read().items():
        print("\n"+name)
        outcomes.append(assess(table))
    print("Synthetic checks and exact gap identities: OK")
    print("Correction kept for testing" if all(outcomes) else "Correction failed the planned comparisons")
