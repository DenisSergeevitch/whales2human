"""Reconstruct the reflected and two-direct models at 80 decimal digits.

NumPy is only used for singular values. All time checks use Decimal.
"""

import csv
import json
from decimal import Decimal as D
from decimal import getcontext
from itertools import pairwise, product
from math import acos, degrees
from pathlib import Path

import numpy as np

getcontext().prec = 80
CHANS = (1, 5, 3, 4)


def vector(x):
    return tuple(D(v) for v in x)


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def scale(x, k):
    return tuple(v * k for v in x)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def norm(x):
    return dot(x, x).sqrt()


def transform(a):
    return (a[0], a[1], -a[2])


def f(x):
    return float(x)


def fmt(x, n=9):
    if isinstance(x, (tuple, list)):
        return "[" + ", ".join(fmt(v, n) for v in x) + "]"
    return format(x, f".{n}f")


def angle(a, b):
    return degrees(acos(max(-1.0, min(1.0, f(dot(a, b) / (norm(a) * norm(b)))))))


def det(m):
    a, b, c = m
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def solve3(m, b):
    # Cramer's rule, independent of LAPACK or original implementation.
    d = det(m)
    assert d != 0
    return tuple(
        det(
            [
                tuple(b[i] if j == k else x for j, x in enumerate(row))
                for i, row in enumerate(m)
            ]
        )
        / d
        for k in range(3)
    )


def loads(path):
    return json.loads(path.read_text(), parse_float=D, parse_int=D)


def tsv(path):
    with path.open(newline="") as fp:
        return list(csv.DictReader(fp, delimiter="\t"))


def dataset(exp):
    rows = [
        r
        for r in tsv(exp / "picks.tsv")
        if r["file"] == "5" and r["group"] == "412,413"
    ]
    times = {int(r["id"]): tuple(D(r[f"t{k}"]) for k in CHANS) for r in rows}
    target = {int(r["id"]): int(r["target"]) for r in rows}
    ref = times[413][0]
    local = {i: tuple((t - ref) / 72 for t in values) for i, values in times.items()}
    clusters = []
    for tag in (412, 413):
        branch = [i for i in times if target[i] == tag]
        current = []
        for i in sorted(branch, key=lambda n: times[n][2]):
            if current and times[i][2] - times[current[-1]][2] > 360:
                clusters.append(tuple(current))
                current = []
            current.append(i)
        clusters.append(tuple(current))
    choices = list(product(*clusters))
    assert len(choices) == 16 and len(choices[0]) == 17 and len(rows) == 21
    return local, target, choices


def arrivals(receivers, position, c):
    return tuple(norm(sub(position, r)) * 1000 / c for r in receivers)


def fits(times, tag, paths, fixed=None):
    output = {}
    for n, row in times.items():
        tt = paths[tag[n]]
        inference = sub(row, tt)
        width = max(inference) - min(inference)
        emission = (min(inference) + max(inference)) / 2 - D("1.5")
        if fixed and n in fixed:
            emission = fixed[n]
        residual = sub(add((emission,) * 4, tt), row)
        assert max(residual) - min(residual) == width or abs(
            max(residual) - min(residual) - width
        ) < D("1e-70")
        output[n] = (emission, width, residual)
    return output


def min_gaps(chosen, times):
    gaps = sorted(times[n] for n in chosen)
    return tuple(b - a for a, b in pairwise(gaps))


def metrics(fit, chosen, tag, shift=D(0)):
    emissions = {n: fit[n][0] + (shift if tag[n] == 412 else 0) for n in chosen}
    gaps = min_gaps(chosen, emissions)
    return (
        min(gaps),
        sum(g < D(25) for g in gaps),
        sum(g < D(50) for g in gaps),
        min(fit[n][2][k] for n in chosen for k in range(4)),
        max(fit[n][2][k] for n in chosen for k in range(4)),
        max(fit[n][1] for n in chosen),
    )


def geometry(phones):
    chords = [sub(b, a) for a, b in pairwise(phones)]
    print(
        "depths",
        fmt([p[2] for p in phones], 6),
        "chord lengths",
        fmt([norm(q) for q in chords], 6),
        "span",
        fmt(norm(sub(phones[-1], phones[0])), 6),
    )
    print(
        "tilts from vertical",
        fmt([angle(q, (D(0), D(0), D(1))) for q in chords], 6),
        "turns between chords",
        fmt([angle(a, b) for a, b in pairwise(chords)], 6),
    )


