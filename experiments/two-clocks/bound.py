"""Necessary conditions for either source to hear a specified pulse by a deadline."""

from itertools import product
import math

C0, C1 = 1450, 1550


def required_span(gaps, separations, h=0.015, error=0.002, angle=5, ear=20, speed=20, late=0):
    """Maximum possible baseline from the triangle test. Infinity gives no decision."""
    assert len(gaps) == len(separations) == 2
    assert min(h, error, angle, ear, speed, late) >= 0 and speed < C0
    ceilings = []
    for gap, theta in zip(gaps, separations, strict=True):
        assert math.isfinite(gap) and 0 <= theta <= 180
        duration = gap + 2 * error + h + late
        budget = max(C0 * duration, C1 * duration) + ear + speed * h
        if budget < -1.0e-9:
            return -math.inf
        low = max(0, theta - 2 * angle)
        k = 2 * math.sin(math.radians(low) / 2) ** 2
        ceilings.append(math.inf if k == 0 else max(0, budget) / k)
    return sum(ceilings)


def decisions(gaps, angles, baseline=250, **options):
    assert baseline > 0
    result = []
    for sign in (1, -1):
        span = required_span([sign * x for x in gaps], angles, **options)
        result.append("time" if span < 0 else "angle" if span < baseline - 1.0e-6 else "open")
    return tuple(result)


def example(gaps, angles):
    """Find two points on cones subtending AB, allowing unknown independent frame rotations.

    Distances in m. A at the origin, B at (length,0,0). d is c times the emission gap.
    This constructs only a witness to the reduced observation model, not a localization.
    """
    gap = [g * 1500 for g in gaps]
    # Try actual measured angles first, then symmetric perturbations within both caps.
    for changes in ((0, 0), *product((-9, 0, 9), repeat=2)):
        theta = [math.radians(t + x) for t, x in zip(angles, changes, strict=True)]
        if not all(0 < t < math.pi for t in theta):
            continue
        for j in (0, 1, -1, 2, -2, 3, -3, 4, -4, 6, -6, 8, -8):
            d = sum(gap) / 2 + 50 * j
            a = [d - g for g in gap]
            low = max(map(abs, a)) + 0.0001
            for n in range(310):
                length = low + 0.1 * 1.04**n
                geometry = []
                for diff, t in zip(a, theta, strict=True):
                    pq = (length**2 - diff**2) / (4 * math.sin(t / 2) ** 2)
                    total = math.sqrt(diff * diff + 4 * pq)
                    axial = (length * length + diff * total) / (2 * length)
                    transverse = pq * math.sin(t) / length
                    geometry.append((axial, transverse))
                (x, r), (y, s) = geometry
                lower = max(250.01, math.hypot(x - y, r - s))
                upper = min(309.99, math.hypot(x - y, r + s))
                if upper < lower or min(r, s) < 1.0e-8:
                    continue
                D = (lower + upper) / 2
                co = ((x - y) ** 2 + r * r + s * s - D**2) / (2 * r * s)
                if abs(co) > 1:
                    continue
                rx = [(x, r, 0.0), (y, s * co, s * math.sqrt(1 - co * co))]
                witness = dict(length=length, emission=d / 1500, stations=rx)
                check_example(gaps, angles, witness)
                return witness


def check_example(gaps, angles, w):
    ab = w["length"]
    assert ab > 0 and 250 <= math.dist(*w["stations"]) <= 310
    for obs, theta, xyz in zip(gaps, angles, w["stations"], strict=True):
        p = math.dist((0.0, 0.0, 0.0), xyz)
        q = math.dist((ab, 0.0, 0.0), xyz)
        assert min(p, q) > 0
        assert abs(w["emission"] + (q - p) / 1500 - obs) < 1.0e-8
        v = [-x for x in xyz]
        u = [ab - xyz[0], -xyz[1], -xyz[2]]
        cos = sum(x * y for x, y in zip(v, u, strict=True)) / (p * q)
        sep = math.degrees(math.acos(min(1, max(-1, cos))))
        assert abs(sep - theta) < 9.99


SETTINGS = {
    "primary": {},
    "reply": dict(h=0),
    "point": dict(ear=0, speed=0),
    "short": dict(baseline=89),
    "long": dict(baseline=273),
    "one_ms": dict(error=0.001),
    "five_ms": dict(error=0.005),
    "angle3": dict(angle=3),
    "angle10": dict(angle=10),
    "h50": dict(h=0.05),
    "late25": dict(late=0.025),
    "stress": dict(h=0.05, angle=10, error=0.005, late=0.025),
}
