"""Exact geometry checks, independent of the recording scores."""

from itertools import combinations
from math import acos, degrees, dist, hypot, isclose, sqrt

from score import FS, OFFSET, SPEED, Link, estimate, pressure


def close(x, y):
    if not isclose(x, y, abs_tol=1e-9):
        raise AssertionError((x, y))


def test():
    # A fixed regular tetrahedron seen in a frame tilted relative to the surface.
    a = 0.70
    scale = a / sqrt(8)
    x = [(scale*i, scale*j, scale*k) for i, j, k in
         [(1,1,1), (1,-1,-1), (-1,1,-1), (-1,-1,1)]]
    p = (0, 35, 8.75)
    normal = (0.6, 0.0, 0.8)
    for z in (2., 4.):
        real = [v - z*n for v, n in zip(p, normal)]
        image = [v + z*n for v, n in zip(p, normal)]
        # Here the receiver-center depth is p dot normal.
        h = sum(v*n for v, n in zip(p, normal))
        rx = [[(dist(point, vertex) / SPEED + OFFSET) * FS for point in (image, real)]
              for vertex in x]
        link = Link(a, h, 1., 1., 0., {"MM": rx}, {})
        result = estimate(link, "MM")
        close(result.depth, z)
        close(estimate(link, "MM", mode="mean").depth, z)
        close(result.early.ratio, 1)
        close(result.late.ratio, 1)
        close(result.early.side, a)
        theta = degrees(acos(sum(i*j for i, j in zip(real, image)) /
                             (hypot(*real)*hypot(*image))))
        close(theta, result.angle)
    lags = [10.0, -9.0, 7.0, -8.0]
    link.pairs["high"] = [[lags[j] - lags[i]] for i, j in combinations(range(4), 2)]
    for got, want in zip(pressure(link, "high"), lags):
        close(got, want)
    print("Depth, single-front geometry, orientation and pair signs checked.")


if __name__ == "__main__":
    test()
