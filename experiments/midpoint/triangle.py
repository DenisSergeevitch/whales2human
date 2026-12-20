"""Post-hoc spatial constraints on the only jointly matched three-station packet."""

from collections import Counter
from pathlib import Path

import assign
import blind
import numpy as np
import paired
import predict
import prepare
import tetra
import witness
from signals import HERE, verify

WINDOW = "2024-01-11--08-00-48--04-35-27_6300"


def packet(folder):
    hashes = {}
    for name in ("buoys-test", "witness"):
        lines = (HERE / (name + ".sha256")).read_text().splitlines()
        hashes.update({Path(p).name: s for s, p in map(str.split, lines)})
    limits = {
        pair: int(d)
        for tag, pair, d in map(str.split, (HERE / "witness-limits.txt").read_text().splitlines())
        if tag == WINDOW
    }
    files = {k: folder / (WINDOW + "_" + k + ".f32") for k in "BACD"}
    for p in files.values():
        verify(p, hashes[p.name])
    prim = tetra.read(files["B"], "2024-01-11", WINDOW, 0.4)
    (c,) = [v for v in next(predict.evaluate(prim))[1] if v.b.end.locator == 8053015 and v.status == "scored"]
    links = {"B": (c.b, c.a, c.target)}
    for k in "AC":
        rec = tetra.read(files[k], "2024-01-11", WINDOW, 0.4)
        paths = predict.histories(rec, predict.BUOY, Counter(), 1e-10)
        status, links[k] = paired.match(
            c, 0, paths, [h.end.time for h in paths], rec, limits["AB" if k == "A" else "BC"] / 1000
        )
        if status != "matched":
            raise ValueError("Different assignment")
    marks = {k: a.marks + b.marks + (end,) for k, (b, a, end) in links.items()}
    return files, limits, c, links["C"], marks


def examine(files, limits, c, link, marks):
    """Use the full envelopes of supported routes, not just the closest match."""
    key = tuple(m.locator for m in marks["B"])
    station_gates = {}
    for k in "AD":
        gates = {v / 100: (-np.inf, np.inf) for v in key}
        station_gates[k] = gates
        limit = limits["AB" if k == "A" else "BD"]
        model = blind.Find(blind.source(files["B"]), blind.source(files[k]), set(key), limit * 100)
        for part in (slice(4), slice(4, None)):
            ref = key[part]
            routes = [r.times for r in model.paths(ref, 0).routes]
            if k == "A":
                routes.append(tuple(m.locator for m in marks[k][part]))
            if not routes:
                continue
            width = limits["AC" if k == "A" else "CD"]
            for i, col in zip(ref, zip(*routes)):
                lo, hi = gates[i / 100]
                gates[i / 100] = max(lo, min(col) / 100 - width), min(hi, max(col) / 100 + width)
        model.clear()
    gates = {
        v / 100: (
            max(d[v / 100][0] for d in station_gates.values()),
            min(d[v / 100][1] for d in station_gates.values()),
        )
        for v in key
    }
    peaks = witness.extra_peaks(blind.source(files["C"])[0])
    ticks = np.rint(peaks * 1e5) / 100
    for e in (0.25, 1, 3):
        for mode, sign, lock in [("original", -1, True), ("negative", -1, False), ("nonnegative", 1, False)]:
            ans = assign.solve(assign.packets(c, link, lock), ticks, limits["BC"], e, sign, gates)
            if ans:
                x, y, _p, q = ans
                a, b = [int(np.flatnonzero(x == v / 100)[0]) for v in (key[3], key[8])]
                print(
                    e,
                    mode,
                    "one fit (C ticks and gap ms)",
                    round(y[a] * 100),
                    round(y[b] * 100),
                    round(q[b] - q[a], 3),
                )
            else:
                print(e, mode, "infeasible")
    tracks = assign.packets(c, link, False)
    for station, bands in station_gates.items():
        print(
            station,
            "alone, full nonnegative fit",
            assign.solve(tracks, ticks, limits["BC"], 3, 1, bands) is not None,
        )
    omissions(tracks, ticks, limits["BC"], gates)
    dense = blind.find_peaks(blind.source(files["C"])[0]) / 100
    for sign in (-1, 1):
        result = assign.solve(tracks, dense, limits["BC"], 3, sign, gates)
        print("Dense list", len(dense), "order", sign, "feasible", result is not None)


