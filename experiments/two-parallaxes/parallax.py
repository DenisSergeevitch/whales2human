"""An additional certificate that keeps both horizontal parallaxes.

It uses no relative time between stations, and no elevation on the two B rays.
Lengths x,y,a,b,U are normalized by the actual horizontal station separation.
"""

import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import load_picks, sine, cosine
from certificate import M, GAPS, NEAR, margin, down, long_gap, PRIMARY

# Coarse lower bounds on beta, gamma, phi and upper bounds on psi, A elevation.
# Angles in millidegrees. The horizontal yaw budget cancels from phi and psi.
HULL = {9: (96700, 40000, 61900, 94000, 13200), 18: (103500, 40300, 53200, 74900, 12200)}
# Lower bounds on y=R/d and K=m² k, upper on v, auxiliary s, all /100.
SCALARS = {9: (93, 46, 54, 29), 18: (109, 35, 37, 30)}
L = F(41, 100)


def collect(readings, case, tag=None, width=6000, line=10000, tilt=5000):
    """All pairings, plus convex hulls of signed bearings. No common validation assumed."""
    short = NEAR[case]
    long = 1089 - short

    def group(d, w):
        ray = readings[case, d, w]
        return list(ray.values()) if tag is None else [ray[tag]]

    def limits(xs):
        return min(r.beta for r in xs) - 1, max(r.beta for r in xs) + 2

    ca, cb, fa, fb = [group(d, w) for d in (short, long) for w in "AB"]
    # The input azimuth cells are strictly within (0,180) in the common frame.
    # All signed lobes keep their side of the baseline even after errors.
    spread = line + width
    (a, A), (b, B), (f, F_), (g, G) = map(limits, (ca, cb, fa, fb))
    assert all(lo > spread and hi + spread < 180000 for lo, hi in ((a, A), (b, B), (f, F_), (g, G)))
    # Only the two *sums* must exceed 90 deg, so both source parallaxes
    # are acute. In the wider controls beta itself can straddle 90 deg.
    assert min(a + f, b + g) - 2 * spread > 90000 and G + spread <= 90000
    assert f - G > 2 * width
    b0, g0 = b - spread, g - spread
    phi = b - A - 2 * width
    psi = F_ - g + 2 * width
    elevation = max(r.height for r in ca) + 2 + tilt
    assert 0 < phi < psi < 180000 and b0 + g0 < 180000 and 0 < psi - phi < 90000
    return b0, g0, phi, psi, elevation


def constants(angles):
    beta, gamma, phi, psi, h = angles
    assert 0 < beta and 0 < gamma <= 90000 and 90000 < beta + gamma < 180000
    assert 0 <= psi - phi <= 90000 and 0 < phi <= 180000 and 0 < h < 90000
    q = sine(gamma).lo
    r = q / sine(beta + gamma).hi
    v = sine(psi - phi).hi
    K = M * M * (1 - cosine(phi).hi)
    C = 1 / (M * cosine(h).lo)
    return r, K, v, q, C


def prove(r, K, v, q, C, m, target, s):
    """The four nonnegative slacks correspond to Blake.finite."""
    assert all(isinstance(x, F) for x in (r, K, v, q, C, m, target, s))
    assert min(r, K, v, q, C, m, target) > 0 and s >= 0
    slacks = (
        target * m - s,
        K - s * v,
        2 * target * m * r - 2 * s * r - target * target,
        (K - s * v) * r + s * q - target * C,
    )
    if min(slacks) < 0:
        raise ValueError("Candidate is not certified")
    return slacks


