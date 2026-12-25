"""Check the rigid-offset direct and stationary examples in seven-geometry.md."""
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy


def measurements(data, decoder):
    src = Path(__file__).with_name('seven_repetition.py')
    assert __debug__ and src.is_file() and not src.is_symlink() and src.stat().st_size < 100000
    assert sha256(src.read_bytes()).hexdigest() == 'b1978dd1fb93065d4194762ba378e301a8435ae24cb01dc3843f85692199a378'
    lib = runpy.run_path(str(src))
    assert lib['FS'] == 60000 and lib['LABELS'] == ('AD', 'BD', 'AL', 'BL')
    reader = src.with_name('burst_input.py')
    lib['verify'](reader, lib['READER'])
    tables = runpy.run_path(str(reader))
    manifest = lib['verify'](src.with_name('sensor-shape.sha256'), lib['PIN'])
    pins = {f: key for key, f in map(str.split, manifest.decode().splitlines())}
    grids = []
    for stem in ('A', 'B'):
        name = lib[stem]+'.xls'
        raw = lib['verify'](data/name, pins[name])
        grids.append(tables['cells'](tables['workbook'](raw)))
    a, b = grids
    assert a[6][1] == a[7][1] == 0 and b[6][1] == 1
    _, peaks = lib['access'](data, decoder)
    stamps = [round(x*60000) for row in b.values() for j, x in row.items() if j >= 4]
    assert all(min(abs(int(t)-s) for s in stamps) > 3000 for t in peaks[3])
    return [tuple(map(int, row)) for row in peaks]


# D-B metres, clock ppm (+A, -B), c times B origin correction in 1e-5 m.
# Then A, B and L relative to depth 44 m. Each is affine position at .90 s, initial
# velocity, and twelve successive acceleration vectors in 1e-5 SI.
# Final rows are D and L emission times in 1e-7 s.
BODY = (
    (5, 100, -7078, (
        (36747, 174174, -13488, -362362, 194102, 168689, 382337, -308459, 91772,
         387607, -314742, 21162, -18601, -12710, 499242, -348216, 269560, 236291,
         -356064, 277064, 214950, -348085, 291037, 209485, -317655, 328080, 203000,
         -247208, 395119, 180332, -145413, 475171, 53081, 75806, 439393, -225693,
         82956, 421860, -254759, 280572, -303156, -281292),
        (-5616, -108574, 160261, -107936, 167023, -97594, 10557, 345004, -361401,
         -16294, 374306, -330726, 14322, 101189, -489189, -45929, -376512, -325391,
         21917, -499269, -486, 96347, -486231, 63617, 263593, -405545, 125709,
         409181, -227509, 174816, 431096, -174451, 182957, 434795, -157415, 189535,
         444384, -80054, 214159, -388245, 282010, -139594),
        (204538, 151610, -81536, 363368, -279940, -198362, -230362, -249584, 366594,
         -247879, -226358, 370227, 194709, -174742, 425798, 347956, 203170, -295633,
         335827, 206787, -306935, 276463, 208495, -360344, 60371, 154207, -471514,
         -209526, -45231, -451446, -283642, -57454, -407427, -320091, -43199, -381347,
         -385231, -89277, -305576, 114878, 34233, 485161),
    ), (
        (-569643, 4217032, 6633915, 8593937, 10388160, 11726892, 13012550),
        (-48521, 4752297, 7176740, 9143019, 10931985, 12258930, 13537593),
    )),
    (3, 100, 30633, (
        (39407, 263307, -26027, -418003, 194660, 70198, 367818, -310155, 135146,
         389266, -299572, 92079, 90516, -314664, 377551, -445103, 155466, 165724,
         -447236, 178545, 133609, -441748, 195395, 128178, -421661, 236131, 127257,
         -366903, 318079, 118145, -286426, 406939, 45945, 63496, 450569, -206654,
         76112, 431630, -240109, 283824, 153, -411332),
        (40721, -139167, 120194, -204937, 112521, -50763, -112589, 410011, -262612,
         -140412, 416007, -238690, -83836, 293424, -395759, -64683, -371123, -328381,
         133672, -481183, -18577, 211507, -451736, 30818, 365339, -330590, 83594,
         472611, -97149, 130197, 478781, -40227, 137479, 477685, -39778, 141368,
         475018, -37990, 150549, -351263, 171929, 311135),
        (199599, 249653, -58950, 453247, -163579, -132512, -236435, -337583, 282642,
         -253209, -324181, 283799, 300902, -61028, 394315, 338972, 315596, -187742,
         330158, 317512, -199831, 282396, 323125, -256111, 100656, 214359, -440078,
         -184038, -191531, -423316, -252530, -219926, -370960, -285028, -198020, -359579,
         -309578, -182291, -347393, 8893, -129589, 482577),
    ), (
        (-553274, 4233027, 6650286, 8610311, 10404518, 11743174, 13028929),
        (-50461, 4751477, 7176386, 9143214, 10932155, 12258905, 13537298),
    )),
)


