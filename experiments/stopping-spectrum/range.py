"""T-4447. Rational grid and independent search along each isospectral set."""
from collections import Counter
from fractions import Fraction as R
from itertools import product
from math import isqrt


def region(t, d):
    assert 0 < t < 2 and t-1 <= d < t*t/4
    if d == t-1:
        return "stochastic"
    if d >= 0:
        return "nonnegative"
    if -d <= (1-t)**2:
        return "balanced"
    return "capped"


def upper(t, d, bits=44):
    """Bracket the upper endpoint. Only the balanced case needs a root."""
    kind = region(t, d)
    if kind == "stochastic":
        return d, d
    if kind == "nonnegative":
        return R(1), R(1)
    if kind == "capped":
        x = t+d/(1-t)
        return x, x
    z = -d
    q = 2**bits
    j = isqrt(z.numerator*q*q//z.denominator)
    u = R(j, q)
    v = u if u*u == z else R(j+1, q)
    assert u*u <= z <= v*v
    return 1-2*v, 1-2*u


def possible(t, d, x):
    if x < t-1:
        return False
    if region(t, d) == "balanced":
        return x < 1 and (1-x)**2 > -4*d
    bound = upper(t, d)[0]
    return x == d if d == t-1 else x < bound


def ruling(t, d):
    if t > 1:
        return "persistence"
    if t < 1 and d <= (-R(1, 4) if t <= R(1, 2) else -t*(1-t)):
        return "excess"
    if t == 1:
        return "neutral" if d == 0 else "nonnegative lambda"
    return "both signs"


def grid():
    # Physical matrices K = ((a,c),(e,b)) and P = ((1-x,x),(y,1-y)).
    side = [(R(i, 12), R(j, 12)) for i in range(1, 12)
            for j in range(1, 13-i)]
    branches = Counter()
    pairs = Counter()
    spectra = set()
    for (a, c), (b, e) in product(side, repeat=2):
        t, d = a+b, a*b-c*e
        spectra.add((t, d))
        case = region(t, d)
        branches[case] += 1
        found = []
        for i in range(1, 12):
            x = R(i, 12)
            if x < c or x > 1-a:
                continue
            for j in range(1, 12):
                y = R(j, 12)
                if y < e or y > 1-b:
                    continue
                z = 1-x-y
                assert possible(t, d, z)
                found.append(z)
                pairs[case] += 1
                verdict = ruling(t, d)
                assert verdict != "excess" or z < 0
                assert verdict != "persistence" or z > 0
                assert verdict != "nonnegative lambda" or z >= 0
                assert verdict != "neutral" or z == 0
        assert min(found) == t-1
    print("grid K, (K,P)", sum(branches.values()), sum(pairs.values()))
    for kind in sorted(branches):
        print(kind, branches[kind], pairs[kind])
    print("distinct spectra", len(spectra))
    print("spectral decisions", sorted(Counter(ruling(*s) for s in spectra).items()))
    return spectra


def witness(t, d, target):
    """Direct dyadic feasibility search, without using the optimum formula.

    For a selected K diagonal a, search the rational cross entry c for
    c+e < 1-target. Use a dyadic mesh on a and bisect the sum inequality
    with integer square-root brackets on the corresponding quadratic.
    """
    assert d > t-1
    s = 1-target
    for level in range(3, 19):
        q = 2**level
        # The target can only be reached with 4*(a*(t-a)-d) < s**2.
        # Enumerate dyadic a outward from t/2, sorted from largest a.
        limit = (t*t/4-d)*q*q
        largest = isqrt(limit.numerator//limit.denominator)
        # a = t/2+i/q must stay below t, 1, and the zero-product root.
        largest = min(largest, (t*q/2).__ceil__()-1, ((1-t/2)*q).__ceil__()-1)
        for i in range(largest, -1, -1):
            a = t/2 + R(i, q)
            b = t-a
            prod = a*b-d
            if prod <= 0:
                continue
            disc = s*s-4*prod
            if disc <= 0:
                break
            scaled = disc*2**96
            r = R(isqrt(scaled.numerator//scaled.denominator), 2**48)
            lo = max(prod/(1-b), (s-r)/2)
            hi = min(1-a, (s+r)/2)
            if lo > hi:
                continue
            c = (lo+hi)/2
            e = prod/c
            if c+e < s:
                assert a+b == t and a*b-c*e == d
                assert min(a, b, c, e) > 0 and a+c <= 1 and b+e <= 1
                return level, (a, c, e, b)
    raise AssertionError((t, d, target))


def search(spectra):
    worst = Counter()
    for t, d in sorted(spectra):
        if d == t-1:
            continue
        lo, hi = upper(t, d)
        assert hi-lo <= R(1, 2**42)
        target = hi-R(1, 100)
        # Also demand an explicit positive lambda for an ambiguous spectrum.
        if ruling(t, d) == "both signs":
            assert lo > 0
            target = max(target, R(0))
        level, (a, c, e, b) = witness(t, d, target)
        assert 1-c-e > target and possible(t, d, 1-c-e)
        worst[level] += 1
    print("nonstochastic spectra checked near upper endpoint", sum(worst.values()))
    print("first successful dyadic levels", sorted(worst.items()))


if __name__ == "__main__":
    search(grid())
