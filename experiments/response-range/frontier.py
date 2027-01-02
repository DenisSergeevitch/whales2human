"""Bound required trace accuracy over the whole allowed deviation range."""
from fractions import Fraction as F
from itertools import combinations, pairwise
from bounds import D


B = F(24, 1000)
GOAL = F(1, 2)  # .012 / B


def lower(lines, u):
    return max(a-b*u for a, b in lines)


def upper(points, u):
    for (x, y), (z, w) in pairwise(sorted(points.items())):
        if x <= u <= z:
            return y + (u-x)*(w-y)/(z-x)
    raise ValueError("deviation outside 0 through the cap")


def widest(points, lines):
    # The width is linear between knots of either bound.
    knots = set(points)
    for (a, b), (c, d) in combinations(lines, 2):
        if b != d:
            u = (a-c)/(b-d)
            if 0 < u < 1:
                knots.add(u)
    gaps = [(upper(points, x)-lower(lines, x), x) for x in knots]
    assert min(gaps)[0] >= 0
    return max(gaps)


def trace(problem):
    points = {}
    lines = [(F(0), F(0))]

    def solve(mode, x=F(0)):
        _, _, (h, l, n), (u, v) = problem.solve(u=x, mode=mode)
        assert n > 0 and l >= 0
        lines.append(((GOAL-h)/n, l/n))
        points[u] = v
        if mode == "noise":
            least, most = (GOAL-h-l*u)/n, v
        elif mode == "equal":
            least, most = (GOAL-h)/(l+n), u
        else:
            least, most = (GOAL-h)/l, u
        assert 0 <= (most-least)*B <= F(1, 100000)
        print(mode, "threshold", f"{float(least*B):.10f}", f"{float(most*B):.10f}",
              "at", f"{float(u*B):.10f}", f"{float(v*B):.10f}", flush=True)

    for mode in ("noise", "variation", "equal"):
        solve(mode)
    points[F(1)] = F(0)
    while True:
        gap, x = widest(points, lines)
        if gap*B <= F(1, 10000):
            break
        x = F(round(x*D), D)
        if x in points:
            raise ArithmeticError("Unresolved width at a checked point")
        solve("noise", x)
    print("maximum width", float(gap*B))
    print("deviation, lower and upper required noise")
    for u in sorted(points):
        print(*(f"{float(x*B):.10f}" for x in [u, lower(lines, u), points[u]]))
    print("lower lines in original units, intercept minus slope times deviation")
    for a, b in lines:
        print(f"{float(a*B):.10f}", f"{float(b):.10f}")
    # Post hoc reading of the same envelope at the isolated threshold.
    v = GOAL/2
    lo = max((a-v)/b for a, b in lines if b)
    hi = min(x+(z-x)*(y-v)/(y-w)
             for (x, y), (z, w) in pairwise(sorted(points.items())) if y > v >= w)
    print("deviation where the isolated threshold meets this frontier",
          float(lo*B), float(hi*B))
    return points, lines
