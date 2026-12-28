"""Follow-up. Keep the primary exclusions and construct actual movements."""
from bisect import bisect_left, bisect_right
from itertools import pairwise
from math import acos, asin, atan2, cos, degrees, dist, hypot, pi, radians, sin
from pathlib import Path
import runpy
from statistics import median
import sys

parent = runpy.run_path(str(Path(__file__).with_name("check.py")))
test, units, angle, ray, path = (parent[k] for k in ("test", "units", "angle", "ray", "path"))
L, C, E, V = parent["L"], parent["C"], .0005, 5.
AXIS = ray(172.3, 0)
STEP = radians(.002)


def tighten(axis, u, v, width, m, d):
    s = m-d/2
    low, high = sorted((angle(axis, u), angle(axis, v)))
    pad = width+asin(d/(2*m))
    t = min(high+pad, max(low-pad, acos(-L/s)))
    return 2*sin(atan2(L*sin(t), s+L*cos(t))/2)


def nearest(values, target):
    i = bisect_left(values, target)
    return min(values[max(0, i-1):i+1], key=lambda x: abs(x-target))


def verify(hits, radius, points, clock):
    # Proposed clock is a distance added to A. Positive residual means
    # a later mark at A and an earlier one at B, by equal amounts.
    a = tuple(-L*x for x in AXIS)
    times, angles, errors = [], [], []
    for h, p in zip(hits, points, strict=True):
        assert abs(hypot(*p)-radius) < 1e-8
        residual = h.lag-(dist(p, a)-hypot(*p)+clock)/C
        emission = h.time+residual/2-hypot(*p)/C
        times.append(emission)
        errors.extend([abs(emission+hypot(*p)/C-h.time),
                       abs(emission+(dist(p, a)+clock)/C-(h.time+h.lag))])
        angles.append(degrees(angle(h.u, tuple(x/radius for x in p))))
    speeds = [2*radius*asin(dist(p, q)/(2*radius))/(t2-t1)
              for (p, q), (t1, t2) in zip(pairwise(points), pairwise(times), strict=True)]
    assert min(speeds) >= 0 and max(speeds) <= V
    assert max(angles) <= 3 and max(errors) <= E
    return max(speeds), max(angles), 1000*max(errors)


def witness(hits, radius, horizontal=False):
    mean = list(map(sum, zip(*(h.u for h in hits))))
    if horizontal:
        mean[2] = 0.
    if not hypot(*mean):
        return
    mean = [x/hypot(*mean) for x in mean]
    centre = angle(AXIS, mean)
    transverse = [x-cos(centre)*a for x, a in zip(mean, AXIS)]
    if hypot(*transverse) < 1e-14:
        return
    v = [x/hypot(*transverse) for x in transverse]
    # Check cone membership on the actual grid. The retained indices are
    # contiguous for a cone narrower than a hemisphere on this short arc.
    idx = [i for i in range(-3000, 3001) if 0 <= centre+i*STEP <= pi]
    neg = [-path(radius, centre+i*STEP) for i in idx]
    grid = [(cos(centre+i*STEP), sin(centre+i*STEP)) for i in idx]
    bounds = []
    for h in hits:
        x, y = [sum(a*b for a, b in zip(h.u, w)) for w in (AXIS, v)]
        valid = [j for j, (a, b) in enumerate(grid) if a*x+b*y >= cos(radians(3)-1e-10)]
        if not valid:
            return
        assert valid[-1]-valid[0]+1 == len(valid)
        bounds.append((valid[0], valid[-1]+1))
    target = median(C*h.lag for h in hits)-path(radius, centre)
    for offset in [0]+[k*s/2 for k in range(1, 61) for s in (1, -1)]:
        clock = target+offset
        reach = []
        for j, (h, (lo, hi)) in enumerate(zip(hits, bounds)):
            tol = 2*C*E-1e-8
            lo = max(lo, bisect_left(neg, clock-C*h.lag-tol))
            hi = min(hi, bisect_right(neg, clock-C*h.lag+tol))
            if reach:
                budget = V*(h.time-hits[j-1].time-2*E)-1e-8
                if budget < 0:
                    break
                jump = int(budget/(radius*STEP))
                lo = max(lo, reach[-1].start-jump)
                hi = min(hi, reach[-1].stop+jump)
            if lo >= hi:
                break
            reach.append(range(lo, hi))
        else:
            chosen = []
            position = -idx[0]
            for interval in reversed(reach):
                position = nearest(interval, position)
                chosen.append(centre+idx[position]*STEP)
            points = [tuple(radius*(cos(t)*x+sin(t)*y) for x, y in zip(AXIS, v))
                      for t in reversed(chosen)]
            return verify(hits, radius, points, clock), [p[2] for p in points]


