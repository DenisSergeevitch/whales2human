"""Look for actual positions fitting the angular assumptions, one anchor at a time."""

import math
import numpy as np

from sectors import degdot, norm
from signals import FS

SPEED = 1500
COS = math.cos(math.radians(5))


def clipped(sensor, readout):
    for t in set(readout.ticks):
        samples = sensor.read(t - 48, 96)
        if np.any((samples <= -1.0) | (samples >= 1 - 2**-23)):
            return True
    return False


def unit(az, el):
    a, h = np.radians([az, el])
    return np.array([np.cos(a) * np.cos(h), np.sin(a) * np.cos(h), np.sin(h)])


def local(sensor, r):
    return [sensor.angles(v) for v in r.directions]


def location(angles, delay, H):
    """Intersect nine spherical caps with the image equation at each elevation."""
    az, observed = np.array(angles).T
    ref = az[0]
    centers = ((az - ref + 180) % 360 - 180)[:, None]
    angles = np.radians(observed)[:, None]
    # Six direct caps (earlier and central B), three for the earlier return.
    alpha = np.radians(np.arange(1, 8001) / 100)
    delta = SPEED * delay
    b = (4 * H**2 - delta**2) / (2 * delta + 4 * H * np.sin(alpha))
    h = b * np.sin(alpha)
    R = b * np.cos(alpha)
    reflected = np.arctan2(2 * H - h, R)
    heights = np.vstack([alpha] * 6 + [reflected] * 3)
    ratio = (COS - np.sin(angles) * np.sin(heights)) / (np.cos(angles) * np.cos(heights))
    half = np.degrees(np.arccos(np.clip(ratio, -1.0, 1.0)))
    low = (centers - half).max(axis=0)
    high = (centers + half).min(axis=0)
    ok = (low <= high) & (ratio.max(axis=0) <= 1) & (h > 0) & (h < H) & (R > 0)
    if not ok.any():
        return None
    i = int(np.argmax(np.where(ok, high - low, -1.0)))
    bearing = ref + (low[i] + high[i]) / 2
    pos = b[i] * unit(bearing, np.degrees(alpha[i]))
    image = pos.copy()
    image[2] = 2 * H - pos[2]
    assert abs((np.linalg.norm(image) - np.linalg.norm(pos)) / SPEED - delay) < 1e-10
    for reference, level, point in zip(az, observed, [pos] * 6 + [image] * 3, strict=True):
        assert degdot(unit(reference, level), norm(point)) <= 5 + 1e-8
    return pos


def check(sensor, a, b, pairs, by_tick, delta, upper):
    """Emission time at X is recovered by subtracting distance / speed."""
    av = np.array([unit(*z) for z in local(sensor, a)])
    bv = np.array([unit(*z) for z in local(sensor, b)])
    A = 500 * norm(av.mean(axis=0))
    original_elevation = math.degrees(math.asin(A[2] / 500))
    if original_elevation <= 0:
        # Post-score alternative. Preserve the original failure separately.
        A = 500 * unit(math.degrees(math.atan2(A[1], A[0])), 0.5)
    rails = clipped(sensor, a) or clipped(sensor, b)
    valid = not rails and A[2] > 0 and min(av @ norm(A)) >= COS
    near = norm(bv.mean(axis=0)) * min(100, SPEED * delta / 4)
    result = dict(
        central_rail=int(rails),
        anchor_rails=0,
        close_wait_ms=None,
        mean_alt=round(original_elevation, 4),
        worst_angle=round(max(degdot(v, norm(A)) for v in av), 4),
    )
    if valid and near[2] > 0 and min(bv @ norm(near)) >= COS:
        # Remove only the same-source link to the earlier arrivals.
        cost = (np.linalg.norm(A - near) + np.linalg.norm(near) - 500) / SPEED
        assert delta > cost
        result["close_wait_ms"] = round(1000 * (delta - cost), 3)
    for H in (868, 900):
        examples = []
        for i, j, _, _ in pairs:
            earlier = sensor.views(i, by_tick[i])
            image = sensor.views(j, by_tick[j])
            if not (earlier.valid and image.valid):
                continue
            if clipped(sensor, earlier) or clipped(sensor, image):
                if H == 868:
                    result["anchor_rails"] += 1
                continue
            if not valid:
                continue
            B = location(
                local(sensor, b) + local(sensor, earlier) + local(sensor, image),
                (j - i) / FS,
                H,
            )
            if B is None:
                continue
            # The two B emissions are separated by the exact direct arrival gap.
            t0 = b.ticks[0] / FS
            emission_now = t0 - np.linalg.norm(B) / SPEED
            emission_old = i / FS - np.linalg.norm(B) / SPEED
            assert abs((emission_now - emission_old) - (t0 - i / FS)) < 1e-10
            needed = (np.linalg.norm(A - B) + np.linalg.norm(B) - 500) / SPEED
            examples.append(
                (float(np.linalg.norm(B[:2])), float(H - B[2]), float(needed * 1000))
            )
        result["fits" + str(H)] = len(examples)
        if examples:
            r, depth, minimum = examples[0]
            result["range" + str(H)] = round(r, 3)
            result["depth" + str(H)] = round(depth, 3)
            result["cost" + str(H)] = round(minimum, 3)
            result["spare" + str(H)] = round(minimum - upper - 20 * 1000 / 1450, 3)
    return result
