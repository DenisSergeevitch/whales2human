"""Certify a worst ratio of expected widths over all p and last-date laws."""

import sys
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import belt

TOLERANCE = Q(1, 10**7)
MAX_DEPTH = 30


def widths():
    def size(j, k, method):
        left, right = belt.panel(j, k)[1][method]
        return right-left
    return {(j, k): (size(j, k, "Z"), size(j, k, "J")) for j, k in belt.PANELS}


def coefficients(a, b, values):
    """p=(1-t)a/10 + t b/10, K is b with probability t and a otherwise.

    Conditional on i of the eleven mixture choices selecting b, K equals
    b with probability i/11, otherwise a. The remaining choices describe
    ten independent Bernoulli signs with possibly different probabilities.
    """
    out = [[Q(0)]*12 for _ in range(2)]
    for h in range(11):
        low = belt.sign_law(10-h, Q(a, 10))
        high = belt.sign_law(h, Q(b, 10))
        dist = [Q(0)]*11
        for s, x in enumerate(low):
            for r, y in enumerate(high):
                dist[s+r] += x*y
        assert sum(dist) == 1
        for i, k, chance in [(h, a, Q(11-h, 11)), (h+1, b, Q(h+1, 11))]:
            for j, weight in enumerate(dist):
                for v in (0, 1):
                    out[v][i] += chance*weight*values[j, k][v]
    return out


def direct(a, b, p, values):
    assert a <= 10*p <= b
    u = (10*p-a)/(b-a)
    return [sum(comb(10, j)*p**j*(1-p)**(10-j)
                * ((1-u)*values[j, a][v]+u*values[j, b][v]) for j in range(11))
            for v in (0, 1)]


def check(a, b, polynomials, values):
    for i in range(12):
        t = Q(i, 11)
        p = ((1-t)*a+t*b)/10
        weights = belt.sign_law(11, t)
        computed = [sum(w*x for w, x in zip(weights, row, strict=True))
                    for row in polynomials]
        assert computed == direct(a, b, p, values)


def halves(row):
    left, right = [row[0]], [row[-1]]
    while len(row) > 1:
        row = [(s+t)/2 for s, t in zip(row, row[1:])]
        left.append(row[0])
        right.append(row[-1])
    return left, right[::-1]


def upper_ratio(a, b):
    assert min(b) > 0
    return max(x/y for x, y in zip(a, b, strict=True))


def certify(values):
    stack = []
    witness = (Q(0), 0, 1, Q(0))
    upper = Q(0)
    for a, b in combinations(range(11), 2):
        numerator, divisor = coefficients(a, b, values)
        check(a, b, (numerator, divisor), values)
        stack.append((a, b, Q(a, 10), Q(b, 10), numerator, divisor, 0))

    leaves = deepest = 0
    while stack:
        a, b, l, r, num, den, depth = stack.pop()
        bound = upper_ratio(num, den)
        witness = max(witness, (num[0]/den[0], a, b, l), (num[-1]/den[-1], a, b, r))
        if bound <= witness[0]+TOLERANCE or depth >= MAX_DEPTH:
            upper = max(upper, bound)
            leaves += 1
            deepest = max(depth, deepest)
            continue
        mid = (l+r)/2
        n1, n2 = halves(num)
        d1, d2 = halves(den)
        stack.append((a, b, l, mid, n1, d1, depth+1))
        stack.append((a, b, mid, r, n2, d2, depth+1))

    lower, a, b, p = witness
    n, d = direct(a, b, p, values)
    assert lower == n/d <= upper
    assert upper-lower <= TOLERANCE or deepest == MAX_DEPTH
    print("Pairs / evaluation points / leaves / deepest", 55, 55*12, leaves, deepest)
    print("Witness a b p chance of b", a, b, p, (10*p-a)/(b-a))
    print("Width Z J", "%.10f %.10f" % (n, d))
    # Round printed bounds outwards to 10 places.
    scale = 10**10
    print("Ratio brackets in 1e-10 units", int(scale*lower), -((-scale*upper)//1))
    print("Strictly narrower", "yes" if upper < 1 else "no" if lower >= 1 else "unresolved")
    print("At least 1 percent", "yes" if upper <= Q(99, 100) else
          "no" if lower > Q(99, 100) else "unresolved")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    w = widths()
    assert all(w[j, k][1] == w[j, 0][1] for j, k in w)
    diffs = [(x-y, j, k) for (j, k), (x, y) in w.items()]
    largest, j, k = max(diffs)
    print("Wider cells", sum(v > 0 for v, _, _ in diffs), "of", len(diffs))
    print("Largest widening j k delta", j, k, "%.10f" % largest)
    print("Widths there", "%.10f %.10f" % w[j, k])
    certify(w)


if __name__ == "__main__":
    main()
