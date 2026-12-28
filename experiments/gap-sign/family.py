"""Analytic observables and per-query probability bounds for the hard family."""
from fractions import Fraction as F
from math import isqrt


K = F(-1, 4)
TIE = F(4, 5)
ALTERNATIVES = (F(3, 5), F(11, 10))
ACCURACIES = (F(3, 4), F(5, 8), F(9, 16), F(17, 32), F(1, 2))
HALF = F(1, 2)


def truth(z):
    return 1-(1-K)*z


def moments(t):
    """Report signed moments, then three detector-status controls."""
    label = (F(0), F(0), K*t*t, K*K*t*t)
    single = (-HALF, -HALF, HALF**2, HALF**2)
    return [label, single, single, (F(0),)*4]


def rho(t, z):
    return (2*z-1)*K*t*t


def adjacency(product, z):
    """Given incoming left and right conditional means with this product."""
    return (HALF + K*z*product)/(1+K*product)


def messages(t, z):
    """Contraction parameter and an upper bound on the posterior magnitude."""
    gamma = max(abs(K), abs(2*K*z), abs(2*K*(1-z)))
    if not t:
        return gamma, F(0)
    # The upper fixed point bound 2t / (1-gamma + sqrt(discriminant)).
    disc = (1-gamma)**2 + 4*gamma*t*t
    unit = 10**12
    root_lo = F(isqrt(disc.numerator*unit**2 // disc.denominator), unit)
    b = min(F(1), 2*t/(1-gamma+root_lo))
    assert b >= (t+gamma*b)/(1+gamma*b*t)
    return gamma, b


def half_width(t, z):
    """Maximum shift in a queried bit from 1/2, given all other information."""
    gamma, b = messages(t, z)
    return abs(K*(z-HALF))*b*b/(1-abs(K)*b*b)