def omissions(tracks, ticks, limit, gates):
    from itertools import combinations

    optional = [t for seq, _, _ in tracks for t in seq if t not in gates]
    for k in (0, 1, 2):
        ok = []
        latest = []
        for exclude in combinations(optional, k):
            short = []
            for seq, last, lock in tracks:
                times = seq[~np.isin(seq, exclude)]
                short.append((times, list(times).index(seq[last]), lock))
            result = assign.solve(short, ticks, limit, 3, 0 if k < 2 else 1, gates)
            if result and k < 2:
                q = result[3]
                v = q[len(short[0][0]) + short[1][1]] - q[short[0][1]]
                latest.append(v)
                if v < 0:
                    continue
            if result:
                ok.append(tuple(round(x * 100) for x in exclude))
        if latest:
            print("Latest gap ms", max(latest))
        print("Omitting", k, "of", len(optional), "positive or tied", len(ok), "first", ok[:3])
        if ok:
            break


def run(folder):
    files, limits, c, link, marks = packet(folder)
    examine(files, limits, c, link, marks)
    spatial(folder, marks)


def positions(tracks, times):
    # Freeze B,A,C at their own measured arrivals and D at the B pick.
    return np.array(
        [[np.interp(t, np.arange(180), v) for v in tracks[k].T] for k, t in zip("BACD", [*times, times[0]])]
    )


def rays(p, t, c):
    """Numerical range scan on both branches, using reciprocal distance s = 500/r."""
    m = p[1:3] - p[0]
    x = c * (t[1:] - t[0])
    a = np.linalg.pinv(m) @ ((np.sum(m * m, axis=1) - x * x) / 1000)
    b = -np.linalg.pinv(m) @ x
    n = np.cross(*m)
    n /= np.linalg.norm(n)
    # u=b+as +/- n sqrt(1-|b+as|²) is the ray pointing from B to the source.
    quadratic = np.array([-a @ a, -2 * a @ b, 1 - b @ b])
    root = np.roots(quadratic)
    vertical = np.array([a[2] + p[0, 2] / 500, b[2]])
    surface = np.roots(np.convolve(vertical, vertical) - n[2] ** 2 * quadratic)
    s = np.unique(np.r_[np.linspace(0, root.real.max(), 50001), root.real, surface.real])
    rem = np.polyval(quadratic, s)
    s = s[(s >= 0) & (rem >= -1e-10) & (500 + s * min(x) > 0)]
    h = np.sqrt(np.maximum(np.polyval(quadratic, s), 0))
    s = np.r_[s, s]
    u = b + s[:, None] * a + np.r_[h, -h][:, None] * n
    z = s / 500
    valid = u[:, 2] + p[0, 2] * z <= 1e-10
    u, z = u[valid], z[valid]
    d = p[3] - p[0]
    # Rationalize the difference to avoid subtracting two large ranges.
    offset = (z * (d @ d) - 2 * (u @ d)) / (1 + np.linalg.norm(u - z[:, None] * d, axis=1))
    dirs = u[:, None, :] - z[:, None, None] * (p[:3] - p[0])
    norms = np.linalg.norm(dirs, axis=2)
    if not len(z) or not np.allclose(norms[:, 1:], 1 + z[:, None] * x, atol=1e-8, rtol=0):
        raise ValueError("Review the three-station geometry")
    return dirs / norms[:, :, None], 1000 * offset / c


def angle(u, v):
    return np.degrees(np.arccos(np.clip(np.sum(u * v, axis=-1), -1, 1)))


def angles(cases, features):
    # A common unknown rotation cancels in the angle between the two sources.
    n = np.array([3, -1, -1, -1]) / np.sqrt(12)
    for slant in (0.40, 0.50):
        scale = np.sqrt(2 / 3) * 0.40 / np.sqrt(slant**2 - 0.40**2 / 3)
        vec = features + (scale - 1) * (features @ n)[:, :, None] * n
        vec /= np.linalg.norm(vec, axis=-1, keepdims=True)
        observed = angle(vec[3], vec[8])
        ray, delay = zip(*cases)
        # Coarse minimax scan followed by a finer grid near the best two indices.
        intervals = [(0, len(v) - 1) for v in ray]
        for _ in range(3):
            i, j = [np.unique(np.linspace(lo, hi, 400, dtype=int)) for lo, hi in intervals]
            diff = abs(angle(ray[0][i, None], ray[1][None, j]) - observed).max(axis=2)
            a, b = np.unravel_index(diff.argmin(), diff.shape)
            intervals = [(ix[max(0, k - 2)], ix[min(k + 2, len(ix) - 1)]) for ix, k in ((i, a), (j, b))]
        print(
            "slant",
            slant,
            "angle B/A/C",
            np.round(observed, 3),
            "feasible max error",
            round(diff.min(), 4),
            "D delays",
            np.round([delay[0][i[a]], delay[1][j[b]]], 2),
        )


