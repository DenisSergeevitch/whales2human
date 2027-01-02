"""One-sided certificates with arbitrary horizontal layers. mm, microseconds, m/s."""

from dataclasses import dataclass
from itertools import product
from math import isqrt


@dataclass(frozen=True)
class Model:
    u: int = 1450
    w: int = 1500
    position: int = 2000
    pick: int = 1000
    late_us: int = 0
    earlier_us: int = 0
    horizon_us: int = 0
    ear_mm: int = 0
    surface: bool = False
    sorted_marks: bool = False
    bins: int = 32

    def __post_init__(self):
        if any(
            type(x) is not int or x < 0
            for x in (
                self.u,
                self.w,
                self.position,
                self.pick,
                self.late_us,
                self.ear_mm,
                self.horizon_us,
                self.earlier_us,
                self.bins,
            )
        ) or not (20 <= self.u <= self.w and self.bins > 0):
            raise ValueError("Invalid measurement model")


def up(a, b):
    return -((-a) // b)


def size2(x):
    return sum(q * q for q in x)


def radius(n):
    return 1 + isqrt(n - 1) if n else 0


def forms(vectors):
    result = []
    for weights in product((-1, 0, 1), repeat=len(vectors)):
        if next((j for j in weights if j), 0) != 1:
            continue
        h = tuple(sum(x * j for x, j in zip(col, weights)) for col in zip(*vectors))
        norm = size2(h)
        if norm:
            result.append((weights, norm, radius(norm)))
    return result


def project(vector2, lower, upper, j, divisor, k, denominator):
    """Projection g·x/a. The bin endpoints are 2*j/divisor and 2*(j+1)/divisor."""

    def numerator(t, fraction, z):
        return vector2 * z * denominator - fraction * t * (divisor + t * z)

    right = denominator if upper >= 0 else k
    left = k if lower >= 0 else denominator
    scale = divisor * denominator
    cap = radius(vector2)
    lo = min(numerator(upper, right, z) for z in (j, j + 1)) // scale
    hi = cap
    if 2 * lower * (j + 1) >= -divisor:
        hi = up(max(numerator(lower, left, z) for z in (j, j + 1)), scale)
    return max(lo, -cap), min(hi, cap)


def row_bins(model, norms, rays, delays):
    twice = max(isqrt(n) - hi for n, (_, hi) in zip(norms, delays))
    if twice <= 0:
        return None
    d = model.bins * twice
    cells = []
    for j in range(model.bins):
        strips = [
            project(n, lo, hi, j, d, model.u**2, model.w**2) for n, (lo, hi) in zip(norms, delays)
        ]
        if any(lo > hi for lo, hi in strips):
            continue
        bounds = []
        for weights, _, cap in rays:
            lo = hi = 0
            for z, (p, q) in zip(weights, strips):
                if z == 1:
                    lo += p
                    hi += q
                elif z == -1:
                    lo -= q
                    hi -= p
            lo, hi = max(lo, -cap), min(hi, cap)
            if lo > hi:
                break
            bounds.append((lo, hi))
        else:
            cells.append((j, bounds))
    return d, cells


def separates(model, rays, a, b, d):
    """All pairs of bins must fail. Equality is allowed."""
    dx, first = a
    dy, second = b
    u2, w2 = model.u**2, model.w**2
    for i, left in first:
        v = dx + 2 * d * i
        # Common denominator of k/(1+d*r) and 1/k.
        factor = dx + 2 * d * (i + 1)
        den = u2 * w2 * factor
        small, large = u2 * u2 * dx, w2 * w2 * factor
        first_scaled = [
            (p * (small if p >= 0 else large), q * (large if q >= 0 else small)) for p, q in left
        ]
        for j, right in second:
            gap = (j + 1) * v - i * dy
            if gap < 0:
                continue
            rhs = 4 * d * gap * den**2
            for (lo, hi), (p, q), (_, norm, _) in zip(first_scaled, right, rays):
                sep = max(0, p * den - hi, lo - q * den)
                if sep**2 * dy * v > norm * rhs:
                    break
            else:
                return False
    return True


def measurements(model, points, motion, times, keep):
    u, w = model.u, model.w
    error = [
        up(w * ((model.pick + 1) * u + 1000 * (model.position + 1 + v)), u * 1000) for v in motion
    ]
    excess = [
        up(w * (model.late_us * u + (2000 * p[2] if model.surface else 0)), u * 1000)
        for p in points
    ]
    if model.sorted_marks:
        keep = tuple(
            i
            for i in keep
            if w * abs(times[1][i] - times[0][i]) > 1000 * (2 * error[i] + excess[i])
        )
        times = tuple(tuple(op(t) for t in zip(*times)) for op in (min, max))
    return error, excess, times, keep


def bound(points, motion, times, model=Model(), keep=(0, 1, 2, 3)):
    """Return two sufficient vetoes. Neither flag implies a response."""
    if len(points) != 4 or len(motion) != 4 or len(times) != 2 or any(len(t) != 4 for t in times):
        raise ValueError("Expected two pulses and four recorders")
    if any(len(p) != 3 or p[2] < 0 for p in points) or any(e < 0 for e in motion):
        raise ValueError("Expected depths and non-negative displacements")
    if not all(type(n) is int for seq in (*points, motion, *times) for n in seq):
        raise ValueError("Use integer input units")
    if len(set(keep)) != len(keep) or not set(keep) <= set(range(4)):
        raise ValueError("Receiver selection")
    u, w = model.u, model.w
    error, excess, times, keep = measurements(model, points, motion, times, keep)
    if len(keep) < 2:
        return ("skip", "skip")
    slack = up(
        w
        * ((model.horizon_us + model.earlier_us) * u + 1000 * model.ear_mm + 20 * model.horizon_us),
        1000 * u,
    )
    why = ["open", "open"]
    for p in keep:
        for a in (0, 1):
            gap = up(w * (times[1 - a][p] - times[a][p]), 1000)
            if gap + 2 * error[p] + excess[p] + slack < 0:
                why[a] = "order"
    for p in keep:
        rest = [j for j in keep if j != p]
        g = [(points[j][0] - points[p][0], points[j][1] - points[p][1]) for j in rest]
        rays = forms(g)
        if not rays:
            continue
        z = [error[p] + error[j] + up(w * abs(points[j][2] - points[p][2]), u) for j in rest]
        rows = []
        for t in times:
            delays = []
            for j, e in zip(rest, z):
                raw = w * (t[j] - t[p])
                delays.append((raw // 1000 - e - excess[j], up(raw, 1000) + e + excess[p]))
            rows.append(row_bins(model, list(map(size2, g)), rays, delays))
        if any(q is not None and not q[1] for q in rows):
            return ("inconsistent", "inconsistent")
        if any(q is None for q in rows):
            continue
        for a in (0, 1):
            if why[a] != "open":
                continue
            gap = up(w * (times[1 - a][p] - times[a][p]), 1000)
            d = gap + 2 * error[p] + excess[p] + slack
            if separates(model, rays, rows[a], rows[1 - a], d):
                why[a] = f"layers-{p}"
    return tuple(why)


def veto(flags):
    return all(f == "order" or f.startswith("layers-") for f in flags)
