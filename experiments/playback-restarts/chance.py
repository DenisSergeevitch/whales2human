"""After review, apply the actual descriptive lead rule to independent bouts."""
from fractions import Fraction as F
from itertools import product
from math import comb


def binomial(n, p):
    return [(F(x, n), comb(n, x)*p**x*(1-p)**(n-x)) for x in range(n+1)]


def passes(a, b):
    total = F(0)
    for draw in product(*(binomial(n, p) for n, p in
                           [(3, a), (2, b), (6, a), (1, b), (7, a), (1, b)])):
        rates, weights = zip(*draw)
        s = [rates[i]-rates[i+1] for i in (0, 2, 4)]
        if s[0]+s[1] > 0 and s[2] > 0 and sum(s) >= F(3, 10):
            w = F(1)
            for weight in weights:
                w *= weight
            total += w
    return total


for a, b in [(F(6, 31), F(6, 31)), (F(1, 2), F(1, 10))]:
    print(a, b, float(passes(a, b)))
