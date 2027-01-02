"""Independent 60-digit direct-image geometry and short-pressure check."""

import math
from collections import Counter
from decimal import ROUND_CEILING, ROUND_FLOOR, getcontext
from decimal import Decimal as D

getcontext().prec = 60
H, d, c = D(100), D("6.5"), D(1500)
T = D(".002")
FS = 96000
a = c * D(".0065") / 2
r = (((H * H - a * a) * (d * d - a * a)).sqrt()) / a
p, q = H - d, H + d


def distance(receiver, depth):
    x, y, z = receiver
    return (x * x + y * y + (z - depth) ** 2).sqrt()


def expand_images(sources):
    # One flat boundary: each real monopole and its one negative image.
    return [
        (depth, sign)
        for z, amplitude in sources
        for depth, sign in ((z, amplitude), (-z, -amplitude))
    ]


def ray_times(receiver, sources):
    return [
        (distance(receiver, z) / c, sign, distance(receiver, z))
        for z, sign in expand_images(sources)
    ]


def receivers():
    # Exact algebraic sin/cos at multiples of pi/8, not trigonometric float coordinates.
    root2 = D(2).sqrt()
    u = (D(2) + root2).sqrt() / 2
    v = (D(2) - root2).sqrt() / 2
    w = root2 / 2
    first = [(D(1), D(0)), (u, v), (w, w), (v, u)]
    circle = [
        pair
        for i in range(4)
        for x, y in first
        for pair in [
            (x, y) if i == 0 else (-y, x) if i == 1 else (-x, -y) if i == 2 else (y, -x)
        ]
    ]
    return [(r, D(0), H), *((r + 5 * x, 5 * y, H) for x, y in circle)]


E = [(d, 1)]
P = [(2 * H - d, 1), (2 * H + d, -1)]


def waveform(receiver, sources, n):
    result = [0.0] * n
    for arrival, sign, R in ray_times(receiver, sources):
        start = max(0, int((arrival * FS).to_integral_value(rounding=ROUND_CEILING)))
        stop = min(
            n - 1, int(((arrival + T) * FS).to_integral_value(rounding=ROUND_FLOOR))
        )
        for k in range(start, stop + 1):
            dt = D(k) / FS - arrival
            if 0 < dt < T:
                x = float(dt)
                result[k] += (
                    sign
                    / float(R)
                    * math.sin(math.pi * x / float(T)) ** 2
                    * math.cos(2 * math.pi * 6000 * x)
                )
    return result


def R(u):
    return (r * r + u * u).sqrt()


def derivative(u):
    return u / R(u)


def contrasts(h):
    center = (r, D(0), H)
    shifted = (r, D(0), H + h)
    e0 = distance(center, d) / c
    p0 = distance(center, 2 * H - d) / c
    e1 = distance(shifted, d) / c
    p1 = distance(shifted, 2 * H - d) / c
    e_gap = (distance(shifted, -d) - distance(shifted, d)) / c
    p_gap = (distance(shifted, 2 * H + d) - distance(shifted, 2 * H - d)) / c
    return (e1 - e0) - (p1 - p0), e_gap - p_gap, e_gap, p_gap


def crossing(index, fs):
    threshold = D(4) / fs
    lo, hi = D(0), D(5)
    if contrasts(hi)[index] <= threshold:
        return None
    for _ in range(150):
        mid = (lo + hi) / 2
        if contrasts(mid)[index] > threshold:
            hi = mid
        else:
            lo = mid
    assert contrasts(lo)[index] <= threshold < contrasts(hi)[index]
    return lo, hi


def coefficients(receiver, rays, horizon):
    """Aggregate signed image rays at exactly equal propagation distance."""
    out = Counter()
    for z, sign in rays:
        length = distance(receiver, z)
        if length / c <= horizon:
            out[length] += sign
    return {length: sign for length, sign in out.items() if sign}


def slab_images(sources, receiver, horizon):
    """Both flat boundaries pressure-releasing, at 0 and L=3H."""
    L = 3 * H
    z = receiver[2]
    bound = (
        int(
            (
                (c * horizon + abs(z) + max(abs(depth) for depth, _ in sources))
                / (2 * L)
            ).to_integral_value(rounding=ROUND_CEILING)
        )
        + 1
    )
    return [
        (image + 2 * n * L, sign)
        for n in range(-bound, bound + 1)
        for image, sign in expand_images(sources)
    ]