def coarse(readings, case, verbose=False):
    vals = collect(readings, case)
    base = HULL[case]
    assert all(a >= b for a, b in zip(vals[:3], base[:3], strict=True))
    assert all(a <= b for a, b in zip(vals[3:], base[3:], strict=True))
    r, K, v, s = [F(i, 100) for i in SCALARS[case]]
    q, C, m = F(64, 100), F(11, 10), F(935, 1000)
    r1, k1, v1, q1, c1 = constants(base)
    assert r <= r1 and K <= k1 and v >= v1 and q <= q1 and C >= c1 and m <= M
    slacks = prove(r, K, v, q, C, m, L, s)
    forward = margin(250 * L, min(GAPS[case].values()) + 64)
    reverse = long_gap(case)
    assert forward > 15 and reverse > 15
    if verbose:
        print(case, "all intervals beta gamma phi psi h (mdeg)", *vals)
        print("  coarse", *base, "slacks", *slacks)
        print(
            "  at least",
            250 * L,
            "m; worst ms",
            forward,
            reverse,
            down(forward, 6),
            down(reverse, 6),
        )
    return forward, reverse


def best_grid(vals):
    return certified(*constants(vals))


def certified(r, K, v, q, C):
    # A grid is used only to propose an exact sufficient bound. No inference from a miss.

    def passes(n):
        target = F(n, 10**6)
        s = target * M - target * target / (2 * r) if q > v * r else F(0)
        return s >= 0 and K >= s * v and (K - s * v) * r + s * q >= target * C

    lo, hi = 0, 1000000
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    target = F(lo, 10**6)
    s = target * M - target * target / (2 * r) if q > v * r else F(0)
    prove(r, K, v, q, C, M, target, s)
    return target


def matched(readings, case):
    """Use identical four angular intervals, timing extremes and reverse guard twice."""
    station = NEAR[case]
    other = 1089 - station
    angles = collect(readings, case)
    beta, gamma, _, _, _ = angles
    r, K, v, q, C = constants(angles)
    independent = K * r / C
    prove(r, K, v, q, C, M, independent, F(0))
    coupled = best_grid(angles)

    # At Q the sine numerator is sin(beta), with beta obtuse throughout.
    # Its minimum occurs at the largest admissible beta. The common heading
    # drops out of the lower bound on separation at Q as it does at P.
    upper = max(ray.beta for ray in readings[case, station, "B"].values()) + 2 + 16000
    a = readings[case, other, "A"].values()
    b = readings[case, other, "B"].values()
    separation = min(x.beta for x in a) - 1 - (max(x.beta for x in b) + 2) - 12000
    elevation = max(x.height for x in a) + 2 + 5000
    assert 90000 < beta <= upper < 180000 and 0 < separation < 180000 and elevation < 90000
    opposite = sine(upper).lo / sine(beta + gamma).hi
    alternative = M**3 * (1 - cosine(separation).hi) * cosine(elevation).lo * opposite
    far = margin(250 * alternative, GAPS[case][other] + 64)
    reverse = long_gap(case)

    def score(bound):
        at_p = margin(250 * bound, GAPS[case][station] + 64)
        return min(max(at_p, far), reverse)

    return score(independent), score(coupled), far, reverse


def details(readings, case):
    without, with_both, far, reverse = matched(readings, case)
    print(
        "  same inputs, uncoupled / coupled / Q-only signed score / reverse",
        *(down(value, 6) for value in (without, with_both, far, reverse)),
    )
    for tag in (*PRIMARY, None):
        d = NEAR[case]
        shift = (
            64
            if tag is None
            else readings[case, d, "B"][tag].shift - readings[case, d, "A"][tag].shift
        )
        ticks = GAPS[case][d] + shift
        length = best_grid(collect(readings, case, tag))
        forward = margin(250 * length, ticks)
        threshold = 25 + (forward - 15) * F(147, 145)
        print(
            " ",
            tag or "all",
            "l",
            down(length, 6),
            "AB",
            down(forward, 6),
            "reverse >=",
            down(long_gap(case), 6),
            "Dcrit",
            down(threshold, 6),
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("lags.csv")
    data = load_picks(path)
    for index in GAPS:
        coarse(data, index, verbose=True)
        details(data, index)
