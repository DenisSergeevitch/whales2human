"""T-4405. A 2- and 3-mark table check. No external dependencies.

python -I recover.py --h 3 9 9 3 --g 2 8 8 2 --t 4 2 2 4
H, G and T use the same denominator. Supply counts in order 00 01 10 11.
Use once at a fixed sample size, with independent qualifying recordings.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt


def trace(m):
    return m[0]+m[3]


def det(m):
    return m[0]*m[3]-m[1]*m[2]


def adj(m):
    return (m[3], -m[1], -m[2], m[0])


def product(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h)


def minus(x, y):
    return tuple(i-j for i, j in zip(x, y))


def invariants(h, g, t):
    """Return det H, D^2 tr K and D^2 det K. Also works on intervals."""
    d = det(h)
    a = trace(product(g, adj(h)))
    b = trace(product(t, adj(h)))
    c = trace(product(g, adj(t)))
    common = a*b-(a+c)*d
    return d, d*d+d*d+common, d*d+common+det(g)*det(minus(h, t))


def similar(h, g, t):
    """Physical K in an observable basis, generally not a probability matrix."""
    if not det(h):
        raise ValueError("singular H")
    inv = tuple(F(x)/det(h) for x in adj(h))
    identity = (1, 0, 0, 1)
    return minus(identity, product(product(g, inv), minus(identity, product(t, inv))))


@dataclass(frozen=True)
class Interval:
    lo: int
    hi: int

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __add__(self, other):
        return Interval(self.lo+other.lo, self.hi+other.hi)

    def __sub__(self, other):
        return self+(-other)

    def __mul__(self, other):
        z = [a*b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Interval(min(z), max(z))


def inspect(h, g, t):
    """A fixed-size 95% guard for the sign under separable survival."""
    if any(len(z) != 4 or any(type(x) is not int or x < 0 for x in z)
           for z in (h, g, t)):
        raise ValueError("use four nonnegative integer counts per table")
    n = sum(h)
    if n == 0 or any(i < j for i, j in zip(h, g)):
        raise ValueError("require n > 0 and G contained in H")
    if any(sum(h[i:i+2]) < sum(t[i:i+2]) for i in (0, 2)):
        raise ValueError("a T row exceeds its H row")
    # Smallest integer e with 8e^2 >= 25n.
    e = 1+isqrt((25*n-1)//8)

    def box(z):
        return tuple(Interval(max(0, v-e), min(n, v+e)) for v in z)

    d, _, delta = invariants(box(h), box(g), box(t))
    if d.lo <= 0 <= d.hi or delta.lo <= 0 <= delta.hi:
        return "abstain"
    return "negative" if delta.hi < 0 else "positive"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("--h", "--g", "--t"):
        parser.add_argument(key, type=int, nargs=4, required=True)
    args = parser.parse_args()
    verdict = inspect(args.h, args.g, args.t)
    print("Fixed-size sign under separable continuation:", verdict)
    d, tau, delta = invariants(args.h, args.g, args.t)
    if d:
        print("Plug-in trace and determinant:", F(tau, d*d), F(delta, d*d))
    else:
        print("Singular table")
