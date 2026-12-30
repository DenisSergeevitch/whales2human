"""Direct pressure replay in three ideal layers. All sources are synthetic."""

import math
from collections import defaultdict
from fractions import Fraction

import numpy as np

FS = 96000
DURATION = 0.002
C = 1500
GAP = 0.0065
H = 100


def range_for(d1, d2):
    delta = C * GAP
    return math.sqrt(((d2**2 - d1**2 - delta**2) / (2 * delta)) ** 2 - d1**2)


def ring(r):
    phi = np.arange(16) * np.pi / 8
    return np.r_[r, np.hypot(r + 5 * np.cos(phi), 5 * np.sin(phi))]


def families(sources, top=-1, bottom=None, length=None, maxsep=16000):
    """Actual source, then reflect across alternating boundaries in both orders."""
    for z, amplitude in sources:
        yield z, amplitude
        if bottom is None:
            yield -z, amplitude * top
            continue
        assert 0 < z < length
        for direction in (0, 1):
            depth = z
            power = amplitude
            boundary = direction
            while abs(depth) < maxsep + 2 * length:
                depth = 2 * length * boundary - depth
                power *= bottom if boundary else top
                yield depth, power
                boundary = 1 - boundary


def taps(images, z=H, maxsep=15000):
    result = defaultdict(int)
    for position, gain in images:
        sep = abs(position - z)
        if sep <= maxsep:
            result[sep] += gain
    return {d: v for d, v in sorted(result.items()) if v}


def sample(time):
    v = np.zeros(time.shape)
    on = (time >= 0) & (time <= DURATION)
    u = time[on]
    v[on] = np.sin(np.pi * u / DURATION) ** 2 * np.cos(2 * np.pi * 6000 * u)
    return v


def render(r, z, images, stop=0.25):
    """Sum source terms individually without first combining coincident taps."""
    result = np.zeros((len(r), round(stop * FS)))
    for depth, gain in images:
        if not gain or abs(depth - z) > stop * C:
            continue
        ranges = np.hypot(r, depth - z)
        for i, distance in enumerate(ranges):
            start = distance / C
            lo = int(np.floor(start * FS))
            hi = min(result.shape[1], int(np.ceil((start + DURATION) * FS)) + 1)
            if hi > lo:
                result[i, lo:hi] += (
                    float(gain) * sample(np.arange(lo, hi) / FS - start) / distance
                )
    return result


def relative(one, two, stops):
    scale = np.max(abs(one))
    return [
        np.max(abs((one - two)[:, : int(stop * 0.001 * FS)])) / scale for stop in stops
    ]


def contrasts(r, z1, z2, h):
    delta = [(math.hypot(r, q + h) - math.hypot(r, q - h)) / C for q in (z1, z2)]
    return np.array([delta[0], delta[1] - delta[0]])


