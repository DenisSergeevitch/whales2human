"""A hypothetical seventh receiver. Exact bounds against the line-equivalent family."""

import sys
from fractions import Fraction as F
from itertools import pairwise, product
from math import ceil, floor, isqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sixproof
from common import table

SCALE = 10**12
D = (0, 2, 5, 10, 15, 20, 30)
DE = (0, 5, 10, 25, 50, 100)
TE = (50, 100, 250, 500)
RATE = F(20, 10**6)


def radius(q):
    assert q >= 0
    n = isqrt(q.numerator * SCALE**2 // q.denominator)
    u, v = F(n, SCALE), F(n + 1, SCALE)
    assert u * u <= q < v * v
    return u, v


def interval(params, d, e_cm, t_us, same_depth):
    c, _v, z0, s, R, b, Z, *_emissions = params
    a = F(15)
    z = z0 + s * a
    direct2 = R * R + a * a - 2 * b * a
    image2 = direct2 + 4 * z * Z
    first = radius(direct2 + 2 * d * (z - Z) + d**2)
    reflected = radius(image2 + 2 * d * (z + Z) + d**2)
    # The surface case is an upper bound, not a required feasible point.
    Qmax = radius(image2 + 2 * d * (z - (Z if same_depth else 0)) + d**2)[1]
    eps = F(e_cm, 100)
    time = F(t_us, 10**6)
    w1 = (reflected[0] - first[1] - 2 * eps) / c
    w2 = (Qmax - first[0] + 2 * eps) / c
    assert min(w1, w2) > 0
    return (1 - RATE) * w1 - 2 * time, (1 + RATE) * w2 + 2 * time


def grid(params):
    for same, d, e, t in product([False, True], D, DE, TE):
        bounds = [interval(row, d, e, t, same) for row in params]
        lo, i = min((z[0], j) for j, z in enumerate(bounds, 1))
        hi, k = max((z[1], j) for j, z in enumerate(bounds, 1))
        low_ns = floor(lo * 10**9)
        high_ns = ceil(hi * 10**9)
        yield {
            "Q": "equal_depth" if same else "any_below",
            "offset_m": d,
            "err_cm": e,
            "err_us": t,
            "first_model": i,
            "second_model": k,
            "W1_min_ns": low_ns,
            "W2_max_ns": high_ns,
            "gap_ns": low_ns - high_ns,
            "split": int(low_ns > high_ns),
        }


def run(out):
    measurements = list(sixproof.read(out / "double.tsv"))
    params = list(sixproof.cases(sixproof.HERE / "six-fit.tsv"))
    for q in params:
        sixproof.verify(measurements, q)
        # 0.96 m is the smallest nominal spacing. The moving phone
        # cannot generate coincident arrival locations at different
        # times for the same fixed wavefront. Verify with timing bounds.
        v = q[1]
        for index in range(3):
            times = [(h, t) for j, k, h, d, late, t in measurements if j == index and late]
            intervals = [
                (
                    h - v * (t - sixproof.T0 + sixproof.LIMIT),
                    h - v * (t - sixproof.T0 - sixproof.LIMIT),
                )
                for h, t in times
            ]
            assert all(x[1] < y[0] for x, y in pairwise(intervals))
    rows = list(grid(params))
    assert len(rows) == len(D) * len(DE) * len(TE) * 2
    table(out, "vertical.tsv", rows)
    print(*rows[0].keys())
    for r in rows:
        if r["err_us"] == 100 and r["err_cm"] == 10:
            print(*r.values())
    print("Only exact line-equivalents of seven fitted examples, no field observation.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