def cascade_check(rx):
    # The additional plane is a separate adversarial model, not the frozen half-space.
    for horizon in map(D, (".16", ".25", "1", "2", "10")):
        sizes = []
        for receiver in rx:
            e = coefficients(receiver, slab_images(E, receiver, horizon), horizon)
            pp = coefficients(receiver, slab_images(P, receiver, horizon), horizon)
            assert e == pp
            sizes.append(len(e))
        print(
            "Two-pressure-release-plane exact coefficient check (s horizon, min/max noncancelled rays):",
            horizon,
            min(sizes),
            max(sizes),
        )
    # A finite additional-source ladder is another adversarial extension in the original half-space.
    ladder = [(2 * j * H - d, 1) for j in (1, 2)] + [
        (2 * j * H + d, -1) for j in (1, 2)
    ]
    for receiver in rx:
        assert coefficients(receiver, expand_images(E), D(".25")) == coefficients(
            receiver, expand_images(ladder), D(".25")
        )
    earliest = min(distance(x, -(4 * H - d)) / c for x in rx)
    print(
        "Four-source half-space ladder first remaining extra arrival (ms):",
        earliest * 1000,
    )


def main():
    rx = receivers()
    es = [ray_times(x, E) for x in rx]
    ps = [ray_times(x, P) for x in rx]
    # Sorting by arrival is independently useful because the pair ray list alternates real and image.
    for e, pp in zip(es, ps):
        ep = sorted(e)
        pair = sorted(pp)
        assert ep == pair[:2]
        assert pair[2][1] == -1 and pair[3][1] == 1
    gaps = [sorted(y)[1][0] - min(y)[0] for y in es]
    latest_end = max(sorted(y)[1][0] + T for y in es)
    earliest_extra = min(sorted(y)[2][0] for y in ps)
    last_extra = max(sorted(y)[3][0] + T for y in ps)
    extra_gaps = [sorted(y)[3][0] - sorted(y)[2][0] for y in ps]
    assert abs(gaps[0] - D(".0065")) < D("1e-50")
    assert (
        min(gaps) > T
        and latest_end < D(".160") < earliest_extra
        and last_extra < D(".250")
    )
    print("H,d,r (m):", H, d, r)
    print("Center E arrivals (ms):", *(y[0] * 1000 for y in sorted(es[0])))
    print(
        "Center pair extra-image arrivals (ms):",
        *(y[0] * 1000 for y in sorted(ps[0])[2:]),
    )
    print(
        "First-pair gap range across receivers (ms):",
        min(gaps) * 1000,
        max(gaps) * 1000,
    )
    print("Center gap error (ns):", (gaps[0] - D(".0065")) * D(10**9))
    print(
        "Latest desired end, earliest extra onset, latest extra end (ms):",
        latest_end * 1000,
        earliest_extra * 1000,
        last_extra * 1000,
    )
    print(
        "Extra-image gap min/max (ms):", min(extra_gaps) * 1000, max(extra_gaps) * 1000
    )
    for limit in (15360, 24000):
        peak = error = 0.0
        for x in rx:
            e = waveform(x, E, limit)
            b = waveform(x, P, limit)
            peak = max(peak, max(map(abs, e)), max(map(abs, b)))
            error = max(error, max(abs(y - z) for y, z in zip(e, b)))
        print(
            f"Pressure [0,{limit / FS * 1000:.0f}) ms: peak={peak:.12g}, max difference={error:.12g}, ratio={error / peak:.12g}"
        )
        assert error / peak <= 1e-9 if limit == 15360 else error / peak >= 0.01
    print(
        "h_m first_contrast_us gap_contrast_us first_samples_16k first_samples_256k gap_samples_16k gap_samples_256k E_gap_us P_gap_us"
    )
    last = (D(-1), D(-1))
    for h in map(D, ("0", ".01", ".05", ".1", ".5", "1", "2", "5")):
        first, gap, eg, pg = contrasts(h)
        assert first > last[0] and gap > last[1]
        last = first, gap
        print(
            h,
            *(
                f"{x:.12f}"
                for x in (
                    first * 10**6,
                    gap * 10**6,
                    first * 16000,
                    first * 256000,
                    gap * 16000,
                    gap * 256000,
                    eg * 10**6,
                    pg * 10**6,
                )
            ),
        )
    print(
        "Critical displacement: strict greater-than on h, equality only touches intervals"
    )
    for index, name in enumerate(("first", "gap")):
        for fs in (16000, 256000):
            interval = crossing(index, fs)
            if interval is None:
                print(name, fs, "no crossing")
                continue
            print(name, fs, "m", f"{sum(interval) / 2:.30f}", "us", D(4) * 10**6 / fs)
    # Independent positive derivative lower bounds uniformly on 0 <= h <= 5.
    first_lower = (derivative(p - 5) + derivative(p)) / c
    second_lower = 2 * (q - p) * r * r / (R(q + 5) ** 3 * c)
    assert first_lower > 0 and second_lower > 0
    print(
        "Positive derivative lower bounds (microseconds/m):",
        first_lower * 10**6,
        second_lower * 10**6,
    )
    for h in (D(1), D(5)):
        _, _, eg, pg = contrasts(h)
        print(
            "h",
            h,
            "independent E/P sample-rate ratio to match the displaced within-channel gap:",
            pg / eg,
        )
    cascade_check(rx)


if __name__ == "__main__":
    main()
