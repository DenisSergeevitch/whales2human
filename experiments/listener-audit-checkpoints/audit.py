"""Exact false passage for fixed and repeated blind-review checkpoints."""
from fractions import Fraction
from functools import cache
from math import comb


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


@cache
def passes(visible, hidden, draws, positives, divisor):
    adjusted = min(positives, draws - 1)
    if adjusted <= 0:
        return False
    null = min(26 - visible, hidden)
    tail = sum(
        choose(null, k) * choose(hidden - null, draws - k)
        for k in range(adjusted, draws + 1)
    )
    return divisor * tail <= comb(hidden, draws)


def passage(visible, hidden, positive, repeated, divisor):
    paths = {0: 1}
    accepted = 0
    limit = min(10, hidden)
    for draws in range(1, limit + 1):
        surviving = {}
        for k in range(max(0, draws - hidden + positive), min(draws, positive) + 1):
            prefixes = paths.get(k, 0) + paths.get(k - 1, 0)
            if (repeated or draws == limit) and passes(visible, hidden, draws, k, divisor):
                accepted += prefixes * choose(hidden - draws, positive - k)
            else:
                surviving[k] = prefixes
        paths = surviving
    return Fraction(accepted, comb(hidden, positive))


def assess(repeated, divisor, score=passage):
    below = sum(
        comb(40, total) * max(
            score(a, 40 - a - b, total - a, repeated, divisor)
            for a in range(total + 1)
            for b in range(41 - total)
        )
        for total in range(27)
    ) / 2**40
    immediate = Fraction(sum(comb(40, k) for k in range(27, 41)), 2**40)
    return below + immediate, below


RULES = (("terminal", False, 40), ("repeated", True, 40), ("divided", True, 400))

if __name__ == "__main__":
    for name, repeated, divisor in RULES:
        rate, below = assess(repeated, divisor)
        print(f"{name}: {float(rate):.8%} total, {float(below):.8%} below 27")
