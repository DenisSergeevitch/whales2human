"""Necessary conditions on one moving source. Times in seconds, ranges in metres."""
from fractions import Fraction as F
from itertools import combinations, product
from math import inf, isqrt, lcm

C = F("1469.1")


def interval(gap, h, error=F(1, 1000), radius=0, speed=10):
    """Bound the emission spacing from one absolute local gap."""
    margin = 2*(C*error + h + radius)
    return max(0, (C*abs(gap)-margin)/(C+speed)), (C*abs(gap)+margin)/(C-speed)


def durations(intervals):
    """Minimum distinct positive distances, ignoring how they share points."""
    end, count = 0, 0
    for lower, upper in sorted(intervals, key=lambda x: x[1]):
        if lower > end:
            end = upper
            count += 1
    return count


def feasible(k, pairs, limits):
    # t[v] <= t[u] + w for every directed edge (u,v,w).
    edges = [(i+1, i, 0) for i in range(k-1)]
    for (u,v), (lower,upper) in zip(pairs, limits):
        edges.extend([(u,v,upper), (v,u,-lower)])
    times = [0]*k
    for _ in range(k):
        moved = False
        for u,v,w in edges:
            if times[u] + w < times[v]:
                times[v] = times[u] + w
                moved = True
        if not moved:
            return [t-times[0] for t in times]
    return None


def layout(intervals):
    """Shortest list of times meeting all positive interval constraints.

    This is an exact solution of the duration relaxation only. The list
    need not describe a physical source trajectory or coherent ray choices.
    """
    needed = [(a,b) for a,b in intervals if a > 0]
    if not needed:
        return [0]
    scale = lcm(*(q.denominator for pair in needed for q in pair))
    limits = [(int(a*scale),int(b*scale)) for a,b in needed]
    for k in range(2, len(limits)+1):
        edges = list(combinations(range(k), 2))
        for pairs in product(edges, repeat=len(limits)):
            times = feasible(k, pairs, limits)
            if times is not None:
                return [F(t,scale) for t in times]
    # A shared origin and one point per constraint always work.
    return [0] + sorted(a for a,_ in needed)


def root(n, up=False):
    """Enclose sqrt of a nonnegative rational by directed rounding."""
    scale = 10**12
    scaled = n*scale**2
    low = isqrt(scaled.numerator // scaled.denominator)
    return F(low + (up and low*low < scaled), scale)


def depth(bounds, positions, radius=0):
    """Return lower and upper depth limits and their active constraints.

    bounds are nonempty excess-distance intervals from the local check.
    positions maps buoy names to (x, y, positive depth), all rational.
    """
    a, b = {}, {}
    low, high = 0, inf
    lower, upper = None, None
    for name, (l,u) in bounds.items():
        h = positions[name][2]
        if l/2 > low:
            low, lower = l/2, name
        a[name] = root((2*(h+radius)/l)**2-1, up=True) if l else inf
        if not u and h > radius:
            high, upper = 0, name
        b[name] = root(max(0, (2*max(F(0),h-radius)/u)**2-1)) if u else 0
    for i,j in combinations(bounds,2):
        d2 = sum((x-y)**2 for x,y in zip(positions[i][:2],positions[j][:2]))
        d_min = max(0, root(d2)-2*radius)
        d_max = root(d2, up=True)+2*radius
        total = a[i]+a[j]
        if d_min > 0 and total != inf:
            floor = d_min/total if total else inf
            if floor > low:
                low, lower = floor, i+j
        for p,q in [(i,j),(j,i)]:
            if b[q] > a[p]:
                ceiling = (d_max + b[q]*bounds[q][1]/2)/(b[q]-a[p])
                if ceiling < high:
                    high, upper = ceiling, p+q
    return low, high, lower, upper


def count(gaps, positions, error=F(1,1000), radius=0, speed=10):
    """Apply the joint depth test only if no positive duration is required."""
    limits = {i:interval(g, positions[i][2], error, radius, speed) for i,g in gaps.items()}
    times = layout(limits.values())
    check = None
    minimum = len(times)
    if minimum == 1:
        bounds = {i:(max(0,C*(abs(g)-2*error)), C*(abs(g)+2*error)) for i,g in gaps.items()}
        check = depth(bounds, positions, radius)
        if check[0] > check[1]:
            minimum = 2
    return minimum, limits, times, check
