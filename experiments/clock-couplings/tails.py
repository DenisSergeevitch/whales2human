"""Post hoc tail calculation. See tail-plan.md."""
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import MARCH, numbers, replay

SCALE = 4096


def exact(x):
    return Fraction.from_float(float(x))


def counts(terms, thresholds):
    """Bound the count of sums >= each exact rational threshold."""
    hist = np.ones(1, dtype=np.int64)
    offset, total = 0, 1
    for row in terms:
        total *= len(row)
        if not 0 < total <= np.iinfo(np.int64).max:
            raise OverflowError("too many combinations")
        ticks = [floor(exact(x) * SCALE) for x in row]
        out = np.zeros(len(hist) + max(ticks) - min(ticks), dtype=np.int64)
        start = min(ticks)
        for tick in ticks:
            shift = tick - start
            out[shift:shift + len(hist)] += hist
        if out.min() < 0 or int(out.sum()) != total:
            raise ArithmeticError("convolution lost mass")
        hist = out
        offset += start
    # monotone cumulative sum, including the two exterior cases
    above = np.append(hist[::-1].cumsum()[::-1], np.int64(0))
    cuts = np.array([ceil(t * SCALE) - offset for t in thresholds], dtype=np.int64)
    low = above[cuts.clip(0, len(hist))]
    high = above[(cuts - len(terms)).clip(0, len(hist))]
    return low, high, total


def selftest():
    values = [[-1.25, 0., .5], [-.125, .5, .1, .25], [-.1, .125]]
    sums = [sum(map(exact, row)) for row in product(*values)]
    targets = sums + [Fraction(-4), Fraction(8), Fraction(-1, 7)]
    actual = np.array([sum(x >= t for x in sums) for t in targets])
    a, b, n = counts(values, targets)
    if n != len(sums) or np.any(actual < a) or np.any(actual > b):
        raise ArithmeticError("failed enumerated examples")
    print("enumeration passed", n, "combinations and", len(targets), "thresholds")


def tails(graph, true, rev, abc, leaf):
    parts = [[exact(x) / 4 for x in row] for row in abc]
    triangle = [sum(r[i] for r, i in zip(parts, triple)) for triple in graph.triples]
    print("omitted combinations minimumLo minimumHi maximumLo maximumHi")
    reports = []
    for dropped in [None] + sorted(true):
        retained = [d for d in true if d != dropped]
        cutoff = sum(exact(true[d]) for d in retained)
        rows = [rev[d] for d in retained if d != MARCH]
        if MARCH in retained:
            rows.append(leaf / 4)
            t = [cutoff - x for x in triangle]
        else:
            t = [cutoff]
        low, high, total = counts(rows, t)
        assert total == 216**len(retained)
        lower, upper = low / total, high / total
        if MARCH in retained:
            a = graph.solve(lower, 1, upper)
            b = graph.solve(upper, -1, lower)
            reports.extend([a, b])
            result = a.bound, a.probe, b.probe, b.bound
        else:
            result = lower[0], upper[0], lower[0], upper[0]
        print(dropped or "none", total, numbers(*result))
        if dropped is None:
            verdict = "above" if result[0] > .005001 else (
                "can fall below" if result[1] < .004999 else "unresolved at")
            print("post hoc minimum", verdict, "0.005")
    print("largest margin error, negative weight, primal-dual gap, dual violation")
    print(*(f"{x:.3g}" for x in (max(r.mass_error for r in reports),
                                 max(0., -min(r.min_weight for r in reports)),
                                 max(r.gap for r in reports),
                                 max(r.dual_error for r in reports))))


if __name__ == "__main__":
    selftest()
    if len(sys.argv) > 1:
        replay(sys.argv[1], extension=tails)
