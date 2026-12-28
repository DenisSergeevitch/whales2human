"""Recount T-3695 separately with tag rows from the T-1653 report and raw forecasts."""
from fractions import Fraction
from functools import cache
from math import comb

import numpy as np

# Nonempty shallow cells, in order, from ../listing-share/README.md (corrected).
CELLS = [(78, 0, 104), (78, 0, 55), (90, 4, 42), (90, 18, 21),
         (90, 0, 18), (90, 0, 21), (119, 1, 2)]  # March 31 and April 1 grouped


def recount():
    print("omitted, extra listings (with replacement, without, needed for tie), timely/1000 without")
    for omit in (None, 78, 90, 119):
        rows = [(k, n) for group, k, n in CELLS if group != omit]
        hits = sum(k for k, n in rows)
        total = sum(n for k, n in rows)
        # Ordered choices: first a missed listing, then a hit.
        fresh = sum(Fraction(k, n-1) for k, n in rows for _ in range(n-k))
        same = sum(Fraction(k, n) for k, n in rows for _ in range(n-k))
        print(omit, same, fresh, Fraction(8 * hits, 25), float(750 * (fresh + hits) / total))


@cache
def tail_pass(wins, losses):
    n = wins + losses
    return 20 * sum(comb(n, k) for k in range(wins, n+1)) <= 2**n


def score(day, r, a, b):
    # Compute the two errors and the swapped error directly, then delete each day.
    reference = (a - .75*r)**2 + (b - .75*r)**2
    forecast = (a - .5*r)**2 + (b - r)**2
    reverse = (a - r)**2 + (b - .5*r)**2
    _, groups, size = np.unique(day, return_inverse=True, return_counts=True)
    improvement = np.bincount(groups, reference - forecast) / size
    votes = np.bincount(groups, reverse - forecast)
    good, bad = votes > 1e-10, votes < -1e-10
    w, l = int(good.sum()), int(bad.sum())
    if not tail_pass(w, l) or improvement.sum() <= 1e-10:
        return False
    return all(improvement.sum() - gain > 1e-10 and tail_pass(w-int(x), l-int(y))
               for gain, x, y in zip(improvement, good, bad))


def replay():
    probabilities = np.array([k/n for _, k, n in CELLS for _ in range(n)])
    generator = np.random.Generator(np.random.PCG64(26913601))
    tally = np.zeros((2, 2), int)
    for _ in range(128):
        stream = generator.random((43, 32, 2048))
        strata, context, shock = stream[:3, :, :512]
        motion, first, second, latency, id_ok, impostor, x, y, f, g = (
            stream[3:].reshape(10, 32, 2048, 4)[:, :, :512, :])
        p = probabilities[(263 * strata).astype(int)][:, :, None]
        r = (2 + (context < .5)[:, :, None] + (motion < .5)) * .1
        risk = r + np.where(shock < .5, .05, -.05)[:, :, None]
        a = (x < risk * np.where(impostor < .1, 1, .5)).astype(int)
        b = (y < risk).astype(int)
        usable = (id_ok >= .1) & (f < .95 - .2*a) & (g < .95 - .2*b)
        outcomes = []
        for mask in (((first < p) | (second < p)) & (latency <= .75),
                     (first < p) & (latency <= .99)):
            decisions = []
            for i, panel in enumerate(mask & usable):
                days = np.nonzero(panel)[0]
                decisions.append(score(days, r[i][panel], a[i][panel], b[i][panel]))
            outcomes.append(decisions)
        for backup, clock in zip(*outcomes):
            tally[int(backup), int(clock)] += 1
    print("backup, clock, only backup, only clock:", tally[1].sum(), tally[:, 1].sum(),
          tally[1, 0], tally[0, 1])


if __name__ == "__main__":
    recount()
    replay()
