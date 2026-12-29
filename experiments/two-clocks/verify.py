"""Independent geometric replay and rational conservative certificates. Standard library."""

import argparse
from fractions import Fraction as F
from functools import cache
import json
import math
from pathlib import Path

SPEED = 1500
DEG = 1000


def atan_bounds(q):
    x = F(1, q)
    s = sum((-1) ** j * x ** (2 * j + 1) / (2 * j + 1) for j in range(10))
    return s, s + x**21 / 21


a, b = atan_bounds(5)
c, d = atan_bounds(239)
PI_LO, PI_HI = 16 * a - 4 * d, 16 * b - 4 * c
assert F(31415926535, 10**10) < PI_LO < PI_HI < F(31415926536, 10**10)


@cache
def sine(deg):
    """Millidegrees on [0,90]. Round the alternating polynomial outwards to parts per billion."""
    assert 0 <= deg <= 90 * DEG
    if deg == 90 * DEG:
        return F(1), F(1)
    x = PI_LO * deg / (180 * DEG)
    cadence = 10**9
    # The next term is positive. Account for the argument interval using |sin'| ≤ 1.
    first = sum((-1) ** j * x ** (2 * j + 1) / math.factorial(2 * j + 1) for j in range(10))
    last = first + x**21 / math.factorial(21) + (PI_HI - PI_LO) * deg / (180 * DEG)
    return F(math.floor(cadence * first), cadence), F(math.ceil(cadence * last), cadence)


def diff(a, b):
    return [s - t for s, t in zip(a, b, strict=True)]


def angle(a, b):
    # atan2 of cross magnitude and dot evaluates near-parallel cases without arccos.
    cross = [a[k - 2] * b[k - 1] - b[k - 2] * a[k - 1] for k in range(3)]
    return math.degrees(
        math.atan2(math.hypot(*cross), math.fsum(s * t for s, t in zip(a, b, strict=True)))
    )


def interval(a, err):
    return max(0, math.floor((a - err) * DEG) - 1), min(
        180 * DEG, math.ceil((a + err) * DEG) + 1
    )


def parallax(rays, j, line):
    axis = [1.0, 0.0, 0.0]
    opposite = [-1.0, 0.0, 0.0]
    alphas = [
        interval(angle(rays[j], axis), line),
        interval(angle(rays[2 + j], opposite), line),
    ]
    left = sum(x[0] for x in alphas)
    right = sum(x[1] for x in alphas)
    if left >= 180 * DEG:
        return [F(0)] * 2
    peak = min(90 * DEG, right, 180 * DEG - left)
    den = sine(peak)[1]
    if den <= 0:
        return [F(0)] * 2
    return [250 * sine(min(x, 180 * DEG - y))[0] / den for x, y in reversed(alphas)]


