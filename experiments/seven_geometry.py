"""Timing ambiguity of four peak trains. No waveform scores or source labels."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path
import runpy

import numpy as np


FS = 60000
PIN = 'b1978dd1fb93065d4194762ba378e301a8435ae24cb01dc3843f85692199a378'


def locations(data, decoder):
    src = Path(__file__).with_name('seven_repetition.py')
    assert not src.is_symlink() and src.is_file() and src.stat().st_size < 100000
    assert sha256(src.read_bytes()).hexdigest() == PIN
    lib = runpy.run_path(str(src))
    assert lib['FS'] == FS and lib['LABELS'] == ('AD', 'BD', 'AL', 'BL')
    _, peaks = lib['access'](data, decoder)
    assert peaks.shape == (4, 7) and np.min(np.diff(peaks)) > 0
    # Read the original two rows for the worksheet comparison.
    reader = src.with_name('burst_input.py')
    lib['verify'](reader, lib['READER'])
    tables = runpy.run_path(str(reader))
    rows = lib['verify'](src.with_name('sensor-shape.sha256'), lib['PIN'])
    pins = {f: key for key, f in map(str.split, rows.decode().splitlines())}
    name = lib['A'] + '.xls'
    grid = tables['cells'](tables['workbook'](lib['verify'](data / name, pins[name])))
    marks = np.array([[round(r[j] * FS) for j in sorted(r) if j >= 4]
                      for r in (grid[6], grid[7])])
    assert marks.shape == (2, 7) and abs(marks - peaks[[0, 2]]).max() <= 120
    return peaks, marks


def stationary(peaks):
    ad, bd, al, bl = peaks
    # Rank 1 AL-BD, rank 7 BD-BL and rank 4 BL-AL must add to zero.
    triangle = [al[0] - bd[0], bd[6] - bl[6], bl[3] - al[3]]
    assert sum(triangle) == 182
    print('Cycle residual in samples', int(sum(triangle)))
    # Witness in thirds of samples. Check errors in sixths, exactly.
    offsets = np.array([0, 3 * 71343, 9403, 3 * 71343 + 9428])
    adjusted = 3 * peaks - offsets[:, None]
    midpoint = adjusted.min(axis=0) + adjusted.max(axis=0)
    errors = abs(midpoint - 2 * adjusted)
    assert errors.max() == sum(triangle) and np.min(np.diff(midpoint)) > 0
    print('Minimum static radius in samples', Fraction(int(errors.max()), 6))
    return offsets


def drift(peaks):
    """Minimum radius in local ticks and all clock ratios attaining it."""
    ad, bd, al, bl = ([int(z) for z in row] for row in peaks)
    radius = Fraction((bl[0] - bd[0]) - (bl[6] - bd[6]), 4)
    assert radius == 30
    # Rank 1 to 7, AD span vs BL span. Then the original three-view cycle.
    low = Fraction(ad[6] - ad[0] - 60, bl[6] - bl[0] + 60)
    high = Fraction(al[3] - al[0] + 60, bd[6] - bd[0] + bl[3] - bl[6] - 120)
    assert (low, high) == (Fraction(81416, 81425), Fraction(54927, 54929))
    # In each file set the observed first D mark to zero. A B tick is
    # ratio A ticks. All offset and error bounds are affine in ratio.
    for ratio in (low, high):
        origin = 30 * (ratio - 1)
        offsets = (0, origin, 3129, origin + 3142 * ratio)
        scales = (1, ratio, 1, ratio)
        prev = None
        for x, y, z, t in zip(ad, bd, al, bl, strict=True):
            ticks = (x - ad[0], y - bd[0], z - ad[0], t - bd[0])
            centers = [v * s - o for v, s, o in zip(ticks, scales, offsets)]
            left = max(v - radius * s for v, s in zip(centers, scales))
            right = min(v + radius * s for v, s in zip(centers, scales))
            assert left <= right and (prev is None or prev < left)
            prev = right
    print('Minimum radius allowing rate differences, local samples', radius)
    print('Attainable B-to-A tick ratios at this radius', low, high)
    example = Fraction(19999, 20000)
    assert low < example < high
    # A runs at 59,997 Hz, B at 60,000 Hz. Delays in physical seconds.
    return np.array([3129 / 59997, 3142 / FS])


def geometry(delays):
    # Synthetic coordinates only. Depth is positive down.
    speed, distance, depth = 1500., 10., 44.
    direct = np.array([0., 0., depth])
    image = direct * [1., 1., -1.]
    excess = speed * delays
    lengths = distance + excess
    z = (lengths**2 - distance**2) / (4 * depth)
    horizontal = np.sqrt(distance**2 - (z - depth)**2)
    a, b = np.column_stack((sqrt(.75) * horizontal, [-.5, .5] * horizontal, z))
    norm = np.linalg.norm
    baseline = norm(b - a)
    print('Excesses, receiver depths, baseline in m', excess, z, baseline)
    for r, h in zip((a, b), lengths):
        assert abs(norm(direct - r) - distance) < 1e-10
        assert abs(norm(image - r) - h) < 1e-10
    for delay in (3140 / FS, 0.):
        # Two spheres intersect in a circle. Use the point opposite the first source.
        ra, rb = lengths - speed * delay
        assert abs(ra - rb) < baseline < ra + rb
        axis = (b - a) / baseline
        step = (ra**2 - rb**2 + baseline**2) / (2 * baseline)
        center = a + step * axis
        away = center - direct - ((center - direct) @ axis) * axis
        other = center + away * sqrt(ra**2 - step**2) / norm(away)
        assert other[2] > 0 and norm(other - direct) > 0
        for r, h in zip((a, b), lengths):
            assert abs(norm(other - r) + speed * delay - h) < 1e-10
        print('Stagger ms, alternative source separation m', delay * 1000, norm(other - direct))


def scattering(peaks):
    """Static point scatterers. Four ordered rows of seven integer samples at 60 kHz."""
    ad, bd, al, bl = ([int(z) for z in row] for row in peaks)
    assert all(len(row) == 7 for row in (ad, bd, al, bl))
    radius = 6  # 0.10 ms on each local recorder
    rho = Fraction(100, 1_000_000)

    # A common fixed site at two ranks implies a constant L-D delay on each
    # tag and a common elapsed physical time across all four observations.
    for i, j in combinations(range(6), 2):
        a, b, u, v = (row[j] - row[i] for row in (ad, bd, al, bl))
        if max(abs(a - u), abs(b - v)) <= 4 * radius:
            assert (i, j) == (1, 4)
            assert (a, v) == (37039, 37005)
            assert (a - 2*radius) / (1 + rho) > (v + 2*radius) / (1 - rho)

    # Synthetic geometry in metres. X=(0,0,z), A=(-d,0,z), B=(d,0,z).
    # Nominal clocks, B reads q samples later than A at a common time.
    d, z = 10, 40
    metres_per_tick = Fraction(1450, 60000)
    offsets = [b - a for a, b in zip(ad, bd)]
    q = Fraction(min(offsets) + max(offsets), 2)
    direct = [Fraction(a + b - q, 2) for a, b in zip(ad, bd)]
    assert all(a < b for a, b in zip(direct, direct[1:]))
    error = max(max(abs(t - a), abs(t + q - b)) for t, a, b in zip(direct, ad, bd))
    assert error == Fraction(23, 4) < radius

    # One shared site per rank, then use a single site for the last two.
    for count in (7, 6):
        sites = set()
        late_error = 0
        for i in range(count):
            group = range(i, 7 if i == count - 1 else i + 1)
            da = sum(al[k] - direct[k] for k in group) / len(group)
            db = sum(bl[k] - direct[k] - q for k in group) / len(group)
            ha = d + metres_per_tick * da
            hb = d + metres_per_tick * db
            # X to S=(x,sqrt(y2),0) is r. The remaining lengths must be
            # ha-r and hb-r. Verify the nonnegative square roots exactly.
            r = (ha**2 + hb**2 - 2*d*d) / (2*(ha + hb))
            x = (ha**2 - 2*ha*r - d*d) / (2*d)
            y2 = r*r - x*x - z*z
            assert y2 > 0 and 0 < r < min(ha, hb)
            assert (ha - r)**2 == (x + d)**2 + y2 + z*z
            assert (hb - r)**2 == (x - d)**2 + y2 + z*z
            sites.add((x, y2))
            for k in group:
                late_error = max(late_error, abs(direct[k] + da - al[k]),
                                 abs(direct[k] + q + db - bl[k]))
        assert len(sites) == count
        assert late_error == (0 if count == 7 else 5) < radius
        print('Fixed sites, maximum direct and late errors in samples', count, error, late_error)


def trajectory(peaks):
    """Check a smooth four-point witness. Times relative to the first AL mark."""
    F = Fraction
    # Each horizontal row gives an affine intercept at .90 s, starting
    # velocity, then seven successive accelerations. Units are 1e-4 SI.
    # A and B are receivers. L and D are distinct direct emitters.
    clock = F(25100, 10000 * 1450) - F(71350, FS)
    paths = (
        (7839, -16213, 61241, -133663, -47772, -2777, -42870, 21273, 34911, -32733,
         34280, -33337, 45704, 14007, -38400, 28723, -42479, 21962),
        (-53116, 15618, 64267, 99493, 45875, 13616, 45096, 16017, -41133, 24454,
         -28701, -38263, 46779, -1974, 47934, -611, -17430, 15562),
        (0, 0, -139110, 27487, -11992, -46280, -8492, -47083, 4630, 47615,
         -3429, 47715, 4260, 47623, -122, -47995, -1772, -47789),
        (11609, 15849, 99345, -12753, -11222, -41687, 868, -33125, 12596, -17273,
         21016, 32921, 2106, 27574, -2180, 47802, 2964, 5635),
    )

    grid = [F(x, 100) for x in (-10, 36, 63, 82, 100, 116, 130, 147)]
    half = F(1, 100)
    for row in paths:
        vx, vy = (F(z, 10000) for z in row[2:4])
        assert vx**2 + vy**2 < 15**2
        for i in range(7):
            ax, ay = (F(z, 10000) for z in row[4+2*i:6+2*i])
            assert ax**2 + ay**2 < 5**2
            vx += ax * (grid[i+1] - grid[i])
            vy += ay * (grid[i+1] - grid[i])
            assert vx**2 + vy**2 < 15**2

    def position(path, t):
        assert grid[0] + half <= t <= grid[-1] - half
        weights = [(t - grid[0])**2 / 2]
        for u in grid[1:-1]:
            weights.append((max(t - u + half, 0)**3 - max(t - u - half, 0)**3) / (12 * half))
        weights.append(0)
        terms = [1, t - F(9, 10)] + [a - b for a, b in zip(weights, weights[1:])]
        axes = (paths[path][::2], paths[path][1::2])
        xy = tuple(sum(F(x, 10000) * w for x, w in zip(axis, terms, strict=True))
                   for axis in axes)
        return (*xy, 44 if path < 2 else F(181, 4))

    # The original moving example treats D independently of B. Give explicit
    # distances and lower bounds on peak speeds, using the existing paths.
    def distance2(a, b):
        return sum((x-y)**2 for x, y in zip(a, b, strict=True))

    for path, tick in enumerate((1151, 637, 1155)):
        u = F(tick, 1000)
        step = F(1, 10000)
        v2 = distance2(position(path, u), position(path, u+step))/step**2
        assert v2 > F(1469, 100)**2
        print('Original witness, path, secant speed', 'ABL'[path], sqrt(v2))
    t = F(935, 1000)
    assert distance2(position(0, t), position(2, t)) < F(1263, 1000)**2
    for t in (F(-9,100), F(731,1000)):
        d2 = distance2(position(1, t), position(3, t))
        print('Original B-D distance m', float(t), sqrt(d2))

    def residual(receiver, source, t, e):
        delta = zip(position(receiver, t), position(source, e), strict=True)
        return (1450 * (t - e))**2 - sum((x - y)**2 for x, y in delta)

    # A and B have depth 44 m. L and D have depth 45.25 m. At equal
    # depths, check a 10 ms grid. The maximum possible approach from
    # the nearest grid time is 30 m/s times 5 ms, or 0.15 m.
    for tick in range(-9, 147):
        points = [position(path, F(tick, 100)) for path in range(4)]
        for x, y in (points[:2], points[2:]):
            assert sum((u - w)**2 for u, w in zip(x, y)) > F(140, 100)**2

    # Synthetic D and L emissions in microseconds.
    times = ([-59372, 422548, 665519, 861127, 1039361, 1172230, 1299842],
             [-15026, 470434, 715393, 913555, 1091787, 1223183, 1349648])
    for channel, source in ((0, 3), (2, 2)):
        for j, value in enumerate(times[channel // 2]):
            e = F(value, 10**6)
            for receiver, off in enumerate((0, clock)):
                center = F(int(peaks[channel + receiver][j] - peaks[2][0]), FS) + off
                low, high = center - F(6, FS), center + F(6, FS)
                assert e < low
                assert residual(receiver, source, low, e) < 0
                assert residual(receiver, source, high, e) > 0
    print('Moving direct witness, tolerance in ticks', 6)
    print('Emission lags in microseconds', [b-a for a, b in zip(*times)])


def motion_terms(reference, target, local_early, error_ms, speed, vmax, ppm):
    """Geometric bounds from an ordered triple of common emissions.

    reference and target may use different recorders. local_early must use
    the target recorder. That channel supplies the measured local delay,
    never a difference of timestamps across two unaligned files.
    """
    assert 0 < vmax < speed and 0 <= ppm < 1e6 and error_ms >= 0
    e = error_ms / 1000
    slow, fast = 1 - ppm / 1e6, 1 + ppm / 1e6
    r = (speed + vmax) / (speed - vmax)
    for i, j, k in combinations(range(len(reference)), 3):
        dx = (reference[k] - reference[i]) / FS
        dy = (target[k] - target[i]) / FS
        assert dx > 2 * e and dy > 2 * e
        t = (reference[j] - reference[i]) / (FS * dx)
        left, right = t - 2 * e / dx, t + 2 * e / dx
        assert 0 < left <= right < 1
        g = ((target[i] - target[j]) / FS + left * dy - 2 * e) / fast
        if g <= 0:
            continue
        delay = (min((target[q] - local_early[q]) / FS for q in (i, k)) - 2 * e) / fast
        assert delay > 0
        mid = min(max(.5, left), right)
        w = mid * (1 - mid)
        x, y = (dx + 2 * e) / slow, (dy + 2 * e) / slow
        span = r * x
        q = w * (vmax * (span + y))**2
        scale = .5 * w * (r * (span**2 + x**2) + span**2 + y**2)
        yield (i + 1, j + 1, k + 1), (speed - vmax) * g, q, scale, delay


def curvature(reference, target, error_ms, speed=1450., vmax=15., ppm=100, local_early=None):
    """Lower bound on the largest acceleration under common D and L emissions."""
    local = reference if local_early is None else local_early
    best = (0., ())
    for triple, required, q, scale, delay in motion_terms(
            reference, target, local, error_ms, speed, vmax, ppm):
        h = speed * delay
        bending = q / (h + sqrt(max(0., h*h - q)))
        best = max(best, ((required - bending) / scale, triple))
    return best


def stagger(other_late, late, early, error_ms, accel, speed=1450., vmax=15., ppm=100):
    """Positive lower bound, if any, on the largest same-rank L minus D lag."""
    assert accel >= 0
    best = None
    for triple, required, q, scale, delay in motion_terms(
            other_late, late, early, error_ms, speed, vmax, ppm):
        need = required - accel * scale
        if need <= 0:
            continue
        # The mean outer path m obeys m^2 - (m - need)^2 <= q.
        limit = (q + need**2) / (2 * need)
        lag = delay - limit / speed
        if lag > 0 and (best is None or lag > best[0]):
            best = (lag, triple, limit)
    return best


def two_receivers(ad, bd, al, bl):
    # The speed cap and clock tolerance apply to both recorders.
    for ref, target, own, name in ((al, bl, bd, 'AL to BL'), (bl, al, ad, 'BL to AL')):
        for c, v, ppm in ((1450, 15, 100), (1400, 15, 1000), (1450, 5, 100)):
            print(name, 'sound speed floor, endpoint speed cap, rate ppm', c, v, ppm)
            for ms in (0, 1/60, .05, .1, .15, .25, .3, .5):
                bound, indices = curvature(ref, target, ms, c, v, ppm, own)
                print('error ms, acceleration floor m/s^2, ranks', round(ms, 6),
                      round(bound, 5), indices if bound > 0 else None)
                for a in (5, 10, 15):
                    result = stagger(ref, target, own, ms, a, c, v, ppm)
                    print('acceleration cap, positive lag ms, ranks, range ceiling m', a,
                          None if result is None else
                          (round(float(1000 * result[0]), 5), result[1], round(float(result[2]), 5)))
    # Different constant file origins leave both calculations unchanged.
    assert curvature(bl, al, .1, local_early=ad) == curvature(
        bl + FS, al - FS, .1, local_early=ad - FS)
    assert stagger(bl, al, ad, .1, 5) == stagger(bl + FS, al - FS, ad - FS, .1, 5)
    assert stagger(bl, al, ad, .3, 5) is None
    assert stagger(al, bl, bd, .3, 5) is None


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--decoder', type=Path, required=True)
    opt = parser.parse_args()
    decoder = opt.decoder.resolve(strict=True)
    assert decoder.name == 'flac' and decoder.is_file()
    peaks, marks = locations(opt.data, decoder)
    offsets = stationary(peaks)
    print('Geometry at nominal rates')
    geometry((offsets[2:] - offsets[:2]) / (3 * FS))
    delays = drift(peaks)
    print('Geometry with A at 59,997 Hz and B at 60,000 Hz')
    geometry(delays)
    ad, bd, al, bl = peaks
    two_receivers(ad, bd, al, bl)
    trajectory(peaks)
    scattering(peaks)
    assert curvature(ad, ad + 3140, 0)[0] == 0
    for label, x, y in (('A worksheet', *marks), ('A peaks', ad, al), ('B peaks', bd, bl)):
        for c, v, ppm in ((1450, 15, 100), (1400, 15, 1000), (1450, 5, 100)):
            print(label, 'sound speed floor, endpoint speed cap, rate ppm', c, v, ppm)
            for ms in (0, 1/60, .05, .1, .15, .25, .3, .5):
                bound, indices = curvature(x, y, ms, c, v, ppm)
                print('error ms, acceleration floor m/s^2, ranks', round(ms, 6),
                      round(bound, 5), indices if bound > 0 else None)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
