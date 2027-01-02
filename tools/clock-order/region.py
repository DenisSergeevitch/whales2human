"""Convex polygon of possible (offset in s, drift in ppm) pairs."""
from fractions import Fraction as Q


def box(offset, drift):
    a, b = map(Q, offset)
    c, d = map(Q, drift)
    return list(dict.fromkeys([(a, c), (b, c), (b, d), (a, d)]))


def cut(vertices, slack):
    """Intersect with affine slack >= 0, retaining degenerate edges and points."""
    out = []
    for p, q in zip(vertices[-1:] + vertices[:-1], vertices):
        f, g = slack(p), slack(q)
        if f * g < 0:
            t = f / (f - g)
            out.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
        if g >= 0:
            out.append(q)
    return list(dict.fromkeys(out))


def interior(vertices):
    """An exact relative-interior point with at most three denominators."""
    p = vertices[0]
    if len(vertices) == 1:
        return p
    q = vertices[1]
    for r in vertices[2:]:
        if (r[0]-p[0])*(q[1]-p[1]) != (r[1]-p[1])*(q[0]-p[0]):
            return tuple((x+y+z)/3 for x, y, z in zip(p, q, r))
    # On a segment use the two extreme ends, including vertical segments.
    return tuple((x+y)/2 for x, y in zip(min(vertices), max(vertices)))
