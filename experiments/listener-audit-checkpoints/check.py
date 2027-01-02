"""Recount by weighting complete binary prefixes instead of stopping paths."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb

from audit import RULES, assess


@cache
def accepted_by_total(visible, hidden, repeated, divisor):
    limit = min(hidden, 10)
    null = min(26 - visible, hidden)
    cutoffs = {}
    for j in range(1 if repeated else limit, limit + 1):
        tail = 0
        cutoff = min(j, null) + 1
        for k in range(min(j, null), 0, -1):
            if j - k <= hidden - null:
                tail += comb(null, k) * comb(hidden - null, j - k)
            if divisor * tail > comb(hidden, j):
                break
            cutoff = k
        cutoffs[j] = cutoff
    accepted = [0] * (limit + 1)
    for order in product((0, 1), repeat=limit):
        if any(min(sum(order[:j]), j - 1) >= cutoff for j, cutoff in cutoffs.items()):
            accepted[sum(order)] += 1
    return accepted


def recount(visible, hidden, positive, repeated, divisor):
    if hidden == 0:
        return Fraction(0)
    counts = accepted_by_total(visible, hidden, repeated, divisor)
    remaining = hidden - len(counts) + 1
    accepted = sum(
        count * comb(remaining, positive - k)
        for k, count in enumerate(counts)
        if 0 <= positive - k <= remaining
    )
    return Fraction(accepted, comb(hidden, positive))


if __name__ == "__main__":
    for name, repeated, divisor in RULES:
        actual = assess(repeated, divisor, recount)
        assert actual == assess(repeated, divisor), (name, actual)
        print(f"{name}: exact agreement")