def margin(p, t, radius, side, trial, sign):
    """Conservative signed bound, across all speeds 1440–1510, for one reflection pattern."""
    c0, c1 = 1440, 1510
    error = 2 * (0.003 * (1 + 10 / c0) + radius / c0)
    p = p.copy()
    p[:, 2] *= side
    m, d = p[1:3] - p[0], p[3] - p[0]
    x = t[1:] - t[0]
    w = np.linalg.lstsq(m.T, d, rcond=None)[0]
    h = np.linalg.norm(d - w @ m)
    k = d @ d - w @ np.sum(m * m, axis=1)
    support = sign * (w @ x - trial) - (abs(w).sum() + abs(w.sum())) * error / 2 - h / c0
    extremes = np.where(sign * w > 0, np.maximum(0, abs(x) - error), abs(x) + error) ** 2
    slope = sign * (w @ extremes - trial**2)
    if support <= 0 or k <= 0:
        return False
    if sign > 0:
        return slope > 0 and trial > 0
    values = []
    for speed in (c0, c1):
        twice = np.linalg.norm(m[1]) - speed * (x[1] + error)
        if twice <= 0 or trial < -twice / (2 * speed):
            return False
        values.append(support * twice - k / speed + speed * slope)
    return min(values) > 0


def spatial(folder, marks):
    from itertools import product

    prepare.check(folder / "triangle.npz", None)
    with np.load(folder / "triangle.npz", allow_pickle=False) as f:
        loc = {k: f[k] for k in "BACD"}
    ticks = np.array([[m.locator for m in marks[k]] for k in "BAC"]).T
    times = ticks / 1e5
    pos = [positions(loc, t) for t in times]
    feat = np.array([[m.feature for m in marks[k]] for k in "BAC"]).transpose(1, 0, 2)
    gaps = (ticks[8] - ticks[3]) / 100
    print("B/A/C gaps ms", gaps)
    for pick, depth in ((3, 0), (3, 25), (10, 25), (25, 25)):
        need = (abs(gaps) - 2 * pick) * 1.39
        v = need[[2, 0]] - 2 * depth
        print(
            "pick and depth",
            pick,
            depth,
            "detours m",
            need,
            "remaining ms",
            v / 1.415,
            "separation m",
            v.mean(),
        )
    for speed in (1470, 1440, 1510):
        results = []
        for j, t in enumerate(times):
            u, dt = rays(pos[j], t, speed)
            elevation = np.degrees(np.arcsin(u[:, :, 2]))
            measured = np.degrees(np.arcsin(-2 * feat[j, :, 0] / np.sqrt(3)))
            miss = np.max(abs(elevation - measured), axis=1)
            print(
                speed,
                j,
                "D envelope, upright prediction ms, discrepancy deg",
                np.round([dt.min(), dt.max(), dt[miss.argmin()], miss.min()], 3),
            )
            if j in (3, 8):
                results.append((u, dt))
        angles(results, feat)
    for radius in (0, 2, 5, 6, 7, 8, 10):
        # Search outward in steps of 0.1 ms for bounds valid for all 16 path choices.
        tests = []
        for j, sign in ((3, 1), (8, -1)):
            lo, hi = 0, 5000
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if all(
                    margin(pos[j], times[j], radius, side, sign * mid / 10000, sign)
                    for side in product([1, -1], repeat=4)
                ):
                    lo = mid
                else:
                    hi = mid
            tests.append(lo / 10000)
        cue, target = tests
        k = 10 / 1440
        cost = 0.003 * (1 + k) + 2 * radius / 1440
        if cue <= cost or not target:
            print(radius, "no certificate")
            continue
        latest = (cost - target) / (1 + k if cost <= target else 1 - k)
        upper = gaps[0] + 1000 * (latest - (cue - cost) / (1 + k)) + 6
        print(
            "position uncertainty",
            radius,
            "m. D lower/upper",
            cue,
            -target,
            "gap upper limit",
            round(upper, 5),
            "ms",
        )