def rebuild_array(phones, source, c, times, fixed):
    """Reconstruct the original bent geometry from two measured fronts,
    fixed B range/A−B emission interval, upper depth and the three frozen
    chord lengths. Only azimuth turn signs need choosing; the provided
    geometry identifies which branch. No original optimization is used.
    """
    direct = tuple((t - fixed[413]) * c / 1000 for t in times[413])
    image = tuple((t - fixed[412]) * c / 1000 for t in times[412])
    h0 = phones[0][2]
    z = (image[0] ** 2 - direct[0] ** 2) / (4 * h0)
    depth = tuple((b * b - a * a) / (4 * z) for a, b in zip(direct, image))
    radius = tuple((r * r - (z - h) ** 2).sqrt() for r, h in zip(direct, depth))
    result = [(radius[0], D(0), h0)]
    for i in range(1, len(phones)):
        chord = norm(sub(phones[i], phones[i - 1]))
        costurn = (
            radius[i - 1] ** 2
            + radius[i] ** 2
            + (depth[i] - depth[i - 1]) ** 2
            - chord**2
        ) / (2 * radius[i] * radius[i - 1])
        sign = (
            1
            if phones[i - 1][0] * phones[i][1] - phones[i - 1][1] * phones[i][0] >= 0
            else -1
        )
        sinturn = sign * (1 - costurn * costurn).sqrt()
        x, y, _ = result[-1]
        result.append(
            (
                radius[i] * (x * costurn - y * sinturn) / radius[i - 1],
                radius[i] * (x * sinturn + y * costurn) / radius[i - 1],
                depth[i],
            )
        )
    print(
        "independently rebuilt original source depth",
        fmt(z, 12),
        "forward-coordinate residual m",
        f(max(norm(sub(a, b)) for a, b in zip(result, phones))),
        "source-depth residual m",
        f(abs(z - source[2])),
    )


def jacobian(point, phones):
    unit = [scale(sub(point, r), 1 / norm(sub(point, r))) for r in phones]
    return [sub(v, unit[0]) for v in unit[1:]]


def second_solution(phones, v):
    """Find Q such that |Q-r_i| = |v-r_i| + delta for every receiver.

    Let w solve (r_i-r0)·w = -(d_i-d0), so Q=v+delta w.
    Substitute in the first squared distance equation, divide out delta=0,
    and take delta = 2(d0-(v-r0)·w)/(w·w−1). Verify unsquared ranges later.
    """
    d = [norm(sub(v, r)) for r in phones]
    mat = [sub(r, phones[0]) for r in phones[1:]]
    w = solve3(mat, tuple(d[0] - x for x in d[1:]))
    quadratic = dot(w, w) - 1
    linear = 2 * (dot(sub(v, phones[0]), w) - d[0])
    assert quadratic != 0
    delta = -linear / quadratic
    return add(v, scale(w, delta)), delta, mat, quadratic, linear


