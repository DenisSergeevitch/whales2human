"""Two known MAT v5 layouts and one S19A pair. Python standard library only."""
from array import array
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from math import ceil, cos, degrees, dist, hypot, isfinite, radians, sin, sqrt
from pathlib import Path
from struct import unpack_from
import sys

FILES = {
    'a': 'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'b': 'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853',
    'csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
}
AXES = (3, 5, 7.5, 10, 15)
RATE = 0.0001
SPEED = 15
R = 1400 - SPEED
C = 1.5  # static metres per ms
B = 15   # Y source offset cap


def pinned(file, key):
    if (not __debug__ or file.is_symlink() or not file.is_file()
            or file.stat().st_size > 55_000_000):
        raise ValueError('check input')
    raw = file.read_bytes()
    if sha256(raw).hexdigest() != FILES[key]:
        raise ValueError('wrong version')
    return raw


def traces(folder, tag):
    raw = pinned(folder / ('sw15_091' + tag + 'prh10.mat'), tag)
    assert raw[124:128] == b'\x00\x01IM'
    i, cols = 128, {}
    while i < len(raw):
        kind, n = unpack_from('<II', raw, i)
        assert kind == 14 and n % 8 == 0 and i + n + 8 <= len(raw)
        start = i + 8
        dims = unpack_from('<ii', raw, start + 24)
        flag, k = unpack_from('<HH', raw, start + 32)
        assert flag == 1
        if k:
            name = raw[start+36:start+36+k]
            d = start + 40
        else:
            k = unpack_from('<I', raw, start + 36)[0]
            name = raw[start+40:start+40+k]
            d = start + 40 + 8 * ((k + 7) // 8)
        if name == b'fs':
            assert raw[d:d+8] == bytes([2,0,1,0,10,0,0,0])
            cols[name] = 10
        if name in (b'p', b'pitch'):
            assert unpack_from('<II', raw, d) == (9, dims[0]*8) and dims[1] == 1
            col = array('d')
            col.frombytes(raw[d+8:d+8+8*dims[0]])
            if sys.byteorder == 'big':
                col.byteswap()
            assert len(col) == dims[0]
            cols[name] = col
        i = start + n
    assert len(cols[b'p']) == len(cols[b'pitch']) and cols[b'fs'] == 10
    return cols[b'p'], cols[b'pitch']


def observe(csv, folder):
    raw = pinned(csv, 'csv')
    rows = dict(enumerate(DictReader(StringIO(raw.decode())), 2))
    ts = {i: Fraction(r['TsTo']) for i, r in rows.items()}
    depths, angles, near_depths, near_angles, times = [], [], [], [], []
    phase_sum = 0
    for tag, i, j, other, shift in [('a',2675,2676,2684,1127), ('b',2745,2746,2754,-1127)]:
        p, pitch = traces(folder, tag)
        for rec in (rows[i]['REC'], rows[other]['REC']):
            ids = [k for k, row in rows.items() if row['REC'] == rec]
            lo = min(int(ts[k]*10) for k in ids)
            hi = max(int((ts[k]+Fraction(rows[k]['Duration']))*10) for k in ids)
            assert all(rows[k]['Tag'] == 'sw091'+tag for k in ids)
            assert 50 <= lo <= hi < len(p)
            slopes = [(p[k]-p[k-50])/5 for k in range(lo, hi+1)]
            for values in (p[lo:hi+1], pitch[lo:hi+1], slopes):
                assert all(isfinite(x) for x in values)
            print(rec, 'ticks, five-second slopes', lo, hi, min(slopes), max(slopes))
        k = int(ts[i]*10)
        phase = float(ts[i] - Fraction(k, 10))
        assert phase + .005 + .1*(1+RATE) < .15
        phase_sum += phase
        depths.append(p[k])
        angles.append(90+degrees(pitch[k]))
        near_depths.append((min if tag == 'a' else max)(p[k-1:k+2]))
        near_angles.append(90+degrees(max(pitch[k-1:k+2])))
        assert 0 < angles[-1] <= near_angles[-1] < 20
        print(tag, 'phase, depth, pitch, slope', phase, p[k], degrees(pitch[k]),
              (p[k]-p[k-50])/5)
        alt = int((ts[i]+Fraction(shift,100))*10)
        print(tag, 'legacy shift, depth, pitch', shift/100, p[alt], degrees(pitch[alt]))
        for line in (i, j):
            row = rows[line]
            assert row['REC'] == rows[i]['REC'] and int(row['nClicks']) == 5
            assert float(row['Focal']) == ((tag == 'a') == (line == i))
            t = [ts[line]]
            for rank in range(1, 5):
                t.append(t[-1]+Fraction(row['ICI'+str(rank)]))
            times.append([float(1000*(q-ts[2675])) for q in t])
    xa, ya, xb, yb = times
    assert abs(ya[0]-xa[0]-27.8) < 1e-8 and abs(yb[0]-xb[0]-27.2) < 1e-8
    print('near depths, angle caps', near_depths, near_angles)
    return (depths[0]-depths[1], angles, phase_sum,
            near_depths[0]-near_depths[1], near_angles, times)


def margin(alpha, a_min, f, d, axes, time, p, h, relative=None):
    """Lower bound in ms. Time includes clock conversion, mark and alignment."""
    theta, beta = [radians(t+alpha) for t in axes]
    z = d - 2*p - SPEED*(time + h/R)
    trend = cos(theta) - SPEED/R
    assert trend > 0
    offsets = {a_min}
    if relative is not None:
        assert a_min == 0
        # The pieces are convex, so test endpoints and both possible kinks.
        offsets.update((B, B-relative, max(0, min(B, -z/trend))))
    worst = 0
    for a in offsets:
        lower = z + a*trend
        b = B if relative is None else min(B, a+relative)
        excess = hypot(f*sin(beta), max(0, f*cos(beta)-2*max(0, lower)))
        worst = max(worst, b+2*h+excess)
    return 17.2/(1+RATE) - 1000*worst/R


def boundary(test):
    """Bracket first loss of a monotone strict guarantee."""
    lo, hi = 0, 70
    if not test(lo):
        return 0
    if test(hi):
        return None
    for _ in range(42):
        mid = (lo + hi) / 2
        if test(mid):
            lo = mid
        else:
            hi = mid
    return lo


def moving():
    total = .0172*R/(1+RATE)-.4
    print('necessary b+f, b if b=f, b if b=f+3', total, total/2, (total+3)/2)
    print('11 m cap margin ms', 1000*(total-22)/R)
    print('moving: minimum a or b-a cap, f, margins ms 0:5:25 deg, last positive deg')
    elapsed = (phases+.010)/(1-RATE)
    for label, params in [
            ('ideal mapping', (depth, pitch, elapsed, 0, 0)),
            ('sensor offsets', (depth, pitch, elapsed, .5, .2)),
            ('extra alignment', (depth, pitch, elapsed+.2, .5, .2)),
            ('nearest ticks', (near, pitch, .1/(1-RATE), .5, .2)),
            ('nearest and pitch', (near, worst_pitch, .1/(1-RATE), .5, .2))]:
        print(label)
        choices = [(a,f,None) for a in AXES for f in (15,12)] + [(0,15,t) for t in (3,5)]
        for a,f,t in choices:
            def at(x):
                return margin(x, a, f, *params, relative=t)
            stop = boundary(lambda x: at(x) > 0)
            print('a' if t is None else 'cap', a or t, f,
                  *(f'{at(x):.6f}' for x in range(0,26,5)),
                  'none' if stop == 0 else '>70' if stop is None else f'{stop:.5f}')


def cap(a, f, tight, target):
    """Necessary upper bound for D = |XB| if X arrives at E no earlier than Y."""
    q = (17.2+target)*C-B
    if not tight:
        return (2*a+2*B+C*(20.6-2*target)-f-q)/2
    m, u = 2*a+B+C*(xhi-ylo-2*target), f/B
    return (u*m*m-q*q-u*(1-u)*B*B)/(2*(q+u*m))


def impossible(alpha, a, f, dmax, target):
    theta, beta = [radians(t+alpha) for t in pitch]
    z = depth+a*cos(theta)
    v, h = f*cos(beta), f*sin(beta)
    if dmax < z:
        return True
    length = sqrt(dmax*dmax-z*z)
    if v > 2*z:
        length = min(length, z*h/(v-2*z))
    return hypot(length+h,z-v)-hypot(length,z) < (17.2+target)*C-B


def lag_bounds(a, b):
    residual = [y-x for x,y in zip(a,b)]
    return max(residual)-10, min(residual)+10


def witness(a, f, length, theta, beta, target):
    # All coordinates in a vertical plane with +z down.
    point_a = (a*sin(theta)-length, depth)
    point_b = (0,0)
    x = (-length, depth+a*cos(theta))
    y = (B*sin(beta), B*cos(beta))
    ear = (f*sin(beta), f*cos(beta))
    d, g, j = dist(x,point_b), dist(y,point_a), dist(x,ear)
    if j-d <= (17.2+target)*C-B or j+g-a <= (17.8+target)*C:
        return
    r = (d+g-a-B)/C  # true lag X minus true lag Y
    low, high = max(xlo, ylo+r), min(xhi, yhi+r)
    if high-low <= 1e-6:
        return
    # True A gap at arrival exactly on Y's start. Intersect both cross-tag
    # differences at that gap, leaving room for strictly opposite schedules.
    tau = (j+g-a)/C
    xa, ya, xb, yb = times
    xref, yref = tau-ya[0]+xb[0], yb[0]-xa[0]+r-tau
    low = max(low, xref-10+target, yref-10+target, (xlo+ylo+r)/2+target)
    high = min(high, xref+10-target, yref+10-target, (xhi+yhi+r)/2-target)
    if not xlo-yhi+2*target < r < xhi-ylo-2*target:
        return
    if high-low <= 1e-6:
        return
    offset = (high+low)/2 - (d-a)/C
    schedules = []
    for src, ta, tb in [(x,xa,xb),(y,ya,yb)]:
        da, db = dist(src,point_a)/C, dist(src,point_b)/C+offset
        spans = []
        for u,w in zip(ta,tb):
            left, right = max(u-da,w-db)-5, min(u-da,w-db)+5
            assert left < right
            spans.append((left,right))
        schedules.append((src,ta,tb,spans))
    if target:
        # Split the necessary 2*target schedule change between X and Y.
        wx, wy = [min(h-l for l,h in spans) for _,_,_,spans in schedules]
        sx = (max(0, 2*target-wy) + min(2*target, wx))/2
        steps = (sx, 2*target-sx)
        assert 0 <= steps[0] <= wx and 0 <= steps[1] <= wy
        centers = []
        for k,(_,_,_,spans) in enumerate(schedules):
            l,h = spans[0]
            centers.append((l+steps[k]/2, h-steps[k]/2))
        t0 = (max(centers[0][0], centers[1][0]-j/C)
              + min(centers[0][1], centers[1][1]-j/C))/2
    margins = []
    for late_x in (1,0):
        starts, errors = [], []
        for k,(src,ta,tb,spans) in enumerate(schedules):
            emits = [(l+h)/2 for l,h in spans]
            if target:
                emits[0] = t0+k*j/C
                shift = steps[k]*((late_x ^ k)-.5)
                emits = [t+shift for t in emits]
            else:
                emits[0] = spans[0][late_x ^ k]
            starts.append(emits[0])
            assert all(p < q for p,q in zip(emits, emits[1:]))
            for t, u, w in zip(emits,ta,tb):
                errors.extend([t+dist(src,point_a)/C-u, t+dist(src,point_b)/C+offset-w])
        assert len(errors) == 20 and max(map(abs,errors)) <= 5+1e-8
        margins.append(starts[1]-starts[0]-dist(x,ear)/C)
    if target:
        assert abs(margins[0]+target) < 1e-8 and abs(margins[1]-target) < 1e-8
    if margins[0] < -1e-5 and margins[1] > 1e-5:
        return (*margins, offset)


def search(a, f, low, max_dist, target):
    for i in range(ceil(10*low),701):
        alpha = i/10
        theta, beta = [radians(t+alpha) for t in pitch]
        z = depth + a*cos(theta)
        for k in range(ceil(100*sqrt(max(0, max_dist**2-z**2)))+1):
            got = witness(a, f, k/100, theta, beta, target)
            if got:
                return alpha, k/100, *got


def static(target):
    print('static margin, cap on D+G-a-b from all ranks', target, C*(xhi-ylo-2*target))
    print('a f basic lower, tightened lower, witness angle, range, two margins, clock ms')
    for a in AXES:
        for f in (15, 12):
            bounds = []
            for tight in (False, True):
                dmax = cap(a, f, tight, target)
                bounds.append(boundary(lambda x: impossible(x, a, f, dmax, target)))
            result = search(a, f, bounds[-1], dmax, target)
            print(a, f, *(f'{x:.6f}' for x in bounds), result)


if __name__ == '__main__':
    depth, pitch, phases, near, worst_pitch, times = observe(Path(sys.argv[1]), Path(sys.argv[2]))
    xlo, xhi = lag_bounds(times[0], times[2])
    ylo, yhi = lag_bounds(times[1], times[3])
    moving()
    static(0)
    static(.5)
