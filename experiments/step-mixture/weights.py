"""Expected weight on a nonzero edge in one unit of disjoint random pairs."""
from fractions import Fraction
from functools import lru_cache
from math import comb


def probability(n):
    return Fraction(n//2, comb(n, 2))


def convolution(x, y):
    weights = [Fraction(0)]*(len(x)+len(y)-1)
    for i, p in enumerate(x):
        for j, q in enumerate(y):
            weights[i+j] += p*q
    return tuple(weights)


@lru_cache(None)
def zero_distribution(n, c):
    """c disjoint zero edges among n rows in a single cell."""
    if c < 0 or 2*c > n:
        raise ValueError("invalid zero edge count")
    coeff = [Fraction(0)]*(1+c)
    joint = Fraction(1)
    for k in range(c+1):
        if k:
            joint *= probability(n-2*k+2)
        expected_subsets = comb(c, k)*joint
        for i in range(k+1):
            coeff[i] += expected_subsets * (-1)**(k-i) * comb(k, i)
    if min(coeff) < 0 or sum(coeff) != 1:
        raise ArithmeticError("invalid zero edge distribution")
    return tuple(coeff)


@lru_cache(None)
def edge_weight(sizes, cell, removed):
    """sizes lists (n, c) per cell. removed counts zero edges hit by this edge."""
    pairs = sum(n//2 for n, _ in sizes)
    if pairs <= sum(c for _, c in sizes):
        raise ValueError("a matching could contain no nonzero pair")
    p = probability(sizes[cell][0])
    total = (Fraction(1),)
    for i, (n, c) in enumerate(sizes):
        if i == cell:
            n -= 2
            c -= removed
        total = convolution(total, zero_distribution(n, c))
    return p * sum(q / (pairs-i) for i, q in enumerate(total))
