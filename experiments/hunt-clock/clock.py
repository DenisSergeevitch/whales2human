"""T-2729. Time medians and a conservative certificate for rank adjacency."""
import numpy as np


def half_time(a, b, dt):
    """Each linear segment from a to b lasts dt. Find the time median."""
    low, high = np.minimum(a, b), np.maximum(a, b)
    flat = low == high
    density = dt / np.where(flat, 1, high - low)
    left, right, half = low.min(), high.max(), dt.sum() / 2
    for _ in range(60):
        h = (left + right) / 2
        below = np.where(flat, dt * (h >= high), density * np.clip(h - low, 0, high - low))
        if below.sum() >= half:
            right = h
        else:
            left = h
    return right


def bounds(t, z, speed=4., tolerance=1.):
    """Strictly increasing times in seconds, depth in metres. Don't extrapolate."""
    t, z = np.asarray(t, float), np.asarray(z, float)
    if t.ndim != 1 or t.shape != z.shape or len(t) < 2 or not np.isfinite(t).all():
        raise ValueError("need paired marks over a nonzero span")
    if not np.isfinite([speed, tolerance]).all() or np.any(np.diff(t) <= 0) or speed <= 0 or tolerance < 0:
        raise ValueError("check times, speed and measurement tolerance")
    keep = np.isfinite(z)
    if not (keep[0] and keep[-1]):
        return np.nan, 0., np.inf, "endpoint"
    t, z = t[keep], z[keep]
    dt = np.diff(t)
    point = half_time(z[:-1], z[1:], dt)
    x = speed * (t - t[0])
    # Smallest speed-limited majorant of the marks. Negate for minorant.
    def roof(y):
        forward = np.maximum.accumulate(y + x) - x
        backward = np.maximum.accumulate((y - x)[::-1])[::-1] + x
        return np.maximum(forward, backward)

    low, high = roof(z) - tolerance, -roof(-z) + tolerance
    if np.any(np.maximum(0, low) > high + 1e-9):
        return point, 0., np.inf, "conflict"

    # The two cones meet at a trough (or peak). Clip depth at zero
    # after taking the median since clipping is monotone.
    def trough(y):
        floor = (y[1:] + y[:-1] - speed * dt) / 2
        a = np.concatenate([y[:-1], y[1:]])
        b = np.tile(floor, 2)
        return half_time(a, b, np.maximum(0, a - b) / speed)

    return point, max(0., trough(low) - 1e-6), -trough(-high) + 1e-6, "ok"


def rank_range(low, high, budget=25000000):
    """Enclose the mean product across all orders. Return exact-search flag."""
    low, high = np.array(low), np.array(high)
    n = len(low)
    if low.ndim != 1 or n < 2 or high.shape != low.shape or not np.all(low <= high):
        raise ValueError("need at least two valid intervals")
    before = high[:, None] < low
    pred = [sum(1 << int(i) for i in np.flatnonzero(col)) for col in before.T]
    # Integer labels = twice the centred ranks. Each adjacent edge is
    # charged once, when the second of its two ranks is assigned.
    r = [0] * (n + 2)
    least, most, nodes = np.inf, -np.inf, 0

    def visit(mask, k, total):
        nonlocal least, most, nodes
        nodes += 1
        if nodes > budget:
            raise OverflowError
        if not mask:
            least, most = min(least, total), max(most, total)
            return
        left = mask
        while left:
            bit = left & -left
            left -= bit
            i = bit.bit_length() - 1
            if not pred[i] & mask:
                r[i] = 2*k + 1 - n
                visit(mask ^ bit, k + 1, total + r[i] * (r[i-1] + r[i+1]))
                r[i] = 0

    denom = (n-1) * (n*n-1) / 3
    try:
        visit((1 << n) - 1, 0, 0)
        return least / denom, most / denom, True
    except OverflowError:
        # Forget the search. Each position lies in this rank interval.
        # Optimise each edge separately, relaxing their shared positions.
        a = 2*before.sum(0) + 1 - n
        b = n - 1 - 2*before.sum(1)
        edges = np.array([u[:-1]*v[1:] for u in (a, b) for v in (a, b)])
        # Cauchy also bounds the absolute sum by the total sum of squares.
        return (max(-n/(n-1), edges.min(0).sum() / denom),
                min(n/(n-1), edges.max(0).sum() / denom), False)
