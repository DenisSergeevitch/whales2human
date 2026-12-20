"""A second calculation of the angular limit. Pure Python, angles in degrees, times in seconds."""

from math import asinh, cos, exp, radians, sqrt

# Remeasured in bearing.py. Round down the distance and the estimated angles.
DISTANCE = 550.91
THETA4, THETA5 = 110.7173, 110.1886
LAG4, LAG5 = 0.04317, 0.04647
CUE, GAP = 0.44332, 0.10543
U, V, EPS, RADIUS = 10, 15, 0.003, 5
D = DISTANCE - 2 * (RADIUS + U * EPS)


def joint(theta, excess, early, c):
    """Keep shared receiver, motion and timing errors together. See angular-limit.md."""
    k = (1 - cos(radians(theta))) / 2
    if not early:
        margin = k * (D - c * LAG5) - excess - (c + U) * (GAP + 2 * EPS)
        return margin / (c + V if margin >= 0 else c - V)
    eta = exp(-2 * asinh(V * sqrt(k / (c * c - V * V))))
    length = sqrt((1 - eta) ** 2 + 4 * k * eta)
    assert abs(c * (1 - eta) - V * length) < 1e-9
    j = eta * k * (D - c * (LAG4 + 2 * EPS) - excess) - (U + V) * length * CUE - excess
    if j <= 2 * EPS * (U + V) * length:
        raise ValueError("This positive-gap branch does not apply")
    return j / (c + U) - 2 * EPS


def corner(early, excess):
    """Conditional angle needed for a strict contradiction on this packet."""
    target = GAP if early else 0
    lo, hi = 60, 150
    for _ in range(60):
        mid = (lo + hi) / 2
        if joint(mid, excess, early, 1510) > target:
            hi = mid
        else:
            lo = mid
    return hi


def possible(theta, excess):
    """Adversarial B4-only construction. Does not try to reproduce the B5 spatial match."""
    # Static stations. A common true secondary delay is possible on all four prior pulses.
    c = 1510
    for lag in (0.04257, 0.04356, 0.04320, 0.04317):
        assert abs(0.048 - EPS - lag) <= EPS
    r = 8000
    s = (DISTANCE - c * 0.048 - excess) / 2
    d = sqrt(r * r + s * s - 2 * r * s * cos(radians(theta)))
    received = CUE - (r + excess) / c + d / c
    emitted = CUE + GAP + 2 * EPS - s / c
    assert emitted > received
    return emitted - received


if __name__ == "__main__":
    for excess in (0, 50):
        print("Excess allowance m", excess)
        for early, angle in ((True, THETA4), (False, THETA5)):
            for theta in (60, 70, 90, angle, 150):
                trial = [joint(theta, excess, early, c) for c in range(1440, 1511)]
                assert all(v >= trial[-1] for v in trial)
            bound = joint(angle, excess, early, 1510)
            print(
                "B4 minimum observed reply gap ms" if early else "B5 minimum cue lateness ms",
                round(bound * 1000, 5),
                "critical degrees",
                round(corner(early, excess), 5),
            )
        k = (1 - cos(radians(THETA4))) / 2
        c = 1510
        g = k * (D - c * LAG4) + (c - U) * (CUE - 2 * EPS) - excess - 2 * EPS * max(0, c * k - c + U)
        print("Minimum time from B4 emission to moving-source reception ms", round(1000 * g / (c + V), 5))
        print(
            "B4-only alternative with nonnegative wait ms",
            round(1000 * possible(90 if excess else 70, excess), 5),
        )
