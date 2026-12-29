"""Couple the observed part of both histories and refine the power certificate."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import ceil
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from budgets import divergence_limit, lower, sufficient
from check import histories
from family import ACCURACIES, ALTERNATIVES, K, TIE, adjacency, messages, truth
from rule import Interval


def side_bounds(t, z, depth=3):
    """Labels run from the outermost retained start toward the gap."""
    gamma, b = messages(t, z)
    transitions = (K, 2*K*z, 2*K*(1-z))
    out = {}
    for length in range(1, depth+1):
        start = gamma*b if length == depth else F(0)
        for labels in product(range(2), repeat=length):
            for flags in product(range(3), repeat=length-1):
                means = Interval(-start, start)
                for j, x in enumerate(labels):
                    if j:
                        a = transitions[flags[j-1]]
                        means *= Interval(a, a)
                    e = t*(2*x-1)
                    means = Interval(*((m+e)/(1+e*m) for m in means))
                assert -b <= means.lo <= means.hi <= b
                out[labels, flags] = means
    assert len(out) == 2*sum(6**i for i in range(depth))
    return out


def bounds(sides, left, right, z):
    return Interval(*sorted(adjacency(v, z) for v in sides[left]*sides[right]))


def validate(p, z, sides):
    def verify(j, labels, flags, value):
        # flags omits the gap at index j. Read the right side backwards.
        i = max(0, j-2)
        left = (labels[i:j+1], flags[i:j])
        right = (labels[j+1:j+4][::-1], flags[j:j+2][::-1])
        prob = bounds(sides, left, right, z)
        assert prob.lo <= value <= prob.hi
    return histories(p, z, verify)


def required(t, z, alt, tie):
    # Swapping sides preserves both products. The Taylor bound is separately
    # convex in the two probabilities, so its maximum is at a corner.
    maximum = F(0)
    for left, right in combinations_with_replacement(alt, 2):
        ps = bounds(alt, left, right, z)
        qs = bounds(tie, left, right, TIE)
        maximum = max(maximum, *(divergence_limit(p, q) for p in ps for q in qs))
    if maximum == 0:
        assert not t
        return "impossible"
    return max(lower(t, z)[1], ceil(F(19, 10)/maximum))


def first_certificate(t, z, k):
    """The interval inclusion argument only applies to this sufficient rule."""
    low, high = 63, sufficient(t, z, k)
    if high is None:
        return None
    while low+1 < high:
        n = (low+high)//2
        if sufficient(t, z, k, [n]) is None:
            low = n
        else:
            high = n
    assert sufficient(t, z, k, [high]) == high
    assert high == 64 or sufficient(t, z, k, [high-1]) is None
    return high


def main():
    count = 0
    print("p, lambda, unrestricted lower before and after, sufficient K=1, K=4, ratio")
    for p in ACCURACIES:
        t = 2*p-1
        tie = side_bounds(t, TIE)
        count += validate(p, TIE, tie)
        for z in ALTERNATIVES:
            alt = side_bounds(t, z)
            count += validate(p, z, alt)
            need = required(t, z, alt, tie)
            one, four = (first_certificate(t, z, k) for k in (1, 4))
            ratio = f"{four/one:.6f}" if one and four else None
            print(p, truth(z), lower(t, z)[1], need, one, four, ratio)
    print("local-history probabilities checked", count, "mismatches 0")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    main()
