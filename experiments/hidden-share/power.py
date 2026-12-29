"""Rational bounds on one-check sample size for the known pair in T-4399."""
from fractions import Fraction as R
from math import ceil, factorial
from itertools import product


def exp_bound():
    # log 19 > 2.944, log 20 < 3. Bound the Taylor remainder geometrically.
    x = R(2944, 1000)
    partial = sum(x**j/factorial(j) for j in range(19))
    assert partial+x**19/factorial(19)/(1-x/20) < 19
    assert sum(R(3)**j/factorial(j) for j in range(19)) > 20


def bound(t):
    # First 12-place upper bound invariant under the filter recursion.
    def ok(z):
        return z*(1-2*t*z) >= 2*t

    scale = 10**12
    lo, hi = 0, scale//2
    assert ok(R(hi, scale))
    while hi-lo > 1:
        m = (lo+hi)//2
        if ok(R(m, scale)):
            hi = m
        else:
            lo = m
    z = R(hi, scale)
    assert not ok(R(lo, scale)) and ok(z)
    delta = z*z/(4*(1-z*z))
    var = R(1, 4)-9*delta**2
    assert var > 0
    kl = delta**2/(2*var)
    need = ceil(R(9, 10)*R(2944, 1000)/kl)
    enough = ceil(6/t**4)

    # Independent sum of two-mark event probabilities.
    for x, target in [(0, 2*t*t), (R(-1, 4), 3*t*t)]:
        prob = mean = 0
        for s, u, answer in product((-1, 1), (-1, 1), (0, 1)):
            free = R(1, 4)+s*u*t*t
            yes = R(1, 8)+s*u*(1-x)*t*t
            mass = yes if answer else free-yes
            assert mass >= 0
            prob += mass
            mean += mass*s*u*(answer-R(1, 2))
        assert prob == 1 and mean == target
    return hi, need, enough


if __name__ == "__main__":
    exp_bound()
    for t in (R(1, 24), R(1, 3072)):
        z, n, m = bound(t)
        print(t, "coordinate bound", str(z)+"/10^12", "necessary", n, "sufficient", m)
