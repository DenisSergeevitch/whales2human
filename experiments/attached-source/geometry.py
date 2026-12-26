"""Times in physical milliseconds and positions in millimetres."""
from fractions import Fraction as F

from sample import CLOCK


def choose(pair, positive, adjustment, clock=CLOCK):
    a, b = pair
    t = a[0]
    B, Q = clock[1]
    u = B+Q*b[0]
    change = adjustment if a[1] in positive else max(-adjustment, min(adjustment, (t-u)/(1+Q)))
    return t-change, u+Q*change


def grid(p, h, clock=CLOCK):
    blocks = []
    for (k, z), (b, q) in zip(p.pressure, clock):
        blocks += [(b+q*100*i)//h for i in (k, k+len(z)-1)]
    return min(blocks), max(blocks)+3
