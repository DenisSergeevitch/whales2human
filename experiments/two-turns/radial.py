"""Independent threshold and near-threshold checks. Read radial.md for the proof.

Input files default to readings.json and ends.json beside this script.
No optimizer, audio or additional-channel input.
"""
from pathlib import Path
from fractions import Fraction as F
from math import factorial, isqrt
from itertools import product
import json
import hashlib
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
TARGET, ENDS = (map(Path, sys.argv[1:]) if len(sys.argv) > 1
                else (HERE/"readings.json", HERE/"ends.json"))
assert hashlib.sha256(TARGET.read_bytes()).hexdigest() == (
    '5cd760c1bd759f704b3dcd9085f4b5ad5c4f91de58e455e821385fd6c60ece99'
)
OBS = json.loads(TARGET.read_text(), parse_float=F)
SCENES = json.loads(ENDS.read_text(), parse_float=F)
assert OBS['epoch'] == -382
S = 10**44


class I:
    """Rational closed intervals with endpoints outward rounded to 44 places."""

    def __init__(self, a, b=None):
        if b is None:
            b = a
        assert isinstance(a, (int, F)) and isinstance(b, (int, F)) and a <= b
        self.a = F((a*S)//1, S)
        self.b = F(-((-b*S)//1), S)
        assert self.a <= self.b

    def __neg__(self):
        return I(-self.b, -self.a)

    def __add__(self, other):
        o = wrap(other)
        return I(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, other):
        return self + -wrap(other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        o = wrap(other)
        q = [a*b for a, b in product((self.a, self.b), (o.a, o.b))]
        return I(min(q), max(q))

    __rmul__ = __mul__

    def __truediv__(self, other):
        o = wrap(other)
        assert o.a > 0
        return self * I(1/o.b, 1/o.a)

    def __rtruediv__(self, other):
        return wrap(other) / self

    def sqrt(self):
        lo, hi = isqrt(self.a*S*S//1), isqrt(self.b*S*S//1) + 1
        assert 0 <= lo*lo <= self.a*S*S <= self.b*S*S < hi*hi
        return I(F(lo, S), F(hi, S))

    def abs_max(self):
        return max(abs(self.a), abs(self.b))

    def encloses_zero(self):
        return self.a <= 0 <= self.b and self.b - self.a < F(1, 10**28)


def wrap(x):
    return x if isinstance(x, I) else I(x)


def atan_inv(d):
    # 40 alternating terms, next term positive.
    t = sum(F((-1)**i, (2*i + 1)*d**(2*i + 1)) for i in range(40))
    return I(t, t + F(1, 81*d**81))


PI = 16*atan_inv(5) - 4*atan_inv(239)  # Machin's identity


def rotate(yaw):
    assert abs(yaw) <= 10
    x = yaw*PI/180
    assert x.abs_max() < F(1, 5)
    c, s = I(1), x
    cos, sin = c, s
    for k in range(2, 30, 2):
        c = -c*x*x/(k*(k - 1))
        s = -s*x*x/(k*(k + 1))
        cos += c
        sin += s
    e = F(1, 5**29*factorial(29))
    return cos + I(-e, e), sin + I(-e, e)


def norm(v):
    return sum(x*x for x in v).sqrt()


def unit(x, z):
    v = [I(x), I(1), I(z)]
    h = norm(v)
    return [p/h for p in v]


def up(v, b=10):
    k = -((-v*10**b)//1)
    return f"{k//(10**b)}.{k%(10**b):0{b}d}"


def low(v, b=10):
    k = v*10**b//1
    return f"{k//(10**b)}.{k%(10**b):0{b}d}"


def bases(j, yaw):
    inst = OBS['instruments'][j]
    assert inst['device'] == (384, 705)[j]
    c, s = rotate(yaw)
    mic = []
    for axis, length in zip((0, 1), inst['mm']):
        a, b, h = (F(row[axis]*length, 1000) for row in inst['matrix'])
        mic.append((c*a - s*b, s*a + c*b, I(h)))
    return [mic[0], (I(0),)*3, mic[1]]


def local(v, sensors, views):
    """Path differences for 23, 24, 34. One sample is 3/32 metre at 1500 m/s."""
    r = norm(v)
    first = [-sum(x*y for x, y in zip(v, h))/r for h in sensors]
    direct = [norm([x - y for x, y in zip(v, h)]) for h in sensors]
    return [[((m[a] - m[b])*32/3 - F(pick, 16)).abs_max()
             for view in views for pick, (a, b) in zip(view, ((0, 1), (0, 2), (1, 2)), strict=True)]
            for m in (first, direct)]


def marks(n, k, j):
    return tuple(F(t - 604205, 16) + 1000*j*OBS['epoch'] for t in OBS[n][j][k]['mark'])


def verify(gap):
    obj = SCENES[str(gap)]
    a, b, C, R, xx, xz, yx, yz = obj['par']
    # Largest and smallest link medians in links.md, in milliseconds.
    width = F(281000, 1500) + 4
    assert F('-50818.15625') - width <= C <= F('-51062.875') + width
    sensors = [bases(0, a), bases(1, b)]
    vx, vy = unit(xx, xz), unit(yx, yz)
    # Arrival centres, relative to the 384 mark, on the file clocks.
    x1 = min(marks('1', 0, 1)) + 2
    x3 = max(marks('3', 1, 1)) - 2
    y1 = max(marks('1', 1, 1)) - 2
    y3 = min(marks('3', 0, 1)) + 2
    A, B = x3 - x1, y3 - y1
    assert (A, B) == (F('40470.5'), F('40291.5'))
    p = A - B + 2*gap
    q = A + B
    x = 2*p/(q + I(q*q + 8*gap*p).sqrt())
    TX, TY = A/(1 + x), B/(1 - x)
    speed = x*1500
    assert (TY - TX - 2*gap).encloses_zero()
    # Y1 emits gap ms before X1, Y3 emits gap ms after X3.
    tx = x1 - C - R*F(2, 3)
    ty = tx - gap
    RY = R + F(3, 2)*(y1 - x1 + gap)
    nodes = [
        ('1', 0, I(R), vx, I(tx), x1),
        ('1', 1, I(RY), vy, I(ty), y1),
        ('3', 0, RY - speed*TY/1000, vy, ty + TY, y3),
        ('3', 1, R + speed*TX/1000, vx, tx + TX, x3),
    ]
    plane, sphere = [], []
    margins, limiting = [], []
    radii, z = [], []
    for n, k, r, d, t, eta in nodes:
        radii.append(r)
        z.append(r*d[2])
        for j in (0, 1):
            v = (r*d[0] + (1 - j)*281, r*d[1], r*d[2])
            pred = t + norm(v)*2/3 + j*C
            if j == 1:
                # Equality by formula. Cross-check the enclosure.
                assert (pred - eta).encloses_zero()
                limiting += [abs(m - eta) for m in marks(n, k, j)]
            else:
                margins += [(pred - m).abs_max() for m in marks(n, k, j)]
            f, e = local(v, sensors[j], OBS[n][j][k]['peaks'])
            plane += f
            sphere += e
    assert (len(plane), len(sphere), len(margins), len(limiting)) == (72, 72, 8, 8)
    assert max(margins) < 2 and max(limiting) == 2 and limiting.count(2) == 4
    assert max(plane + sphere) < F(1, 2)
    # Since radial motion is monotone and each vertical coordinate
    # is affine, triangle bounds suffice throughout both segments.
    lo, hi = min(x.a for x in radii) - 281, max(x.b for x in radii) + 281
    z0, z1 = min(x.a for x in z), max(x.b for x in z)
    assert 100 < lo <= hi < 2500 and 40 < z0 <= z1 < 828
    print(f'gap={gap} ms, half sample')
    print('speed', low(speed.a, 17), up(speed.b, 17))
    print('max plane sphere (samples), max 384 mark residual in ms, 705 exact',
          up(max(plane)), up(max(sphere)), up(max(margins)), max(limiting))
    print('range envelope m', low(lo), up(hi), 'height m', low(z0), up(z1))
    obstruction(gap, A, B)
    near(gap, sensors, C, obj['near'])
    return nodes


def obstruction(gap, A, B):
    """Post hoc quarter-sample lower bound from the 705 base arm."""
    def view(n, k):
        return [p[0] for p in OBS[n][1][k]['peaks']]
    assert min(view('1', 1)) == 37 and max(view('3', 0)) == 45
    # Y1 must have spherical delay <= p, Y3 planar delay >= p in metres.
    p = F(41, 16)*F(3, 32)
    inst = OBS['instruments'][1]
    d2 = sum((row[0]*F(inst['mm'][0], 1000))**2 for row in inst['matrix'])
    dlo, dhi = F('0.486'), F('0.488')
    assert p*p < dlo*dlo <= d2 <= dhi*dhi
    v = {50: F('5.1818705'), 15: F('3.8817726')}[gap]
    x = v/1500
    L, U = A/(1 + x) + 2*gap, B/(1 - x)
    assert L <= U and (1 - x*x)*L > B
    # Compare two bounds on the squared length less squared range change.
    ceiling = F(9, 4)*((x*L)**2 - (L - B)**2)
    floor = ((dlo*dlo - p*p)/(2*dhi))**2 * 100/(100 + v*U/1000)
    assert 0 < ceiling < floor
    print("quarter sample, impossible through", low(v, 7), "m/s",
          "allowance <=", up(ceiling), "required >=", low(floor), "m^2")


def near(gap, sensors, C, obj):
    """Use the literal decimal positions and times, same yaw and clock."""
    q, t = obj['points'], obj['times']
    assert obj['pattern'] == '--' and len(q) == len(t) == 4
    assert t[0] - t[1] > gap and t[2] - t[3] > gap
    # Segment endpoints bound height and maximum norm by convexity.
    # Both stations are on y=0. Positive y is a lower bound on range.
    assert all(y > 100 and 40 < z < 828 for x, y, z in q)
    plane, sphere, time = [], [], []
    for (n, k), pos, emit in zip(product(('1', '3'), (0, 1)), q, t, strict=True):
        for j in (0, 1):
            v = (I(pos[0] - 281*j), I(pos[1]), I(pos[2]))
            r = norm(v)
            assert r.b < 2500
            pred = emit + r*2/3 + j*C
            time += [(pred - m).abs_max() for m in marks(n, k, j)]
            f, e = local(v, sensors[j], OBS[n][j][k]['peaks'])
            plane += f
            sphere += e
    assert len(time) == 16 and len(plane) == len(sphere) == 72
    assert max(time) < 2 and max(plane + sphere) < F(1, 4)
    speeds = []
    for a, b in ((0, 3), (1, 2)):
        dt = t[b] - t[a]
        assert dt > 0
        ds2 = sum((x - y)**2 for x, y in zip(q[a], q[b], strict=True))
        speeds.append(I(ds2*10**6/(dt*dt)).sqrt().b)
    assert max(speeds) < {50: F('5.181876'), 15: F('3.881778')}[gap]
    print('quarter sample, speeds at most', *(up(v, 12) for v in speeds))
    print('max plane sphere (samples), max mark residual in ms',
          *(up(max(values), 14) for values in (plane, sphere, time)))


if __name__ == '__main__':
    verify(50)
    verify(15)
