"""T-3326. Keep lag alternatives separate and search for a static, bright mirror example."""

from functools import lru_cache

import numpy as np
import soundfile as sf
from mirror import PRIMARY, SENSORS, C
from rays import FS, HEIGHT, TIMES, correlations


def energy(audio, start, count):
    x = sf.read(audio, start=start, frames=count, always_2d=True)[0]
    en = np.zeros((3, count))
    for j, k in enumerate(PRIMARY):
        en[j, 1:] = np.convolve(np.diff(x[:, k]) ** 2, np.ones(128), mode="same")

    def scaled(t):
        m = round(t * FS) - start
        noise = np.median(np.column_stack((en[:, m - 1792 : m - 768], en[:, m + 768 : m + 1792])), axis=1)
        return en / noise[:, None]

    a, b = [round(t * FS) - start for t in TIMES]
    outer = np.column_stack((en[:, a - 2560 : a - 1536], en[:, b + 1536 : b + 2560]))
    return [scaled(t) for t in TIMES], en / np.median(outer, axis=1, keepdims=True)


def points(d, r, sign):
    """Points at distance r from H0 giving exactly these two range differences."""
    xy = (np.sum(SENSORS[1:] ** 2, axis=1) - d**2) / 2 - r * d
    xy = xy @ np.linalg.inv(SENSORS[1:, :2]).T
    z2 = r * r - np.sum(xy**2, axis=1)
    return np.column_stack((xy, sign * np.sqrt(np.maximum(0, z2)))), z2 >= 0


def degrees(cos):
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def fit(first, last, r, sign):
    a, va = points(first * C / FS, 10, 1)
    b, vb = points(last * C / FS, r, sign)
    up = b[None, :, :] - a[:, None, :]
    up /= np.linalg.norm(up, axis=2, keepdims=True)
    mid = (b[None, :, :] + a[:, None, :]) / 2
    h = (mid * up).sum(axis=2)
    heights = h[:, :, None] - up @ SENSORS.T
    valid = va[:, None] & vb[None, :] & (np.min(heights, axis=2) > 0)
    worst = np.where(valid, np.max(heights, axis=2), np.inf)
    if np.min(worst) > 5:
        return None
    ia, ib = np.where(worst <= 5)
    # Both reflections through the array plane. Keep up and forward together.
    roots = np.array([-1, 1])
    u = up[ia, ib]
    tilt = degrees((-0.3029 * u[:, 1, None] + roots * 0.215 * u[:, 2, None]) / HEIGHT)
    forward = degrees((0.215 * a[ia, 1, None] + roots * 0.3029 * a[ia, 2, None]) / (10 * HEIGHT))
    i, j = np.unravel_index(worst.argmin(), worst.shape)
    p, q = a[i], b[j]
    np.testing.assert_allclose(p + 2 * ((mid[i, j] - p) @ up[i, j]) * up[i, j], q)
    lengths = np.linalg.norm(np.stack((p, q))[:, None, :] - SENSORS[None, :, :], axis=2)
    np.testing.assert_allclose(lengths[:, 0], [10, r])
    np.testing.assert_allclose((lengths[:, 1:] - lengths[:, :1]) * FS / C, [first[i], last[j]], atol=1e-8)
    return (first[i], last[j], heights[i, j], up[i, j], np.stack((p / 10, q / r))), (ia, ib, tilt, forward)


def summarize(rows, masks, results, first, last, rank, a, b):
    for name, mask in masks.items():
        before, poses, off_axis, cone = rows.setdefault(name, [0, [], [], []])
        if not mask.any():
            continue
        rows[name][0] = before + 1
        best = [[], [], []]
        for branch, result in enumerate(results):
            if not result:
                continue
            ia, ib, tilt, forward = result[1]
            allowed = mask[ia, ib, None]
            for group, metric in zip(best, (tilt, forward, np.where(forward <= 30, tilt, np.inf))):
                z = np.where(allowed, metric, np.inf)
                if np.isfinite(z).any():
                    i, j = np.unravel_index(z.argmin(), z.shape)
                    group.append((z[i, j], rank, branch, a, b, *first[ia[i]], *last[ib[i]]))
        for column, items in zip((poses, off_axis, cone), best):
            if items:
                column.append(min(items))