def check_body(peaks, cases=BODY):
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert len(peaks) == 4 and all(len(row) == 7 for row in peaks)
    grid = [F(x, 1000) for x in (-100, 350, 460, 510, 575, 715, 790, 855,
                               960, 1055, 1123, 1180, 1470)]
    half = F(4, 1000)
    left, right = F(-9, 100), F(146, 100)

    def norm2(x, y=(0, 0, 0)):
        return sum((u-v)**2 for u, v in zip(x, y, strict=True))

    for d, ppm, origin, rows, times in cases:
        assert 0 <= ppm <= 100 and len(rows) == 3
        assert len(times) == 2 and all(len(row) == 7 for row in times)
        for row in rows:
            v = [F(x, 100000) for x in row[3:6]]
            assert norm2(v) < F(4998, 1000)**2
            for j in range(len(grid)-1):
                a = [F(x, 100000) for x in row[6+3*j:9+3*j]]
                assert norm2(a) < F(4998, 1000)**2
                v = [u + w*(grid[j+1]-grid[j]) for u, w in zip(v, a, strict=True)]
                assert norm2(v) < F(4998, 1000)**2

        def points(t):
            assert left <= t <= right
            w = [(t-grid[0])**2 / 2]
            for z in grid[1:-1]:
                w.append((max(t-z+half, 0)**3 - max(t-z-half, 0)**3) / (12*half))
            terms = [1, t-F(9, 10)] + [a-b for a, b in zip(w, w[1:]+[0], strict=True)]
            xyz = [tuple(sum(c*x for c, x in zip(terms, row[k::3], strict=True))
                         / F(100000) for k in range(3)) for row in rows]
            x, y, z = xyz[1]
            return tuple((u, v, h+44) for u, v, h in (*xyz, (x, y+d, z)))

        # In a half-interval of h seconds a pair can close by at most 10h.
        mm, other, halftick = {
            (5, 100): (224, 1440, 1835), (3, 100): (192, 475, 1839),
        }[d, ppm]

        def bound(l, r):
            mid = (l+r)/2
            p = points(mid)
            def safe(i, j):
                limit = F(mm if (i, j) == (0, 2) else other, 1000)
                return norm2(p[i], p[j]) > (limit + 5*(r-l))**2
            if not all(safe(i, j) for i, j in combinations(range(4), 2)):
                assert r-l > F(1, 1000000)
                bound(l, mid)
                bound(mid, r)

        bound(left, right)
        a, b, late, early = points(F(halftick, 2000))
        assert norm2(a, late) < F(mm+1, 1000)**2

        # Fit 28 receiver arrivals, holding D at a constant offset from B.
        for ch, emitter in ((0, 3), (2, 2)):
            for j, tick in enumerate(times[ch//2]):
                e = F(tick, 10**7)
                src = points(e)[emitter]
                for tag, rate in enumerate((1000000+ppm, 1000000-ppm)):
                    seconds = F(1000000, 60000*rate)
                    n = int(peaks[ch+tag][j]) - int(peaks[2][0]) - tag*71350
                    center = n*seconds + F(tag*origin, 1450*100000)
                    for sign in (-1, 1):
                        t = center + sign * F(598, 100) * seconds
                        if sign == -1:
                            t = max(t, e)
                        else:
                            assert t > e
                        assert sign*((1450*(t-e))**2 - norm2(points(t)[tag], src)) > 0
        print('Rigid offset m', d, 'ppm', ppm, 'closest pair mm', mm, 'to', mm+1)
        print('D to L in 0.1 microseconds', [y-x for x, y in zip(*times)])


def fixed(peaks):
    ad, bd, al, bl = peaks
    rate = F(1450, 60000)
    apparent = [y-x for x, y in zip(ad, bd)]
    q = F(min(apparent)+max(apparent), 2)
    arr = [(x+y-q)/2 for x, y in zip(ad, bd)]
    assert max(max(abs(t-x), abs(t+q-y)) for t, x, y in zip(arr, ad, bd)) == F(23, 4)
    a, b, depth = 20, 3, 25
    offset = q + (a-b)/rate
    sites, errors = set(), []
    for i in range(6):
        group = [i] if i < 5 else [5, 6]
        ha = a + rate*sum(al[j]-arr[j] for j in group)/len(group)
        hb = b + rate*sum(bl[j]-arr[j]-q for j in group)/len(group)
        r = (b*(ha**2-a*a)+a*(hb**2-b*b))/(2*(b*ha+a*hb))
        x = (ha**2-2*ha*r-a*a)/(2*a)
        y2 = r*r-x*x-depth*depth
        assert min(r, ha-r, hb-r, y2) > 0
        assert (ha-r)**2 == (x+a)**2+y2+depth**2
        assert (hb-r)**2 == (x-b)**2+y2+depth**2
        sites.add((x, y2))
        for j in group:
            e = arr[j]-a/rate
            assert e+b/rate+offset == arr[j]+q
            errors.extend((abs(e+ha/rate-al[j]), abs(e+hb/rate+offset-bl[j])))
    assert len(sites) == 6 and max(errors) == 5
    print('Stationary offset m, sites, late maximum error samples', b, len(sites), max(errors))


def middle(peaks):
    """Bound simultaneous separation at emission of the fourth late sound."""
    ad, _, y, x = peaks
    c = F(1450)
    fast, slow = F(10001, 10000), F(9999, 10000)
    i, j, k = 2, 3, 4
    dx, dy = x[k]-x[i], y[k]-y[i]
    left = F(x[j]-x[i]-12, dx)
    assert F(1, 2) < left and left + F(24, dx) < 1
    w = left*(1-left)
    g = (y[i]-y[j]+left*dy-12)/(60000*fast)
    X, Y = (dx+12)/(60000*slow), (dy+12)/(60000*slow)
    for v in (5, F(42, 10)):
        ratio = (c+v)/(c-v)
        E = X*ratio
        P, R, S = [w*s*s/2 for s in (E, X, Y)]
        Q = w*(v*(E+Y))**2
        K = (c-v)*g - 5*(ratio*(P+R)+P+S)
        assert 0 < K and K*K <= Q
        m = (Q+K*K)/(2*K)
        M = m-c*g+5*c*(P+R)/(c-v)
        simultaneous = M*(1+v/c)
        lag = (y[j]-ad[j]-12)/(60000*fast) - M/c
        if v == 5:
            assert simultaneous < F(2025, 1000) and lag > F(501, 10000)
        else:
            assert simultaneous < F(1267, 1000)
        print('Speed cap, upper simultaneous distance m, lower lag ms',
              float(v), float(simultaneous), float(1000*lag))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--decoder', type=Path, required=True)
    opt = parser.parse_args()
    decoder = opt.decoder.resolve(strict=True)
    assert decoder.name == 'flac' and decoder.is_file()
    peaks = measurements(opt.data, decoder)
    check_body(peaks)
    fixed(peaks)
    middle(peaks)
