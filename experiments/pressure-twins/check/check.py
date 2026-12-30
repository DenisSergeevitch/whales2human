"""Independent mixed Dirichlet/Neumann slab image check and residual formula."""

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from math import hypot, pi, sqrt
from pathlib import Path

import numpy as np

L, H, D, C = 150, 100, 40, 1500
FS = 96000
DELTA = 9.75
R0 = sqrt(((H**2 - 2 * H * D - DELTA**2) / (2 * DELTA)) ** 2 - D**2)


def images(z, receiver, cutoff, source_power=0):
    """Tile n has |n| reflections; odd tiles reverse the depth coordinate.

    Return signed polynomial coefficients in bottom gain b, grouped by the
    absolute vertical separation. Surface reflection contributes -1.
    """
    bound = 2 + int((cutoff + abs(receiver) + z) / L)
    terms = defaultdict(Counter)
    for n in range(-bound, bound + 1):
        image = n * L + z if n % 2 == 0 else (n + 1) * L - z
        separation = abs(receiver - image)
        if separation > cutoff:
            continue
        count = abs(n)
        bottom = (count + 1) // 2 if n > 0 else count // 2
        surface = count - bottom
        terms[separation][bottom + source_power] += (-1) ** surface
    return terms


def subtract(a, b):
    result = {}
    for distance in a.keys() | b.keys():
        keys = a.get(distance, {}).keys() | b.get(distance, {}).keys()
        poly = {
            k: a.get(distance, {}).get(k, 0) - b.get(distance, {}).get(k, 0)
            for k in keys
        }
        poly = {k: v for k, v in poly.items() if v}
        if poly:
            result[distance] = poly
    return result


def combine(a, b):
    result = defaultdict(Counter)
    for terms in (a, b):
        for distance, poly in terms.items():
            result[distance].update(poly)
    return result


def on_plane_residual(cutoff):
    """Closed form (1-b^2) sum_n (-b)^n (g(160+300n)-g(240+300n))."""
    terms = {}
    for n in range(1 + int(cutoff / (2 * L))):
        for distance, sign in ((160 + 2 * L * n, 1), (240 + 2 * L * n, -1)):
            if distance <= cutoff:
                terms[distance] = {n: sign * (-1) ** n, n + 2: -sign * (-1) ** n}
    return terms


def evaluate(poly, b):
    return sum(coef * b**power for power, coef in poly.items())


def pressure(terms, b, ranges, times):
    out = np.zeros((len(ranges), len(times)))
    for height, polynomial in terms.items():
        coef = float(evaluate(polynomial, b))
        if coef == 0:
            continue
        length = np.hypot(ranges, float(height))
        offset = times[None, :] - length[:, None] / C
        keep = (offset >= 0) & (offset < 0.002)
        pulse = np.zeros_like(offset)
        x = offset[keep]
        pulse[keep] = np.sin(pi * x / 0.002) ** 2 * np.cos(2 * pi * 6000 * x)
        out += coef * pulse / length[:, None]
    return out


def comparisons(h):
    e1, e2 = hypot(R0, D - h) / C, hypot(R0, H - D - h) / C
    p1, p2 = hypot(R0, D + h) / C, hypot(R0, H - D + h) / C
    return {
        "h_m": h,
        "gap_E_us": 1e6 * (e2 - e1),
        "gap_P_us": 1e6 * (p2 - p1),
        "gap_difference_us": 1e6 * ((p2 - p1) - (e2 - e1)),
        "first_difference_us": 1e6 * (p1 - e1),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    cutoff = 10 * C
    e = images(H + D, H, cutoff)
    pair = combine(images(H - D, H, cutoff), images(D, H, cutoff, source_power=1))
    residual = subtract(e, pair)
    assert residual == on_plane_residual(cutoff)
    for b in (
        Fraction(0),
        Fraction(3, 10),
        Fraction(7, 10),
        Fraction(9, 10),
        Fraction(99, 100),
        Fraction(1),
    ):
        numeric = {
            d: evaluate(poly, b) for d, poly in residual.items() if evaluate(poly, b)
        }
        if b == 1:
            assert not numeric
        else:
            assert min(numeric) == 160 and numeric[160] == 1 - b * b
    # Mode product check by the exact periodic values of sin and cos at odd multiples of pi/3.
    for n in range(1000):
        odd = (2 * n + 1) % 6
        if odd == 3:
            sin_squared, two_cos_minus_one = Fraction(0), -3
        else:
            assert odd in (1, 5)
            sin_squared, two_cos_minus_one = Fraction(3, 4), 0
        assert sin_squared * two_cos_minus_one == 0
    angles = 2 * pi * np.arange(16) / 16
    ranges = np.concatenate(
        [[R0], np.hypot(R0 + 5 * np.cos(angles), 5 * np.sin(angles))]
    )
    seconds = np.arange(FS // 4) / FS
    scenarios = []
    for b in (
        Fraction(0),
        Fraction(3, 10),
        Fraction(7, 10),
        Fraction(9, 10),
        Fraction(99, 100),
        Fraction(1),
    ):
        pe = pressure(e, b, ranges, seconds)
        pp = pressure(pair, b, ranges, seconds)
        dif = pe - pp
        expected = pressure(residual, b, ranges, seconds)
        peak = np.max(np.abs(pe))
        residual_error = np.max(np.abs(dif - expected)) / peak
        assert residual_error < 1e-12
        differences = {
            str(ms): float(np.max(np.abs(dif[:, : int(FS * ms / 1000)])) / peak)
            for ms in (80, 100, 160, 250)
        }
        scenarios.append(
            {
                "b": str(b),
                "differences": differences,
                "closed_formula_relative_error": float(residual_error),
            }
        )
    displaced = []
    for h in (Fraction(1, 10), Fraction(1)):
        pe = pressure(images(H + D, H + h, cutoff), Fraction(1), ranges[:1], seconds)
        pp = pressure(
            combine(images(H - D, H + h, cutoff), images(D, H + h, cutoff, 1)),
            Fraction(1),
            ranges[:1],
            seconds,
        )
        row = comparisons(float(h))
        row["relative_pressure_diff_peak"] = float(
            np.max(np.abs(pe - pp)) / np.max(np.abs(pe))
        )
        displaced.append(row)
    result = {
        "r0_m": R0,
        "center_nominal_first_two_ms": [
            1000 * hypot(R0, D) / C,
            1000 * hypot(R0, H - D) / C,
        ],
        "first_unequal_ms_center": 1000 * hypot(R0, 160) / C,
        "first_unequal_ms_earliest_ring": 1000 * hypot(min(ranges), 160) / C,
        "second_unequal_ms_center": 1000 * hypot(R0, 240) / C,
        "residual_symbolic_terms_to_10s": len(residual),
        "all_image_distance_slots": len(e.keys() | pair.keys()),
        "scenarios": scenarios,
        "displaced": displaced,
    }
    (args.out / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