def verify_same(name, phones, s, v, c, times, tag, choices, old):
    if name == "line":
        # Half-turn about the chord through r0. This geometry is rank
        # deficient because its sensors are collinear up to stored rounding.
        direction = sub(phones[-1], phones[0])
        u = sub(v, phones[0])
        projection = scale(direction, dot(u, direction) / dot(direction, direction))
        q = add(phones[0], sub(scale(projection, D(2)), u))
        delta = D(0)
        print("line rotation point", fmt(q), "depth", fmt(q[2]))
    else:
        q, delta, mat, quad, lin = second_solution(phones, v)
        sv = np.linalg.svd(np.array(mat, dtype=float), compute_uv=False)
        print(
            "noncoplanar rank determinant m3",
            fmt(det(mat), 6),
            "tetrahedron volume",
            fmt(abs(det(mat)) / 6, 6),
            "singular values m",
            fmt(sv.tolist(), 6),
            "condition",
            sv[0] / sv[-1],
        )
        print("quadratic coefficient, linear coefficient", fmt(quad, 12), fmt(lin, 9))
        for label, point in [("V", v), ("Q", q)]:
            j = jacobian(point, phones)
            jv = np.linalg.svd(np.array(j, dtype=float), compute_uv=False)
            print(
                "TDOA Jacobian",
                label,
                "det",
                fmt(det(j), 12),
                "singular values",
                fmt(jv.tolist(), 9),
                "condition",
                jv[0] / jv[-1],
            )
    d = tuple(norm(sub(v, r)) for r in phones)
    d2 = tuple(norm(sub(q, r)) for r in phones)
    discrepancy = sub(d2, add(d, (delta,) * 4))
    print(
        "alternative source xyz",
        fmt(q, 12),
        "range shift (m)",
        fmt(delta, 12),
        "emission shift ms",
        fmt(-delta * 1000 / c, 12),
    )
    print(
        "virtual ranges",
        fmt(d, 9),
        "direct alternate ranges",
        fmt(d2, 9),
        "max unsquared mismatch meters",
        f(max(map(abs, discrepancy))),
    )
    print(
        "relative delay max ms",
        f(max(abs((b - d2[0]) - (a - d[0])) * 1000 / c for a, b in zip(d, d2))),
    )
    if (
        q[2] <= 0
        or min(add(d, (delta,) * 4)) <= 0
        or max(map(abs, discrepancy)) > D("1e-8")
    ):
        print("not a valid submerged second root with physical ranges")
        assert name == "near" and q[2] <= 0
        return
    assert name != "near" and norm(sub(q, s)) > D("1e-6")
    shift = -delta * 1000 / c
    paths = {412: arrivals(phones, q, c), 413: arrivals(phones, s, c)}
    print("physical A–B source spacing m", fmt(norm(sub(q, s)), 9))
    print(
        "one-point image excess delay at each receiver ms",
        fmt(sub(arrivals(phones, v, c), arrivals(phones, s, c))),
    )
    print(
        "two-point A hypothetical image excess delay ms",
        fmt(sub(arrivals(phones, transform(q), c), arrivals(phones, q, c))),
    )
    print(
        "receiver-local ray angle (V versus Q), degrees",
        fmt([angle(sub(v, r), sub(q, r)) for r in phones], 6),
    )
    print(
        "water reflection point xy, all A image paths cross surface:",
        [fmt(add(v, scale(sub(r, v), -v[2] / (r[2] - v[2])))[:2], 6) for r in phones],
    )
    # Predicted arrivals are identical under one shared offset for every A
    # emission, and zero offset for B. Recompute all 84 times independently.
    maxres = D(0)
    count = 0
    new = {}
    for n, (e, w, r) in old.items():
        changed = e + (shift if tag[n] == 412 else 0)
        computed = sub(add((changed,) * 4, paths[tag[n]]), times[n])
        maxres = max(maxres, *map(abs, sub(computed, r)))
        assert all(D(-4) <= x <= D(1) for x in computed)
        new[n] = changed, w, computed
        count += len(computed)
    assert count == 84 and maxres < D("1e-6")
    print(
        "recomputed",
        count,
        "individual arrival residuals; max absolute difference ms",
        f(maxres),
    )
    q3 = tuple(x.quantize(D("0.001")) for x in q)
    print(
        "display Q at millimeter precision: max error in predicted A times (us)",
        f(max(map(abs, sub(arrivals(phones, q, c), arrivals(phones, q3, c)))) * 1000),
    )
    for label, model, offset in [("one point", old, D(0)), ("two points", new, D(0))]:
        stat = [metrics(model, x, tag, offset) for x in choices]
        assert all(D(-4) <= r[3] <= r[4] <= D(1) for r in stat)
        print(
            label,
            "all 16 choices: min global gap range ms",
            fmt([min(r[0] for r in stat), max(r[0] for r in stat)]),
            "under25 ranges",
            [min(r[1] for r in stat), max(r[1] for r in stat)],
            "under50 ranges",
            [min(r[2] for r in stat), max(r[2] for r in stat)],
            "arrival residual extrema ms",
            fmt([min(r[3] for r in stat), max(r[4] for r in stat)]),
        )
        earliest = choices[0]
        em = {n: model[n][0] for n in earliest}
        print(
            " earliest min within-A/B intervals ms",
            fmt(
                [
                    min(min_gaps([i for i in earliest if tag[i] == t], em))
                    for t in (412, 413)
                ]
            ),
            "target B emission minus A emission ms",
            fmt(em[413] - em[412]),
        )


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    exp = Path(__file__).resolve().parent
    times, tag, choices = dataset(exp)
    assert [sum(tag[n] == t for n in choices[0]) for t in (412, 413)] == [9, 8]
    print("16 selections of 17 fronts from 21 rows, each 68 arrivals")
    for name, case in loads(exp / "cases.json").items():
        c = case["c"]
        s = vector(case["xyz"])
        v = transform(s)
        phones = [vector(q) for q in case["receiver"]]
        print(
            "\nGEOMETRY",
            name,
            "B source xyz",
            fmt(s),
            "virtual A xyz",
            fmt(v),
            "speed",
            c,
        )
        geometry(phones)
        paths = {412: arrivals(phones, v, c), 413: arrivals(phones, s, c)}
        fixed = dict(zip((412, 413), case["emission_rel_B1_ms"]))
        if name != "line":
            rebuild_array(phones, s, c, times, fixed)
        result = fits(times, tag, paths, fixed)
        assert all(D(-4) <= x <= D(1) for _, _, row in result.values() for x in row)
        verify_same(name, phones, s, v, c, times, tag, choices, result)


if __name__ == "__main__":
    main()
