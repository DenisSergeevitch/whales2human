"""Two synthetic mechanisms. Entries in row order 00 01 10 11."""
from fractions import Fraction as F


def v(xs, den=10):
    return tuple(F(i, den) for i in xs)


def make(name="primary", noise=True):
    if name == "primary":
        p = v([8, 12, 11, 9], 20)
        f = v([8, 36, 33, 36], 200)
        a = v([8, 2, 7, 3])
    elif name == "double":
        p = v([8, 2, 2, 8])
        f = v([736, 10, 10, 736], 1000)
        a = v([9, 5, 5, 1])
    else:
        raise ValueError(name)
    keep = tuple(x-y for x, y in zip(p, f))
    d = tuple(x*y for x, y in zip(keep, a))
    labels = d, tuple(x-y for x, y in zip(keep, d))
    sens = tuple(v(xs) for xs in [(2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2)])
    return f, labels, sens, v([2, 4, 5] if noise else [0]*3, 20)