def threshold(r, z1, z2, i, rate):
    def disjoint(h):
        return contrasts(r, z1, z2, h)[i] * rate > 4

    lo, hi = 0.0, 5.0
    assert not disjoint(lo) and disjoint(hi)
    for _ in range(60):
        mid = (lo + hi) / 2
        if disjoint(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def surface():
    d = 6.5
    p, q = H - d, H + d
    radius = range_for(p, q)
    a = C * GAP / 2
    assert abs(radius - math.sqrt((H * H - a * a) * (d * d - a * a)) / a) < 1e-10
    rs = ring(radius)
    e = [(d, 1)]
    pair = [(2 * H - d, 1), (2 * H + d, -1)]
    direct, second, extra = [np.hypot(rs, u) / C for u in (p, q, 3 * H - d)]
    assert np.min(second - direct) > DURATION
    assert abs(second[0] - direct[0] - GAP) < 1e-9
    assert max(second) + DURATION < 0.160 < min(extra)
    print("Surface only. r0 (m), center gap (ms), last end, first mismatch onset (ms)")
    print(
        f"{radius:.10f}",
        *(
            f"{v * 1000:.10f}"
            for v in (second[0] - direct[0], max(second) + DURATION, min(extra))
        ),
    )
    one, two = [render(rs, H, families(s)) for s in (e, pair)]
    errors = relative(one, two, [160, 250])
    assert errors[0] < 1e-9 and errors[1] > 0.01
    print(
        "Peak discrepancy / single peak, 160 & 250 ms", *(f"{v:.12g}" for v in errors)
    )
    print("h_m first_us gap_us first_16k gap_16k first_256k gap_256k")
    for h in (0, 0.01, 0.05, 0.1, 0.5, 1, 2, 5):
        val = contrasts(radius, p, q, h)
        print(
            h,
            *(
                f"{v:.8f}"
                for v in np.concatenate([val * f for f in (1e6, 16e3, 256e3)])
            ),
        )
    print("strict cutoff in m: rate, first, gap")
    for rate in [16000, 256000]:
        print(rate, *(f"{threshold(radius, p, q, i, rate):.12f}" for i in [0, 1]))
    soft = [taps(families(s, bottom=-1, length=3 * H)) for s in (e, pair)]
    assert soft[0] == soft[1]
    print(
        "Two pressure-release boundaries. Exact signed paths through 15 km",
        len(soft[0]),
    )
    return one, two


def rigid():
    d = 40
    length = 150
    r = range_for(d, H - d)
    rs = ring(r)
    direct, echo = [np.hypot(rs, u) / C for u in (d, H - d)]
    assert abs(echo[0] - direct[0] - GAP) < 1e-9 and np.min(echo - direct) > DURATION
    print(
        "Rigid guide. Center range(m), first two arrivals, latest desired end across sensors (ms)"
    )
    print(
        f"{r:.10f}",
        *(f"{v * 1000:.10f}" for v in [direct[0], echo[0], max(echo) + DURATION]),
    )
    print("b  first_break_m  earliest_ms  maxdiff/peak_80ms  100ms  160ms  250ms")
    for gain in ["0", "0.3", "0.7", "0.9", "0.99", "1"]:
        b = Fraction(gain)
        emit = [(H + d, 1)]
        duo = [(H - d, 1), (d, b)]
        sets = [list(families(s, bottom=b, length=length)) for s in (emit, duo)]
        one, two = [render(rs, H, images) for images in sets]
        errors = relative(one, two, [80, 100, 160, 250])
        v, w = [taps(images) for images in sets]
        first = next(
            (x for x in sorted(v.keys() | w.keys()) if v.get(x, 0) != w.get(x, 0)), None
        )
        if b == 1:
            assert first is None and errors[-1] < 1e-9
            onset = "-"
        else:
            assert first == 160 and v.get(first, 0) - w.get(first, 0) == 1 - b * b
            onset = f"{1000 * math.hypot(min(rs), first) / C:.8f}"
            assert max(errors[:2]) < 1e-9 < errors[-1]
        print(gain, first, onset, *(f"{v:.10g}" for v in errors))
    print("b=1. Exact signed paths through 15 km", len(v))
    print(
        "array depth shift, center E-P first and gap contrasts us, array and center relative errors at 250 ms, first unequal vertical separation"
    )
    for h in [0, 0.10, 1.0]:
        e, p = [np.hypot(r, np.array([d, H - d]) + sgn * h) / C for sgn in [-1, 1]]
        one, two = [render(rs, H + h, imgs) for imgs in sets]
        v, w = [taps(imgs, H + h, 375) for imgs in sets]
        mismatch = next(
            (x for x in sorted(v.keys() | w.keys()) if v.get(x, 0) != w.get(x, 0)), None
        )
        print(
            h,
            f"{1e6 * (e[0] - p[0]):.8f}",
            f"{1e6 * ((e[1] - e[0]) - (p[1] - p[0])):.8f}",
            f"{relative(one, two, [250])[0]:.10g}",
            f"{relative(one[:1], two[:1], [250])[0]:.10g}",
            mismatch,
        )
        if h:
            assert mismatch is not None
        else:
            assert mismatch is None
    return rs, sets


if __name__ == "__main__":
    surface()
    rigid()
