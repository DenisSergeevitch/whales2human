"""Recount the path contrasts from joint cell masses, with no simulated paths."""

from fractions import Fraction as F
from itertools import accumulate

LOW, HIGH = F(1, 64), F(1, 4)
GAP = HIGH - LOW
TICKS = range(0, 601, 150)
HORIZONS = (60, 120)


def call(k):
    return F(min(420, 120 + k), 3360)


def cells(s, k):
    """Joint masses for (L, A) at lag k. Derive the high-state emission
    mass from P(L=1|A=1) = HIGH * (1 - LOW/b) / GAP by Bayes' rule.
    """
    a = call(k)
    b = (a * a / call(61), a, call(61))[s + 1] if k <= 60 else a
    high = (b - LOW) / GAP
    high_emit = a * HIGH * (1 - LOW / b) / GAP
    low_emit = a - high_emit
    return ((1 - high - low_emit, low_emit), (high - high_emit, high_emit))


def check(s):
    table = {k: cells(s, k) for k in range(1, 1201)}
    assert all(x > 0 for pair in table.values() for row in pair for x in row)
    # Given D>t, earlier lags exceed 60: past A given L contributes only
    # a constant. L from t-300 or earlier is constant in likelihood too.
    # The remaining L at t-150 is a sufficient summary of the prehistory.
    first = []
    for t in TICKS:
        for prev in ((0, 1) if t else (None,)):
            for state in (0, 1):
                masses = []
                for k in range(1, 1201 - t):
                    prior = 1 if not t else sum(table[k + 150][prev])
                    masses.append(tuple(prior * x for x in table[k][state]))
                # Reverse cumulative sums give the two at-risk masses.
                tails = [list(accumulate(reversed(col)))[::-1] for col in zip(*masses)]
                quiet, emit = tails
                for j in range(150):
                    delta = masses[j][1] * quiet[j] - masses[j][0] * emit[j]
                    assert (delta > 0) - (delta < 0) == (-s if j < 60 else 0)
                for h in HORIZONS:
                    delta = quiet[h] / quiet[0] - emit[h] / emit[0]
                    assert (delta > 0) - (delta < 0) == -s
                if not t:
                    first.append(tails)

    for h in HORIZONS:
        # Under path loss retain the emitter mixture, not the quiet mixture.
        quiet = sum(q[0] - q[h] for q, e in first) / sum(q[0] for q, e in first)
        n = sum(e[0] for q, e in first)
        arrived = sum(e[0] - e[h] for q, e in first) / n
        blocked = sum(e[0] * (1 - q[h] / q[0]) for q, e in first) / n
        effect = arrived - blocked
        assert arrived < quiet
        assert (effect > 0) - (effect < 0) == -s
        print(f"{s:+d} {h:3d}  {float(arrived):.10f}  {float(quiet):.10f}"
              f"  {float(blocked):.10f}  {float(effect):+.10f}")


if __name__ == "__main__":
    print(" s   h  arrived       quiet         blocked       difference")
    for model in (1, 0, -1):
        check(model)