def tangent(hits):
    i = min(range(len(hits)), key=lambda j: hits[j].u[2])
    a = hits[i]
    assert a.u[2] == -sin(radians(3))
    x, y, _ = a.u
    u = (x/hypot(x, y), y/hypot(x, y), 0.)
    gaps = [angle(u, h.u)-radians(3) for h in hits]
    lag = [h.lag for h in hits]
    if max(g for j, g in enumerate(gaps) if j != i) <= 0 and C*(4*E-max(lag)+min(lag)) > 1e-6:
        return "fixed"
    excess = max(1000*sin(max(0., g)/2)-V*(abs(h.time-a.time)+2*E)/(1-V/C)
                 for h, g in zip(hits, gaps))
    return f"impossible by {excess:.6f} m" if excess > 1e-6 else "open"


def water(groups):
    below = above868 = above900 = 0
    print("height audit: file minute bin link [original minZ maxZ metres] outcome")
    for key, hits in groups.items():
        state, _ = test(hits)
        mean = list(map(sum, zip(*(h.u for h in hits))))
        if state == "fixed":
            heights = [2250.*mean[2]/hypot(*mean)]
        else:
            _, heights = witness(hits, 500.)
        above868 += max(heights) > 868
        above900 += max(heights) > 900
        if min(heights) >= 0:
            continue
        below += 1
        mean[2] = 0.
        u = tuple(x/hypot(*mean) for x in mean)
        lags = [h.lag for h in hits]
        if min(h.u[2] for h in hits) < -sin(radians(3)):
            status = "impossible"
        elif (max(angle(u, h.u) for h in hits) <= radians(3)
              and C*(4*E-max(lags)+min(lags)) > 1e-6):
            pos = tuple(2250.*x for x in u)
            clock = C*(max(lags)+min(lags))/2-path(2250., angle(u, AXIS))
            verify(hits, 2250., [pos]*len(hits), clock)
            status = "horizontal fixed"
        else:
            proof = witness(hits, 500., horizontal=True)
            status = "horizontal arc" if proof else "open"
        print(*key, f"{min(heights):.4f}", f"{max(heights):.4f}", status)
    print("below above868 above900", below, above868, above900)
    print("tangent 1506 1 2 1", tangent(groups["1506", "1", 2, 1]))


def report(groups):
    for name, radius in (("primary", 500.), ("far", 1000.), ("rotate", 500.)):
        counts = dict(fixed=0, arc=0, excluded=0, open=0)
        print(name, "A minute bin link status [speed_m_s angle_deg time_ms or i,j:gradient_excess_m]")
        for key, hits in groups.items():
            if name == "rotate":
                hits = [h._replace(lag=hits[i-1].lag) for i, h in enumerate(hits)]
            state, old = test(hits, floor=radius)
            _, bad = test(hits, floor=radius, tighten=tighten)
            proof = witness(hits, radius)
            if old:
                print(*key, "original", *(f"{i},{j}:{z:.6f}" for i, j, _, _, z in old))
            if bad:
                assert not proof and state != "fixed"
                print(*key, "excluded", *(f"{i},{j}:{z:.6f}" for i, j, _, _, z in bad))
                counts["excluded"] += 1
            elif state == "fixed":
                counts["fixed"] += 1
            elif proof:
                print(*key, "arc", *(f"{x:.6f}" for x in proof[0]))
                counts["arc"] += 1
            else:
                print(*key, "open")
                counts["open"] += 1
        print(name, counts)
    water(groups)


if __name__ == "__main__":
    report(units(Path(sys.argv[1])))
