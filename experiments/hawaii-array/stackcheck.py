"""No cable constraint on the rival. Signed height bounds from vertical arrival differences."""

import sys
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sixproof
from common import table
from vertical import DE, TE, radius

A = F(20)
LENGTHS = (30, 40, 50, 60, 75, 90, 120)
C = [1450, 1550]
TOP = F(6)


def outer(r0, rh, c, e, t):
    # For actual observation in the image world and fitted arrival by
    # a free rival, permit all independent errors on both sets.
    low = (rh[0] - r0[1] - 2 * e) / c - 4 * t
    high = (rh[1] - r0[0] + 2 * e) / c + 4 * t
    return min(d * low for d in C) - 2 * e, max(d * high for d in C) + 2 * e


def test(b, m, n):
    if m[0] <= 0:
        return "unresolved", None
    num_min = b - A - max(x * x for x in n) / b + m[0] ** 2 / A
    if num_min <= 0:
        return "unresolved", None
    den_max = 2 * (n[1] / b - m[0] / A)
    if den_max <= 0:
        return "impossible", None
    r_min = num_min / den_max
    z_upper = TOP + A / 2 - m[0] ** 2 / (2 * A) - r_min * m[0] / A
    return ("exclude" if z_upper < 0 else "open"), z_upper


def predicted(params, b):
    _c, _v, z0, s, R, d, Z, *_E = params
    axis = 15
    middle = z0 + s * axis
    top = middle - A
    assert 0 < top <= TOP
    image2 = R**2 + axis**2 - 2 * d * axis + 4 * middle * Z
    return [radius(image2 + 2 * h * (middle + Z) + h * h) for h in [-A, 0, b - A]]


def score(params):
    details = []
    summary = []
    for b in LENGTHS:
        cached = [predicted(q, b) for q in params]
        for cm, us in product(DE, TE):
            e, t = F(cm, 100), F(us, 10**6)
            info = {"b_m": b, "err_cm": cm, "time_us": us}
            valid, uppers = 0, []
            for j, (q, (x, y, z)) in enumerate(zip(params, cached), 1):
                m, n = outer(x, y, q[0], e, t), outer(x, z, q[0], e, t)
                status, upper = test(b, m, n)
                valid += status in ("exclude", "impossible")
                if upper is not None:
                    uppers.append((upper, j))
                details.append(
                    dict(
                        **info,
                        model=j,
                        m_min_um=floor(10**6 * m[0]),
                        n_max_um=ceil(10**6 * n[1]),
                        state=status,
                        z_max_mm="" if upper is None else ceil(upper * 1000),
                    )
                )
            worst, model = max(uppers, default=(None, ""))
            summary.append(
                dict(
                    **info,
                    n_excluded=valid,
                    n_bounded=len(uppers),
                    n_models=len(params),
                    max_model=model,
                    z_max_mm="" if worst is None else ceil(worst * 1000),
                )
            )
    return details, summary


def controls():
    n, bounded = 0, 0
    combinations = product(
        LENGTHS,
        [1, 5, 6],
        [0, 1, 6, 25, 90, 1000],
        [0, 1, 20, 200, 1000, 5000, 10**6],
        [1450, 1500, 1550],
        [(0, 0), (10, 100)],
    )
    for b, z, Z, horiz, c, (cm, us) in combinations:
        e, t = F(cm, 100), F(us, 10**6)
        r, k, g = [radius(horiz**2 + (z + h - Z) ** 2) for h in [0, A, b]]
        m, nv = outer(r, k, c, e, t), outer(r, g, c, e, t)
        status, high = test(b, m, nv)
        assert status not in ("impossible", "exclude")
        if high is not None:
            bounded += 1
            assert high >= Z
        n += 1
    print(n, "direct fixtures,", bounded, "finite upper bounds, 0 excluded")


def run(out):
    params = list(sixproof.cases(sixproof.HERE / "six-fit.tsv"))
    marks = list(sixproof.read(out / "double.tsv"))
    for q in params:
        sixproof.verify(marks, q)
    controls()
    details, summary = score(params)
    table(out, "string-detail.tsv", details)
    table(out, "string-summary.tsv", summary)
    print(*summary[0].keys())
    for r in summary:
        if r["err_cm"] == 10 and r["time_us"] == 100:
            print(*r.values())
    print("Hypothetical string responses, no new arrival measurement.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