def directed(ticks, rays, j, line=15, ray=5, late=0):
    k = []
    gaps = []
    for idx in (0, 2):
        L = interval(angle(*rays[idx : idx + 2]), 2 * ray)[0]
        k.append(2 * sine(L // 2)[0] ** 2)
        gaps.append(F(ticks[idx + j] - ticks[idx + 1 - j], 16000) + F(4 + late, 1000))
    r = parallax(rays, j, line)
    budgets = [
        max(1450 * (g + F(15, 1000)), 1550 * (g + F(15, 1000))) + F(203, 10) for g in gaps
    ]
    slack = [x * y - z for x, y, z in zip(r, k, budgets, strict=True)]
    simple = min(budgets) < 0 or 250 * k[0] * k[1] > k[1] * budgets[0] + k[0] * budgets[1]
    return simple, max(slack)


def positions(G, W, margin=1.0e-7):
    a = (0.0, 0.0, 0.0)
    b = (W["length"], 0.0, 0.0)
    assert abs(math.dist(*W["stations"]) - 281) < margin
    for station, t, g in zip(W["stations"], G["main"], G["gap"], strict=True):
        t0 = math.dist(station, a) / SPEED
        t1 = math.dist(station, b) / SPEED + W["emission"]
        assert abs(t1 - t0 - g) < 1e-8
        assert abs(angle(diff(a, station), diff(b, station)) - t) < margin
    return min(math.dist(x, p) for p in (a, b) for x in W["stations"])


def verify_world(row, world):
    vec = world["state"]
    L = vec[0]
    assert 250 <= L <= 310 and all(abs(v) <= 5 + 1e-9 for v in vec[-2:])
    assert all(0 < vec[j] < 868 for j in [3, 6])
    for i, origin in enumerate([(0.0, 0.0, 0.0), (L, 0.0, 0.0)]):
        a, b = diff(vec[1:4], origin), diff(vec[4:7], origin)
        assert (
            abs((math.hypot(*b) - math.hypot(*a)) / SPEED + world["emission"] - row["gap"][i])
            < 0.004
        )
        h = math.radians(vec[7 + i])
        for j, u in enumerate((a, b)):
            # Inverse rotation of the physical ray.
            x, y, z = u
            undo = (math.cos(h) * x + math.sin(h) * y, math.cos(h) * y - math.sin(h) * x, z)
            assert angle(undo, row["rays"][2 * i + j]) < 5


def check_shared(row, report):
    w = report["world"]
    v = w["xyz"]
    assert all(0 < v[j] < 868 for j in (2, 5))
    assert report["shift"] <= 10
    for i, origin in enumerate(((0.0, 0.0, 0.0), (281.0, 0.0, 0.0))):
        a, b = diff(v[:3], origin), diff(v[3:], origin)
        assert (
            abs(w["emission"] + (math.hypot(*b) - math.hypot(*a)) / SPEED - row["gap"][i])
            < 0.004
        )
        assert min(math.hypot(*a), math.hypot(*b)) > 20
        for j, u in enumerate((a, b)):
            for k in ("rays", "second"):
                # Check departure from the held-date angular model, not only the pooled fit.
                assert angle(u, row[k][2 * i + j]) < 15
        for k in ("rays", "second"):
            sep = angle(*row[k][2 * i : 2 * i + 2])
            assert abs(angle(a, b) - sep) < 10


def main(m, r, t, z, h):
    indexed = {q["group"] + str(q["index"]): q for q in m}
    assert len(indexed) == len(m) == 158
    for key, worlds in t.items():
        for code, w in worlds.items():
            if w is None:
                continue
            positions(indexed[key], w)
            d = w["length"] / SPEED
            if code == "neither":
                assert d - abs(w["emission"]) > 0.015 + 20.3 / SPEED
            else:
                assert abs(d - (1 if code == "ab" else -1) * w["emission"]) < 0.015 + 1e-9
    assert len(z) == 8
    for index, worlds in z.items():
        for code, w in worlds.items():
            assert positions(indexed["close" + index], w) >= 10
            if code == "far":
                assert w["length"] - abs(w["emission"]) * SPEED > 20.3 + SPEED * 0.015
            else:
                ear = w.get("ear_toward", 0.0)
                assert 0 <= ear <= 20 and w["length"] > ear
                assert abs((w["length"] - ear) / SPEED - w["emission"]) <= 0.015 + 1.0e-9
    print("Exact nominal angle and interval alternatives verified for", len(z), "close cases")
    assert len(r) == len(h) == 120
    for name in ["close", "D", "E"]:
        confirmed = []
        for row, rr in zip(r, h, strict=True):
            if row["group"] != name:
                continue
            assert (rr["group"], rr["index"]) == (name, row["index"])
            origin = indexed[name + str(row["index"])]
            tick = origin["ticks"]
            assert row["gap"] == [(tick[a + 1] - tick[a]) / 16000 for a in [0, 2]]
            verify_world(row, row["example"])
            if rr.get("world"):
                check_shared(row, rr)
            for bv in (10, 15):
                pair = [directed(tick, row["rays"], j, bv) for j in (1, 0)]
                both = all(simple or margin > 0 for simple, margin in pair)
                extra = both and not all(test for test, _ in pair)
                assert extra == row["tests"][f"line{bv}"]["new"]
                assert both == row["tests"][f"line{bv}"]["both"]
            if not (extra and row["same"] and row["stable"]):
                continue
            margins = [directed(tick, row[k], j)[1] for k in ("rays", "second") for j in (1, 0)]
            if min(margins) <= 0:
                continue
            confirmed.append(row["index"])
            lower = F(15) + min(margins) * 1000 / 1570
            alt = None
            if "alt" in rr and rr["difference"] <= 5:
                val = min(directed(rr["ticks"], rr["alt"], j)[1] for j in (1, 0))
                if val > 0:
                    alt = math.floor(F(15) + val * 1000 / 1570)
            print(name, row["index"], "lower ms", math.floor(lower), "alternate lower ms", alt)
        print("Certified", name, len(confirmed), confirmed)
    print("120 physical witnesses rechecked against the original screen")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("measures", "aligned", "twins", "bounded", "second"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*(json.loads(f.read_text()) for f in vars(args).values()))
