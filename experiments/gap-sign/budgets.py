"""Cost of naming a sign. Finite guarantees and a known-law benchmark."""
import sys
from fractions import Fraction as F
from math import ceil, exp, floor
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from family import ACCURACIES, ALTERNATIVES, HALF, TIE, adjacency, half_width, moments, rho, truth
from rule import around, polynomial, radius, sign


SIZES = [2**j for j in range(6, 45)]


def divergence_limit(p, q):
    """Taylor upper bound on kl(p,q), in nats."""
    return (p-q)**2/(2*min(p*(1-p), q*(1-q)))


def lower(t, z):
    fresh = max(divergence_limit(adjacency(s*t*t, z), adjacency(s*t*t, TIE))
                for s in (-1, 1))
    other = divergence_limit(HALF+half_width(t, z), HALF-half_width(t, TIE))
    return tuple(ceil(F(19, 10)/x) if x else "impossible" for x in (fresh, other))


def sufficient(t, z, k, sizes=SIZES):
    """Cover both the sampling error in the sample center and the test width."""
    label, *controls = moments(t)
    for n in sizes:
        before = radius(10 if k == 1 else 12, n)
        if k == 4:
            strengths = []
            for u, v, s1, s2 in [label, *controls]:
                g = around(s1, before)-around(u, before)*around(v, before)
                strengths.append(g.square())
            if strengths[0].lo <= max(x.hi for x in strengths[1:]):
                continue
        calibration = before + radius(12 if k == 1 else 15, n)
        audit = radius(6, n) + radius(9, n)
        answer = sign(polynomial(label, rho(t, z), calibration, audit))
        if answer:
            assert answer*truth(z) > 0
            return n
    return None


def cut(n, p):
    """Numerical lower-tail cutoff for a known binomial probability."""
    from scipy.stats import binom

    alpha = .025 - 1e-12
    i = int(binom.ppf(alpha, n, p))
    while binom.cdf(i, n, p) > alpha:
        i -= 1
    while i < n and binom.cdf(i+1, n, p) <= alpha:
        i += 1
    return i


def known(t, n):
    # For negative K, the success probability increases with true lambda.
    from scipy.stats import binom

    null = float((1+rho(t, TIE))/2)
    lo, hi = cut(n, null), n-cut(n, 1-null)
    size = binom.cdf(lo, n, null) + binom.sf(hi-1, n, null)
    assert size <= .05
    p, q = (float((1+rho(t, z))/2) for z in ALTERNATIVES)
    return lo, hi, size, binom.sf(hi-1, n, p), binom.cdf(lo, n, q)


def main():
    # log 2 via positive terms of the atanh series and log(19/16) <= 3/16.
    log2lo = 2*sum(F(1, j*3**j) for j in (1, 3, 5))
    assert (14*log2lo-F(3, 16))/5 > F(19, 10)
    for k in (1, 4):
        r, s = (12, 10) if k == 1 else (15, 12)
        risk = 8*k*exp(-r/2)+2*exp(-9/2)
        power = 1-8*k*exp(-s/2)-2*exp(-3)-exp(-SIZES[0]/4)
        assert risk < .05 and power > .8
        print("K, risk at most, power at least", k, ceil(risk*1e5)/1e5, floor(power*1e5)/1e5)
    print("p, lambda, lower fresh, lower any gaps, sufficient K=1, K=4, known-law first dyadic n")
    for p in ACCURACIES:
        t = 2*p-1
        if t:
            lo, hi, size, a, b = known(t, 500)
            print("500 cutoffs, tie, positive power, negative power",
                  lo, hi, *(f"{x:.8f}" for x in (size, a, b)))
        for j, z in enumerate(ALTERNATIVES):
            sufficient_n = [sufficient(t, z, k) for k in (1, 4)]
            first = next((n for n in SIZES if t and known(t, n)[3+j] >= .8), None)
            print(p, truth(z), *lower(t, z), *sufficient_n, first)
            if t:
                print("max independent units, K=1 and K=4",
                      *(25*n if n else None for n in sufficient_n))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions for the replay.")
    main()
