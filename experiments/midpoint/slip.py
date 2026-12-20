"""Four selected alternatives outside the affine delay fit. Conditional timing constructions only."""

import argparse
from itertools import pairwise, product
from math import acos, cos, degrees, dist, radians, sin, sqrt
from pathlib import Path
from statistics import median

# Seconds into January 11 file, primary, B4 locator, baseline m, smaller P angle,
# alternate companion A and B links. Times are samples at 100 kHz.
CASES = {
    "98": (9900, "B", 9891620, 636, 50.482553, (9701269, 9757869, 9832055), (9711964, 9766266, 9820047)),
    "C1": (6300, "C", 7926477, 665, 117.044877, (7797723, 7866724, 7931765), (7807397, 7862251, 7916610)),
    "C2": (
        6300,
        "C",
        14402014,
        664,
        112.139524,
        (14275686, 14340145, 14411187),
        (14224895, 14294994, 14366851),
    ),
    "383": (
        6300,
        "B",
        14717028,
        664,
        128.295193,
        (14545290, 14616601, 14691413),
        (14598924, 14647265, 14695284),
    ),
}
FILE = "2024-01-11--08-00-48--04-35-27"
FS, C = 100000, 1440


# Three Top-to-side lags per mark in samples. For each train A, B store
# the first three primary and then the three substituted companion measurements.
AXES = {
    "98": (
        ((-1, 10, -17), (-1, 10, -17), (-2, 10, -17), (-3, 22, -19), (-4, -31, -21), (-13, 12, -8)),
        ((-15, 11, -8), (-15, 11, -8), (-16, 11, -7), (12, -8, -13), (12, -30, -14), (11, -16, -5)),
    ),
    "C1": (
        ((-5, -7, -25), (-5, -7, -25), (-5, -7, -25), (8, -18, -3), (8, -18, -3), (8, -18, -4)),
        ((9, -13, 10), (9, -12, 11), (9, -13, 11), (-14, -18, 6), (-14, -18, 6), (-14, -18, 5)),
    ),
    "C2": (
        ((-5, -21, 3), (-5, -21, 3), (-6, -21, 3), (4, -20, -1), (4, -20, 0), (4, -20, 0)),
        ((-19, 6, -2), (-19, 6, -3), (-19, 6, -3), (-19, -1, -20), (-19, 0, -20), (-18, 0, -21)),
    ),
    "383": (
        ((-18, 0, -21), (-18, 0, -21), (-17, 0, -21), (-18, 6, -3), (-18, 7, -3), (-19, 7, -4)),
        ((3, -20, 0), (3, -20, 0), (3, -20, 0), (-6, -21, 4), (-6, -21, 4), (-6, -21, 4)),
    ),
}


def clocks(label):
    import json

    if label == "383":
        return (14510253, 14581520, 14656310, 14728894), (14574373, 14620674, 14669678, 14717028, 14768711)
    loc = CASES[label][2]
    r = next(
        p for p in json.loads(Path(__file__).with_name("earlier-ticks.json").read_text()) if p["B4"] == loc
    )
    return tuple(t + loc for t in r["a"]), tuple(t + loc for t in r["b"][:3] + [0, r["b"][3]])


def witness(label):
    p = clocks(label)
    _, _, _, D, theta, *q = CASES[label]
    # Pick the midpoint of the three-observation delay range.
    difference = []
    for t, z in zip(p, q):
        raw = [(end - start) * C / FS for start, end in zip(t, z)]
        difference.append((max(raw) + min(raw)) / 2)
    x, y = difference
    assert abs(x) < D and abs(y) < D
    angle = radians(theta)
    r = (D * D - x * x) / (2 * (D * cos(angle) + x))
    s = (D - y) / 2
    assert r > 0 and s > 0
    a, b = (r * cos(angle), r * sin(angle)), (s, 0)
    primary, secondary = (0, 0), (D, 0)
    em = []
    extras = []
    for t, z, pos, d in zip(p, q, (a, b), difference):
        u, w = dist(primary, pos), dist(secondary, pos)
        assert abs(w - u - d) < 1e-8
        seq = []
        for j, k in enumerate(t):
            # Use only one nonzero excess per earlier pair. All later primary paths are direct.
            residual = (z[j] - k) * C / FS - d if j < 3 else 0
            ep, eq = max(0, -residual), max(0, residual)
            extras.append(abs(residual))
            time = k / FS - (u + ep) / C
            seq.append(time)
            assert abs(time + (u + ep) / C - k / FS) < 1e-10
            if j < 3:
                assert abs(time + (w + eq) / C - z[j] / FS) < 1e-10
        assert all(v > u0 for u0, v in pairwise(seq))
        em.append(seq)
    wait = em[1][-1] - em[0][-1] - dist(a, b) / C
    assert max(extras) <= 50 and wait > 0
    second = degrees(acos((D - a[0]) / dist(secondary, a)))
    print(
        label,
        "ranges",
        round(r, 3),
        round(s, 3),
        "angles",
        theta,
        round(second, 3),
        "max excess",
        round(max(extras), 4),
        "wait ms",
        round(1000 * wait, 4),
    )


