"""Recheck decisions from check.py using one fix and explicit records."""

import cmath
import math
import runpy
import sys
from pathlib import Path

RADII = {"C": 89.037, "S": 212.097, "D": 257.564, "F": 278.021}


def common(data, d, p, q, witness, ms, degree):
    # Rebuild the actual two sets of delays from all three slant distances.
    u, v, t_cost, angle_cost, rate = witness
    rays = []
    series = []
    for t, z in data:
        a = abs(complex(abs(z), 868))
        first = z - cmath.rect(p, u)
        second = z - cmath.rect(q, v)
        left = first.real, first.imag, d
        right = second.real, second.imag, d
        l1, l2 = math.hypot(*left), math.hypot(*right)
        series.append(((l1 - a - t * rate) / 1.5, (l2 - a) / 1.5))
        rays.append([(x / l1, y / l2) for x, y in zip(left, right)])
    offsets = [y - x for x, y in series]
    clock = (max(offsets) + min(offsets)) / 2
    worst_time = worst_angle = 0.0
    for (x, y), pair in zip(series, rays):
        stamp = (x + clock + y) / 2
        worst_time = max(worst_time, abs(stamp - x - clock), abs(stamp - y))
        bisector = [a + b for a, b in pair]
        for direction in zip(*pair):
            cosine = sum(a * b for a, b in zip(direction, bisector)) / math.hypot(
                *bisector
            )
            worst_angle = max(worst_angle, math.degrees(math.acos(min(1.0, cosine))))
    assert abs(worst_time - t_cost) < 1e-7 and abs(worst_angle - angle_cost) < 1e-7
    assert worst_time < ms and worst_angle < degree


def exclude(data, d, p, q, degree):
    # The horizontal component of the cross product of the rays has
    # magnitude d times the horizontal distance between B candidates.
    r = abs(data[0][1])
    sine = d * abs(p - q) / (math.hypot(d, r + p) * math.hypot(d, r + q))
    lower = math.degrees(math.asin(sine)) / 2
    assert lower > degree + 1e-8
    return lower


def main():
    read = runpy.run_path(str(Path(__file__).with_name("check.py")))["track"]
    fixes = [(t, complex(x, y)) for t, x, y in read(sys.argv[1])]
    counts = {"overlap": 0, "separate": 0}
    cases = set()
    for line in Path(sys.argv[2]).read_text().splitlines()[2:]:
        test, pair, answer, *fields = line.split()
        ms = math.inf if test == "direction" else 5 if test in ("slow", "both") else 1
        deg = (
            math.inf
            if test in ("time", "still-time")
            else 3
            if test in ("wide", "both")
            else 1
        )
        data = {
            "early": fixes[:104],
            "late": fixes[104:],
            "still-time": [fixes[0]] * 208,
        }.get(test, fixes)
        params = data, 900 if test == "deep" else 868, RADII[pair[0]], RADII[pair[1]]
        cases.add((test, pair))
        counts[answer] += 1
        if answer == "overlap":
            assert test == "drift" or float(fields[-1]) == 0
            common(*params, list(map(float, fields)), ms, deg)
        else:
            lower = exclude(*params, deg)
            if test in ("joint", "late", "deep"):
                print(test, pair, "first fix lower bound deg", f"{lower:.6f}")
    assert len(cases) == sum(counts.values()) == 66
    print("Verified", counts)


if __name__ == "__main__":
    main()
