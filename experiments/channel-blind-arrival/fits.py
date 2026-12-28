"""Constructive three-receiver direct fits with exact integer verification."""
from itertools import product
from math import sqrt

OFFSETS = (0, -450, 450, -900, 900)
C = 1469.1


def distance2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def exact_row_fit(point_mm, stations_mm, arrivals_us, emitted_us):
    for xyz, observed in zip(stations_mm, arrivals_us):
        d2 = distance2(point_mm, xyz) * 10000 ** 2
        lag = observed - emitted_us
        if lag + 1000 < 0:
            return False
        low = 14691 * max(0, lag - 1000)
        high = 14691 * (lag + 1000)
        if not low * low <= d2 <= high * high:
            return False
    return True


def quadratic(a, b, c):
    if abs(a) < 1e-18:
        return [] if abs(b) < 1e-18 else [-c / b]
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    root = sqrt(disc)
    return sorted(((-b - root) / (2 * a), (-b + root) / (2 * a)))


def proposals(mm, arrivals, ref):
    """Yield accepted (point_mm, emitted_us), in the frozen deterministic order."""
    row_positions = [tuple(v / 1000.0 for v in xyz) for xyz in mm]
    origin = row_positions[ref]
    others = [i for i in range(3) if i != ref]
    vectors = [tuple(row_positions[i][k] - origin[k] for k in range(3)) for i in others]
    norms = [sum(v * v for v in g) for g in vectors]
    centre = [sum(p[k] for p in row_positions) / 3.0 for k in range(3)]
    seen = set()
    for adjustments in product(OFFSETS, repeat=3):
        stamps = [arrivals[i] + adjustments[i] for i in range(3)]
        delta = [(stamps[i] - stamps[ref]) * C / 10**6 for i in others]
        for depth in range(1, 2001):
            zrel = depth - origin[2]
            coeff = []
            for g, norm, d in zip(vectors, norms, delta):
                constant = (norm - d * d) / 2.0 - g[2] * zrel
                coeff.append((g[0], g[1], constant, d))
            (a, b, c, d0), (d, e, f, d1) = coeff
            det = a * e - d * b
            if abs(det) < 1e-12:
                continue
            x0 = (c * e - f * b) / det
            x1 = (-d0 * e + d1 * b) / det
            y0 = (a * f - d * c) / det
            y1 = (d * d0 - a * d1) / det
            qa = x1 * x1 + y1 * y1 - 1.0
            qb = 2.0 * (x0 * x1 + y0 * y1)
            qc = x0 * x0 + y0 * y0 + zrel * zrel
            for radius in quadratic(qa, qb, qc):
                if radius < 0 or any(radius + value < 0 for value in delta):
                    continue
                point = (origin[0] + x0 + x1 * radius,
                         origin[1] + y0 + y1 * radius, float(depth))
                if any(abs(point[k] - centre[k]) > 25000.0 for k in (0, 1)):
                    continue
                point_mm = tuple(round(v * 1000) for v in point)
                emitted = round(stamps[ref] - radius * 10**6 / C)
                key = point_mm, emitted
                if key in seen:
                    continue
                if exact_row_fit(point_mm, mm, arrivals, emitted):
                    seen.add(key)
                    yield key


def causal(fit):
    if fit is None:
        return None
    a, t, b, u = fit
    r2 = distance2(a, b)
    return tuple(lag >= 0 and (14691 * lag) ** 2 >= r2 * 10000 ** 2
                 for lag in (u - t, t - u))


def two_locations(pair):
    """Find a verified pair with the frozen separation condition."""
    ref = ("A", "C", "D").index(pair.group[3])
    first_mm, second_mm = pair.mm[:3], pair.mm[3:]
    second = proposals(second_mm, pair.arrivals[1], ref)
    seen = []
    for a, t in proposals(first_mm, pair.arrivals[0], ref):
        def valid(b, u):
            return distance2(a, b) * 10**6 > 100 * (t - u) ** 2
        for b, u in seen:
            if valid(b, u):
                fit = a, t, b, u
                assert exact_row_fit(a, first_mm, pair.arrivals[0], t)
                assert exact_row_fit(b, second_mm, pair.arrivals[1], u)
                return fit
        for b, u in second:
            seen.append((b, u))
            if valid(b, u):
                fit = a, t, b, u
                assert exact_row_fit(a, first_mm, pair.arrivals[0], t)
                assert exact_row_fit(b, second_mm, pair.arrivals[1], u)
                return fit
        if not seen:
            break
    return None