def angular_intervals(label):
    def unit(row):
        center = sum(row) / 4
        v = [x - center for x in (0, *row)]
        return [x / sqrt(sum(y * y for y in v)) for x in v]

    def angle(a, b):
        return degrees(acos(sum(x * y for x, y in zip(unit(a), unit(b)))))

    intervals = []
    for j in [0, 3]:
        a, b = AXES[label]
        angles = [angle(u, v) for u, v in product(a[j : j + 3], b[j : j + 3])]
        if j == 0:
            angles.append(CASES[label][4])
        intervals.append((max(angles) - 30, min(angles) + 30))
    return intervals


def both(label):
    # Fixed substitutions and stations, c=1440, zero pick error, H=50 throughout.
    p = clocks(label)
    _, _, _, D, _, *q = CASES[label]
    sectors = angular_intervals(label)
    print(label, "allowed P,Q", [[round(v, 3) for v in row] for row in sectors])
    if label == "98":
        assert sectors[1][0] > sectors[1][1]
        print(label, "Q intervals disjoint")
        return
    lags = [[(z[j] - t[j]) * C / FS for j in range(3)] for z, t in zip(q, p)]
    (x0, x1), (y0, y1) = [(max(v) - 50, min(v) + 50) for v in lags]
    assert -D < x0 <= x1 < D and -D < y0 <= y1 < D
    k = C * (p[1][-1] - p[0][-1]) / FS
    if label == "C1":
        # A and B on opposite sides of the baseline. Last pulses direct.
        r, s, x, y = 1500, 135, 475, 565
        assert x0 <= x <= x1 and y0 <= y <= y1
        P, Q0 = (0, 0), (D, 0)
        emitters = []
        emissions = []
        extra = []
        for t, z, R, d, side in zip(p, q, (r, s), (x, y), (1, -1)):
            xx = (D * D - 2 * R * d - d * d) / (2 * D)
            e = (xx, side * sqrt(R * R - xx * xx))
            emitters.append(e)
            assert abs(dist(e, P) - R) < 1e-8 and abs(dist(e, Q0) - R - d) < 1e-8
            times = []
            for j, value in enumerate(t):
                diff = C * (z[j] - value) / FS - d if j < 3 else 0
                ep, eq = max(-diff, 0), max(diff, 0)
                extra.append(abs(diff))
                at = value / FS - (R + ep) / C
                times.append(at)
                assert abs(at + (dist(e, P) + ep) / C - value / FS) < 1e-10
                if j < 3:
                    assert abs(at + (dist(e, Q0) + eq) / C - z[j] / FS) < 1e-10
            assert all(b > a for a, b in pairwise(times))
            emissions.append(times)
        length = dist(*emitters)
        angles = []
        for point, (lo, hi) in zip((P, Q0), sectors):
            u, v = [dist(e, point) for e in emitters]
            angle = degrees(acos((u * u + v * v - length * length) / (2 * u * v)))
            assert lo <= angle <= hi
            angles.append(round(angle, 4))
        tau = emissions[0][-1] + length / C
        assert emissions[1][-2] < tau < emissions[1][-1] and max(extra) <= 50
        b = p[1]
        issue = (b[3] + 0.75 * median(b[j + 1] - b[j] for j in range(3))) / FS + 0.05
        assert emissions[1][-1] < issue < b[4] / FS
        print(
            label,
            "emission before issue / arrival after issue ms",
            round(1000 * (issue - emissions[1][-1]), 6),
            round(1000 * (b[4] / FS - issue), 6),
        )
        print(
            label,
            "two angles",
            angles,
            "separation m",
            round(length, 4),
            "max excess",
            round(max(extra), 4),
            "wait ms",
            round((emissions[1][-1] - tau) * 1000, 6),
        )
        return
    # At Q, waiting forces w times B's range to be at most k + H + y - x.
    R = (k + 50 + y1 - x0) / (1 - cos(radians(sectors[1][0])))
    if label == "C2":
        assert R < (D + y0) / 2
        print(label, "incompatible Q range m", round(R, 3), round((D + y0) / 2, 3))
        return

    def cone(y):
        # At R or less the cosine is bounded below by a concave quadratic in y.
        return degrees(acos(min(1, (y + (D * D - y * y) / (2 * R)) / D)))

    upper = degrees(acos(x0 / D)) + max(cone(y0), cone(y1))
    assert upper < sectors[1][0]
    print(label, "Q angle at most", round(upper, 4), "required", round(sectors[1][0], 4))


