"""Best possible saving when a single nonnegative size can use all the answers."""

import numpy as np


def gain_bound(y, h, slope, weights):
    """Minimise a continuous, piecewise quadratic loss including clipped tails."""
    def loss(a):
        return weights @ ((np.clip(h + a*slope, 0, 180) - y)**2)

    walls = np.where(slope > 0, 180-h, h)
    times = np.divide(walls, abs(slope), out=np.zeros_like(h), where=slope != 0)
    edges = np.unique(np.r_[0.0, times])
    base = best = loss(0)
    for left, right in zip(edges, edges[1:]):
        active = slope * (times > left)
        curvature = weights @ active**2
        if curvature == 0:  # Every row of this group has already hit its limit.
            continue
        vertex = (weights @ (active * (y-h))) / curvature
        best = min(best, loss(float(np.clip(vertex, left, right))))
    return 100 * (1 - best/base)


def compare_bounds(group, y, h, slope):
    # Second check from the three losses at each interval's ends and midpoint.
    breaks = {0.0}
    for x, d in zip(h, slope):
        if d:
            breaks.add((180-x)/d if d > 0 else -x/d)
    a = np.array(sorted(breaks))
    grid = np.sort(np.r_[a, (a[1:]+a[:-1])/2])
    error = (np.clip(h[:, None] + np.outer(slope, grid), 0, 180) - y[:, None])**2
    print("Maximum possible gain (%) with any shared nonnegative step, using the answers")
    for name in [*np.unique(group), "all"]:
        w = np.array([1/np.count_nonzero(group == g) for g in group])
        if name != "all":
            w[group != name] = 0
        w /= w.sum()
        bound = gain_bound(y, h, slope, w)
        curve = w @ error
        best = min(curve)
        for i in range(1, len(grid), 2):
            l, m, r = curve[i-1:i+2]
            # q(t) = m + b*t + c*t*t for -1 <= t <= 1.
            b, c = (r-l)/2, (l+r)/2-m
            if c > 0 and abs(b) < 2*c:
                best = min(best, m - b*b/(4*c))
        np.testing.assert_allclose(100*(1-best/curve[0]), bound, atol=1e-8, rtol=0)
        print(name, f"{bound:.6f}")