def check(audio, start, waves, wide, remaining, grid):
    idx, edges = grid
    delays = np.column_stack(np.unravel_index(idx, (201, 201))) - 100

    @lru_cache(None)
    def scores(t, width):
        return np.stack([correlations(x, t - start, width).ravel()[idx] for x in waves.values()])

    def competitive(cc, margin):
        return (cc >= cc.max(axis=1, keepdims=True) - margin).any(axis=0)

    print("Both lengths at .10, separate alternatives. Samples, number of lag pairs, min margin.")
    for a, b, cap in remaining:
        x, y = [edges[competitive(np.vstack((scores(t, 256), scores(t, 512))), 0.10)] for t in (a, b)]
        lower = np.min(np.max(x[:, None, :] + y[None, :, :], axis=2)) - cap
        print(a, b, len(x) * len(y), f"{lower:+.5f}")
    strength, outer = energy(audio, start, next(iter(waves.values())).shape[1])

    @lru_cache(None)
    def bright(i, t):
        cc = scores(t, 512)
        passed = cc >= cc.max(axis=1, keepdims=True) - 0.05
        masks = np.array([1, 2, 4]) @ passed
        which = np.flatnonzero(masks)
        positions = t - start + delays[which]
        ok = np.all(strength[i][np.array([1, 2]), positions] >= 16, axis=1)
        which = which[ok]
        local = masks[which]
        outer_ok = np.all(outer[np.array([1, 2]), positions[ok]] >= 16, axis=1) & (outer[0, t - start] >= 16)
        levels = [local, local * outer_ok]
        for width in (256, 128):
            cc = scores(t, width)
            passed = cc[:, which] >= cc.max(axis=1, keepdims=True) - 0.05
            levels.append(levels[-1] & (np.array([1, 2, 4]) @ passed))
        return delays[which], levels

    pairs = []
    for a in range(wide[0] - 256, wide[0] + 257, 8):
        for b in range(wide[1] - 256, wide[1] + 257, 8):
            low = min(strength[0][0, a - start], strength[1][0, b - start])
            if low >= 16 and 0 < (b - a) * C <= 10 * FS:
                pairs.append((-low, a, b))
    print("Static wider-gate grid, H0 pairs", len(pairs))
    found = False
    rows = {}
    for rank, (_, a, b) in enumerate(sorted(pairs), 1):
        (first, ma), (last, mb) = bright(0, a), bright(1, b)
        if not len(first) or not len(last):
            continue
        results = [fit(first, last, 10 + (b - a) * C / FS, sign) for sign in (-1, 1)]
        masks = {"any": np.ones((len(first), len(last)), dtype=bool)}
        for rule, x, y in zip(("", "outer-", "256-", "128-"), ma, mb):
            filt = x[:, None] & y[None, :]
            masks[rule + "common"] = filt > 0
            masks[rule + "every"] = filt == 7
        summarize(rows, masks, results, first, last, rank, a, b)
        if results[0] is None or found:
            continue
        found = True
        prev, late, depth, up, dirs = results[0][0]
        print("First mirror at rank", rank, "samples", a, b, "gap ms", (b - a) * 1000 / FS)
        print(
            "Depths",
            *(f"{v:.5f}" for v in depth),
            "tilts",
            *(f"{np.degrees(np.arccos((-up[1] * 0.3029 + s * up[2] * 0.215) / HEIGHT)):.2f}" for s in (-1, 1)),
        )
        for i, (t, lags) in enumerate(((a, prev), (b, late))):
            cc = scores(t, 512)
            (k,) = np.flatnonzero(np.all(delays == lags, axis=1))
            level = strength[i][np.arange(3), t - start + np.r_[0, lags]]
            print(
                "lags",
                *lags,
                "dB",
                *(f"{10 * np.log10(v):.2f}" for v in level),
                "3/4/5k score/best",
                *(f"{x:.4f}/{y:.4f}" for x, y in zip(cc[:, k], cc.max(axis=1))),
            )
            off = outer[np.arange(3), t - start + np.r_[0, lags]]
            print("outer dB", *(f"{10 * np.log10(v):.2f}" for v in off))
            for width in (512, 256, 128):
                cc = scores(t, width)
                print("deficits", width, *(f"{z:.4f}" for z in cc.max(axis=1) - cc[:, k]))
        x, y, n = dirs.T
        for sign in (-1, 1):
            print("Extrapolated 2 to 3", *(f"{v:.4f}" for v in 15.6314 - 0.3877 * x - 11.8291 * y - sign * 55.2763 * n))
    if not found:
        print("No example on that grid")
    print("filters, any fit, tilt <=90, <=45, minimum, rank, same-sign flag, H0 samples and lag choices")
    for mode in ("any", "common", "every"):
        col = rows[mode][1]
        print(mode, len(col), sum(x[0] <= 90 for x in col), sum(x[0] <= 45 for x in col), end=" ")
        if col:
            angle, *example = min(col)
            print(f"{angle:.3f}", *example)
        else:
            print("none")
    print(
        "filters, before geometry, fit, least tilt, closest to forward, in 30 degrees, least tilt in cone, closest example"
    )
    for mode, (n, col, axis, cone) in rows.items():

        def value(x):
            return f"{min(x)[0]:.3f}" if x else "-"

        example = min(axis)[1:] if axis else []
        print(mode, n, len(col), value(col), value(axis), len(cone), value(cone), *example)