def trackcheck(opener):
    import numpy as np

    intervals = {"98": (96, 98, 101), "C1": (76, 78, 81), "C2": (140, 143, 146), "383": (144, 146, 149)}
    with opener(FILE + ".hdf5") as f:
        for label, (start, _, _, base, *_) in CASES.items():
            lo, ref, hi = intervals[label]
            stations = []
            motion = []
            for name in ("B", "C"):
                tr = f["recorders/Rec-" + name + "/track"]
                x = np.column_stack([tr[k][start + lo : start + hi + 1] for k in "xyz"])
                stations.append(x[ref - lo])
                motion.append(float(np.max(np.linalg.norm(x - stations[-1], axis=1))))
            error = abs(dist(*stations) - base)
            print(label, "movement and rounding m", *[round(k, 4) for k in motion + [error]])
            assert max(motion) + error < 1


def pressure(folder, label):
    import blind
    import numpy as np
    import prior
    import tetra

    start, view, loc, _, theta, *qs = CASES[label]
    key = FILE + "_" + str(start)
    left = folder / f"{key}_{view}.f32"
    right = folder / f"{key}_{'C' if view == 'B' else 'B'}.f32"
    row = next(
        line for line in (prior.HERE / "prior-spacing.txt").read_text().splitlines() if line.split()[0] == key
    )
    bands = [tuple(map(int, s.split("="))) for s in row.split()[1:]]
    a, b = clocks(label)
    period = median(b[i + 1] - b[i] for i in range(3))
    end = (4 * b[3] + 3 * period) // 200000 * 50000
    issue = (b[3] + 0.75 * period + 5000) / FS
    rec = tetra.read(left, FILE[:10], FILE, 0.40, issue)
    rec.marks = [r for r in rec.marks if r.time <= issue - 0.05 + 1e-10]
    case = next(r for r in prior.opportunities(rec) if r.b.end.locator == loc)
    assert abs(prior.angle(case) - theta) < 1e-5
    assert tuple(m.locator for m in case.a.marks) == a and tuple(m.locator for m in case.b.marks) == b[:4]
    models = []
    for ticks, q in zip((a[:3], b[:3]), qs):
        rad = max(prior.gate(prior.ranges(bands, t)[1]) for t in ticks)
        assert ticks[0] >= rad + 428 and ticks[-1] + rad + 428 < end
        m = blind.Find(blind.source(left)[:, :end], blind.source(right)[:, :end], set(ticks), rad)
        old = m.paths(ticks, 0)
        assert old.strong
        rho, ids = [], []
        for t, k in zip(ticks, q):
            times, corr, which = m.near(t, 0)
            (j,) = np.flatnonzero(times == k)
            rho.append(float(corr[j]))
            ids.append(which[j])
        assert min(rho) >= 0.35 and median(rho) >= 0.45
        saved = AXES[label][len(models)]
        assert np.array_equal(m.rd, saved[:3]) and np.array_equal(m.cd[ids], saved[3:])
        axes = blind.direction(np.array(q) / FS, m.cd[ids])
        assert blind.valid(axes)
        _, rate, resid, fit = blind.model(m.ref / FS, np.array(q) - m.ref, 1200, 150)
        inside = any(r.times == q for r in old.routes)
        assert bool(fit) == inside
        spread = np.nanmax(np.ptp(m.cd[ids], axis=0))
        print(
            label,
            ticks[0],
            "min and median NCC",
            round(min(rho), 3),
            round(median(rho), 3),
            "rate, residual",
            round(rate / 100, 3),
            round(resid / 100, 3),
            "axis span",
            spread,
            "in original",
            inside,
        )
        models.append((old.primary, axes, inside))
        m.clear()
    assert not all(z[2] for z in models)
    assert min(abs(j - k) for j in qs[0] for k in qs[1]) > 100
    print(
        label,
        "fitted separation",
        *[
            round(blind.dsep(models[0][i], models[1][i], t), 2)
            for i, t in enumerate(((a[2] + b[2]) / (2 * FS), (qs[0][2] + qs[1][2]) / (2 * FS)))
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs="?")
    parser.add_argument("--tracks", action="store_true")
    parser.add_argument("--remote", action="store_true")
    opts = parser.parse_args()
    for label in CASES:
        witness(label)
        both(label)
        if opts.inputs:
            pressure(opts.inputs / "S09", label)
    if opts.tracks:
        from prepare import archive

        trackcheck(lambda name: archive(opts.inputs / "S09", name, opts.remote))
