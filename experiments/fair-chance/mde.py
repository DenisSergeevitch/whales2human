"""Smallest effect a published comparison would have found 80% of the time.

Both coders use this, so that arithmetic is not a source of disagreement.
Two-sided 5% test. Every answer is optimistic if cases inside a unit depend on each other.

python3 mde.py interval LOW HIGH UNITS     95% interval of a mean over UNITS dates or animals
python3 mde.py units VALUE VALUE ...       one gain per date or animal (three or more)
python3 mde.py counts K1 N1 K0 N0          two shares; give N0 as 0 if K0 is an expected share
python3 mde.py corr UNITS                  a correlation over UNITS points
"""
import sys
from math import atanh, sqrt, tanh
from statistics import NormalDist, mean, stdev

from scipy.stats import t

Z = NormalDist().inv_cdf
Z95, Z80 = Z(.975), Z(.8)


def factor(units):
    """Standard errors needed: 2.80 for many units, more for few."""
    return t.ppf(.975, units - 1) + t.ppf(.8, units - 1)


def interval(low, high, units):
    return factor(units) * (high - low) / (2 * Z95)


def from_units(values):
    n, centre, se = len(values), mean(values), stdev(values) / sqrt(len(values))
    half = t.ppf(.975, n - 1) * se
    return centre, centre - half, centre + half, factor(n) * se


def from_counts(k1, n1, k0, n0):
    """Difference in shares seen 80% of the time (normal approximation), up and down."""
    p0 = k0 / n0 if n0 else k0
    inverse = 1 / n0 if n0 else 0

    def seen(p1):
        pool = (p1 * n1 + p0 * n0) / (n1 + n0) if n0 else p0
        null = sqrt(pool * (1 - pool) * (1 / n1 + inverse))
        true = sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) * inverse)
        return abs(p1 - p0) >= Z95 * null + Z80 * true

    steps = range(1, 10001)
    up = next((i / 1e4 for i in steps if p0 + i / 1e4 <= 1 and seen(p0 + i / 1e4)), None)
    down = next((i / 1e4 for i in steps if p0 - i / 1e4 >= 0 and seen(p0 - i / 1e4)), None)
    p1 = k1 / n1
    half = Z95 * sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) * inverse)
    return p1 - p0, p1 - p0 - half, p1 - p0 + half, up, down


def main(kind, *args):
    x = [float(a) for a in args]
    if kind == "interval":
        print(f"mde {interval(*x):.6g}")
    elif kind == "units":
        print("mean {:.6g}  95% {:.6g} to {:.6g}  mde {:.6g}".format(*from_units(x)))
    elif kind == "counts":
        d, low, high, up, down = from_counts(*x)
        print(f"difference {d:.4f}  95% {low:.4f} to {high:.4f}  mde up {up}  mde down {down}")
    elif kind == "corr":
        print(f"mde r {tanh((Z95 + Z80) / sqrt(x[0] - 3)):.3f}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
