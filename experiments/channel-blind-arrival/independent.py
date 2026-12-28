"""Verify each exclusion independently with rational cell bounds.

Adapted from T-4242 experiments/arrival-order/independent.py.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, floor, isqrt


def length(v):
    return sum(t * t for t in v)


def up(n):
    return isqrt(n - 1) + 1 if n else 0


def measurements(stations, motion, settings):
    speeds = (Q(settings.low, 10000), Q(settings.high, 10000))
    errors = [ceil(settings.position + shift + 1 + max(speeds) * (settings.pick + 1))
              for shift in motion]

    def range_of(t, i, j):
        values = [t * c + q * errors[i] - r * errors[j] for c in speeds
                  for q, r in product((-1, 1), repeat=2)]
        if settings.surface:
            values.extend((min(values) - 2 * stations[i][2], max(values) + 2 * stations[j][2]))
        return floor(min(values)), ceil(max(values))

    return range_of


def combinations_of(stations, at, others, mix):
    diffs = [tuple(u - v for u, v in zip(stations[i], stations[at])) for i in others]
    active = []
    for k in range(1, len(others) + 1 if mix else 2):
        for chosen in combinations(range(len(others)), k):
            for tail in product((-1, 1), repeat=k - 1):
                terms = list(zip(chosen, (1,) + tail))
                v = [sum(w * diffs[j][u] for j, w in terms) for u in range(3)]
                if length(v):
                    active.append((terms, length(v)))
    return list(map(length, diffs)), active


def support(at, others, row, interval, distances, rays):
    ranges = []
    radius = 0
    for other, d2 in zip(others, distances):
        l, h = interval(row[other] - row[at], other, at)
        l = max(l, -up(d2))
        h = min(h, up(d2))
        if l > h:
            return []
        radius = max(radius, Q(isqrt(d2) - h, 2))
        ranges.append((l, h))
    if not radius:
        return None
    out = []
    for j in range(32):
        low, high = j / (32 * radius), (j + 1) / (32 * radius)
        raw = []
        for (l, h), r in zip(ranges, distances):
            near = min(abs(l), abs(h)) if l * h > 0 else 0
            far = max(abs(l), abs(h))
            raw.append((low * max(0, r - far ** 2) / 2 - h, high * (r - near ** 2) / 2 - l))
        bounds = []
        for terms, r in rays:
            a = sum(raw[i][0] if sign > 0 else -raw[i][1] for i, sign in terms)
            b = sum(raw[i][1] if sign > 0 else -raw[i][0] for i, sign in terms)
            if a > up(r) or b < -up(r) or b < a:
                break
            bounds.append((max(-up(r), a), min(up(r), b)))
        else:
            out.append((low, high, bounds))
    return out


def prove(at, keep, stations, arrivals, interval, settings, mode):
    others = [i for i in keep if i != at]
    distances, rays = combinations_of(stations, at, others, settings.combinations)
    sets = [support(at, others, row, interval, distances, rays) for row in arrivals]
    if mode == "inconsistent":
        return [] in sets
    assert all(sets)
    upper = interval(arrivals[1][at] - arrivals[0][at], at, at)[1]
    assert upper >= 0
    for a, b, x in sets[0]:
        for c, d, y in sets[1]:
            worst = max(2 * upper * (v - u) + upper ** 2 * u * v
                        for u, v in product((a, b), (c, d)))
            if worst < 0:
                continue
            limit = min(worst, 2 * upper * d)
            for (p, q), (r, s), (_, length2) in zip(x, y, rays):
                if max(0, p - s, r - q) ** 2 > limit * length2:
                    break
            else:
                return False
    return True


def verify(stations, motion, arrivals, settings, keep, result, common):
    interval = measurements(stations, motion, settings)
    forward = [interval(arrivals[1][i] - arrivals[0][i], i, i) for i in keep]
    assert all(lo > 0 for lo, _ in forward) == common
    if "inconsistent" in result:
        assert all(r == "inconsistent" for r in result)
        assert any(prove(i, keep, stations, arrivals, interval, settings, "inconsistent")
                   for i in keep)
        return
    for side, status in enumerate(result):
        reverse = arrivals[::-1] if side else arrivals
        if status == "order":
            assert any(interval(reverse[1][i] - reverse[0][i], i, i)[1] < 0 for i in keep)
        elif status.startswith("direction-"):
            at = int(status.split("-")[1])
            assert prove(at, keep, stations, reverse, interval, settings, "direction")
