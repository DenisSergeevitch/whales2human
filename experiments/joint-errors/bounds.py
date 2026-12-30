"""Sharp empirical bounds from nine aggregate decision cells. Python 3.10+."""
from fractions import Fraction
from typing import NamedTuple

# Rows = A, columns = B. Values 0 background, 1 signal, 2 abstain.
GRID = tuple(divmod(i, 3) for i in range(9))


class Endpoint(NamedTuple):
    value: Fraction
    signals: tuple[int, ...]  # possible signal totals, in the same row-major order


def check(cells):
    if type(cells) not in (tuple, list) or len(cells) != 9:
        raise ValueError("Supply all nine (total, signal, background) triples")
    for row in cells:
        if type(row) not in (tuple, list) or len(row) != 3:
            raise ValueError("Supply each triple in order")
        n, p, q = row
        if any(type(t) is not int or t < 0 for t in (n, p, q)) or p + q > n:
            raise ValueError("Counts must be nonnegative integers with p + q <= n")


def gain(cells, shared=False):
    """Bounds on A error minus B error. Return None if undefined."""
    check(cells)
    if type(shared) is not bool:
        raise ValueError("shared must be a boolean")
    keep = [not shared or (i != 2 and j != 2) for i, j in GRID]
    totals = [n if k else 0 for (n, _, _), k in zip(cells, keep)]
    a = sum(n for n, (i, _) in zip(totals, GRID) if i != 2)
    b = sum(n for n, (_, j) in zip(totals, GRID) if j != 2)
    if not a or not b:
        return None

    def endpoint(upper):
        score = Fraction(0)
        witness = []
        for (i, j), (n, p, q), k in zip(GRID, cells, keep):
            # Score this whole cell at its two possible extremes.
            def contribution(t):
                errors = (t, n - t, 0)
                return Fraction(errors[i], a) - Fraction(errors[j], b)
            choose = max if upper else min
            t = choose((p, n - q), key=contribution) if k else p
            witness.append(t)
            if k:
                score += contribution(t)
        return Endpoint(score, tuple(witness))

    return endpoint(False), endpoint(True)


def edge(f, lo, hi):
    """Endpoints and a possible turn of the rational difference on one edge."""
    yield lo
    if hi <= lo:
        return
    yield hi

    def rises(u):
        return f(u + 1) >= f(u)

    first = rises(lo)
    if first == rises(hi - 1):
        return
    left, right = lo, hi - 1
    while right - left > 1:
        mid = (left + right) // 2
        if rises(mid) == first:
            left = mid
        else:
            right = mid
    yield right


def harm(cells, truth):
    """B minus A error on the given class among each method's answers.

    truth=1 for misses, 0 for false alarms. None means a denominator
    could be empty, even if some completions have both denominators.
    """
    check(cells)
    if type(truth) is not int or truth not in (0, 1):
        raise ValueError("truth must be 0 or 1")
    limits = [(p, n - q) if truth else (q, n - p) for n, p, q in cells]
    for side in (0, 1):
        if not any(lo and pair[side] != 2 for (lo, _), pair in zip(limits, GRID)):
            return None
    wrong = 1 - truth
    x, y = 4 * wrong, 4 * truth  # shared wrong and shared correct cells

    def endpoint(upper):
        t = []
        for (i, j), (lo, hi) in zip(GRID, limits):
            # Off the diagonal, the two nonzero effects always have the same sign.
            up = i != j and (i == truth or j == wrong)
            t.append(hi if i != j and up == upper else lo)
        t[x] = t[y] = 0
        a, b = [sum(z for z, pair in zip(t, GRID) if pair[d] == wrong)
                for d in (0, 1)]
        na, nb = [sum(z for z, pair in zip(t, GRID) if pair[d] != 2)
                  for d in (0, 1)]

        def value(u, v):
            return Fraction(b + u, nb + u + v) - Fraction(a + u, na + u + v)

        def candidates():
            for u in limits[x]:
                for v in edge(lambda z: value(u, z), *limits[y]):
                    yield value(u, v), u, v
            for v in limits[y]:
                for u in edge(lambda z: value(z, v), *limits[x]):
                    yield value(u, v), u, v

        val, t[x], t[y] = (max if upper else min)(candidates())
        signals = tuple(t) if truth else tuple(n - z for (n, _, _), z in zip(cells, t))
        return Endpoint(val, signals)

    return endpoint(False), endpoint(True)
