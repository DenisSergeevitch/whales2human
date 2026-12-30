"""Second arithmetic check of the proof constants using outward square root bounds."""

from fractions import Fraction as F
from math import isqrt


def root_interval(q):
    """Strictly outward square-root enclosure with 12 decimal places, exact."""
    scale = 10**12
    h = q * scale**2
    k = isqrt(h.numerator // h.denominator)
    lo = F(k, scale)
    hi = lo if lo * lo == q else lo + F(1, scale)
    assert lo * lo <= q <= hi * hi
    return lo, hi


def bounds():
    """Check every numerical inequality with outward rational bounds."""
    nmax = F(1500, 1450)
    p = F(9285, 10000)
    hmax = F("10.96")
    j = 2 * hmax
    depth_min = F("17.74")
    depth_max = F("20.76")
    g = F("10.02")
    lead = F("88.5")
    print(
        "motion-adjusted shallow min, deep max, earlier lead (ms,ms,scaled)",
        float((F("7.706") - 1) * (1 - F(5, 1450))),
        float((F("8.634") + 1) * (1 + F(5, 1450))),
        float(lead),
    )
    assert F(3, 2) * (F("7.706") - 1) * (1 - F(5, 1450)) > g
    assert (F("8.634") + 1) * (1 + F(5, 1450)) < F("9.67")
    assert F(3, 2) * (60 - 1) == lead
    # Max over t in [1,M] at r=255 follows Cauchy. The upper endpoint
    # bound also dominates all smaller r because t−1 >=0.
    near = nmax * root_interval(F(255) ** 2 + j * j)[1] - 255
    print("max big-slowness gap at range <=255", float(near))
    assert near < g
    jp = j * root_interval(nmax * nmax - p * p)[1]
    print("max added vertical cost at p=P", float(jp))
    assert jp < 10 < g
    coef = (1 - p * p) / (1 - nmax * p)
    # derivative numerator M p²−2p+M = M(p−1/M)²+M−1/M >0.
    assert 0 < p < 1 / nmax and nmax - 1 / nmax > 0
    assert coef < F("3.5")
    print("excess-traversal coefficient at P", float(coef))
    # Independent first pointwise bound. Ratio q1/qP monotone in n².
    ratio = p * root_interval((nmax * nmax - 1) / (nmax * nmax - p * p))[1]
    assert ratio < F(".54")
    print("max P*q1/qP", float(ratio))
    # Independently enclose the second bound with 64 exact intervals and
    # outward sqrt arithmetic, not the original sixteen squared checks.
    for n_intervals in (16, 64):
        margins = []
        for i in range(n_intervals):
            a = 1 + (nmax - 1) * F(i, n_intervals)
            b = 1 + (nmax - 1) * F(i + 1, n_intervals)
            qpa = root_interval(a * a - p * p)[0]
            q1b = root_interval(b * b - 1)[1]
            assert qpa > 0 and q1b > 0
            margin = F(".54") / q1b + F("5.2") - F("3.5") * p / qpa
            assert margin > 0
            margins.append(margin)
        print(
            "min conservative pointwise slack over", n_intervals, "intervals", float(min(margins))
        )
    limit = j * F("5.2") / (1 - F(".54"))
    print("contradictory upper r", float(limit))
    assert limit < 248 < 255
    vertical = root_interval(1 - p * p)[0]
    cost = max(n * n / root_interval(n * n - p * p)[0] for n in (F(1), nmax))
    # Cost max at endpoint because n²/q has only interior minimum.
    assert vertical > F(".371") and cost < F("2.7")
    print("uniform q lower, W density upper", float(vertical), float(cost))
    min_source = (lead + g) / F("2.7") - hmax
    removed = F("2.7") * (hmax + depth_max)
    assert min_source > depth_max and removed < lead + g
    required = (g + 2 * (depth_min - hmax) * F(".371")) / F("1.5")
    allowed = (F("8.634") + 1) * (1 + F(5, 1450))
    print(
        "min z, max removed cost, deep required and allowed ms",
        float(min_source),
        float(removed),
        float(required),
        float(allowed),
    )
    assert required > F("10.03") > F("9.67") > allowed
    print("strict gap margin ms", float(required - allowed))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    bounds()
