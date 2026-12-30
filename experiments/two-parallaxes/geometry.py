"""From six quantized lag picks to certified angular cells. Only Python stdlib.

All trigonometric output is bracketed with rational numbers. Floating point
only proposes a millidegree cell. Both edges must pass an exact sign test.
"""

import csv
import hashlib
import math
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from pathlib import Path


def atan_bounds(n):
    # Alternating expansion for arctan(1/n).
    a = sum(F((-1) ** j, (2 * j + 1) * n ** (2 * j + 1)) for j in range(16))
    return a, a + F(1, 33 * n**33)


p, q = atan_bounds(5)
r, s = atan_bounds(239)
SCALE = 10**18
# Machin. A slightly wider, short rational bracket keeps denominators small.
PL, PU = F(3141592653589793238, SCALE), F(3141592653589793239, SCALE)
assert PL < 16 * p - 4 * s <= 16 * q - 4 * r < PU


@dataclass(frozen=True)
class Cell:
    lo: F
    hi: F

    def __post_init__(self):
        assert self.lo <= self.hi

    def __add__(self, other):
        o = box(other)
        return Cell(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Cell(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        o = box(other)
        corners = [x * y for x in (self.lo, self.hi) for y in (o.lo, o.hi)]
        return Cell(min(corners), max(corners))

    __rmul__ = __mul__

    def mid(self):
        return float((self.lo + self.hi) / 2)


def box(x):
    if isinstance(x, Cell):
        return x
    assert isinstance(x, (int, F))
    return Cell(F(x), F(x))


@cache
def sine(t):
    """Sine at a signed integer millidegree. Last retained term j=9 is negative."""
    assert type(t) is int
    if t < 0 or t >= 360000:
        return sine(t % 360000)
    if t > 180000:
        return -sine(t - 180000)
    if t > 90000:
        return sine(180000 - t)
    if t in (0, 90000):
        return box(t // 90000)
    x = PL * t / 180000
    term = x
    y = term
    for k in range(1, 10):
        term *= -x * x / ((2 * k) * (2 * k + 1))
        y += term
    z = y - term * x * x / (20 * 21) + (PU - PL) * t / 180000
    n = 10**14
    return Cell(F(math.floor(y * n), n), F(math.ceil(z * n), n))


def cosine(t):
    return sine(90000 - t)


def to_mdeg(x):
    return math.degrees(x) * 1000


def bearing_cell(x, y):
    # Benchmarked rows lie strictly in the upper half plane. No wrap ambiguity.
    assert y.lo > 0
    k = math.floor(to_mdeg(math.atan2(y.mid(), x.mid())))
    assert 0 <= k < 180000
    assert (y * cosine(k) - x * sine(k)).lo > 0
    assert (y * cosine(k + 1) - x * sine(k + 1)).hi < 0
    return k


def elevation_cell(h, norm2):
    v = h * h
    k = math.floor(to_mdeg(math.asin(math.sqrt(v.mid() / norm2))))
    assert 0 <= k < 30000
    assert sine(k).hi ** 2 * norm2 < v.lo
    assert sine(k + 1).lo ** 2 * norm2 > v.hi
    return k


def potential(lags, arms):
    # Solve equal-weight complete-graph differences by the graph Laplacian.
    # p_j = 4*V_j - sum(V). Vector a is the unnormalized direction
    # multiplied by the same positive constant in all three coordinates.
    p = [0] * 4
    for (i, j), lag in zip(combinations(range(4), 2), lags, strict=True):
        p[j] += lag
        p[i] -= lag
    ax, ay, az = arms
    x, y, z = (p[1] - p[2]) * ay * az, (p[3] - p[2]) * ax * az, (p[0] - p[2]) * ax * ay
    scale = F(1500000, 4 * 16 * 16000 * ax * ay * az)
    sq = (x * x + y * y + z * z) * scale * scale
    assert F(88, 100) ** 2 < sq < F(112, 100) ** 2
    residual = sum(
        (p[j] - p[i] - 4 * t) ** 2
        for (i, j), t in zip(combinations(range(4), 2), lags, strict=True)
    )
    assert residual <= 6 * 32**2
    return x, y, z


@dataclass(frozen=True)
class Ray:
    key: str
    beta: int  # interior angle to other station is in (beta,beta+1)
    height: int  # absolute elevation in (height,height+1)
    az: int  # signed frame, measured from 384 -> 705
    x: Cell
    y: Cell
    shift: int
    up: int


def recover(row):
    def values(keys):
        return [int(row[k]) for k in keys.split()]

    d, yaw, lean, toward = values("station yaw10 lean10 toward10")
    lags = values("d12 d13 d14 d23 d24 d34")
    assert d in (384, 705) and max(map(abs, lags)) <= 144
    x, y, z = potential(lags, values("armx_mm army_mm armz_mm"))
    u = cosine(toward * 100) * sine(lean * 100)
    v = sine(toward * 100) * sine(lean * 100)
    w = cosine(lean * 100)
    assert (u * u).hi < 1
    # Level the tilted lander. Drop a common positive horizontal denominator.
    h = x * u + y * v + z * w
    a = x - u * h
    b = y * w - z * v
    angle = yaw * 100
    P, Q = a * cosine(angle) + b * sine(angle), b * cosine(angle) - a * sine(angle)
    az = bearing_cell(P, Q)
    el = elevation_cell(h, x * x + y * y + z * z)
    beta = az if d == 384 else 179999 - az
    shift = int(row["tick_delta"])
    assert abs(shift) <= 32 and (row["tag"] == "P" or shift == 0)
    assert h.lo > 0 or h.hi < 0
    return Ray(row["tag"], beta, el, az, P, Q, shift, 1 if h.lo > 0 else -1)


@cache
def separation(a, b):
    cross = a.x * b.y - a.y * b.x
    assert cross.lo > 0 or cross.hi < 0
    return bearing_cell(a.x * b.x + a.y * b.y, cross if cross.lo > 0 else -cross)


DIGEST = "54292687bc989856ef8a7d418930569dabc6455dbc8849bc357b5db7b8ec30e9"


def load_picks(path):
    digest = hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != DIGEST:
        raise ValueError("Lag table differs from the archived reconstruction")
    with open(path, newline="") as f:
        out = {}
        for row in csv.DictReader(f):
            r = recover(row)
            key = (int(row["case"]), int(row["station"]), row["role"])
            grp = out.setdefault(key, {})
            assert r.key not in grp
            grp[r.key] = r
    assert set(out) == {(i, d, w) for i in (9, 18) for d in (384, 705) for w in "AB"}
    assert all({"B24", "B48", "P"} <= set(g) for g in out.values())
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data = load_picks(Path(__file__).with_name("lags.csv"))
    for k, rs in data.items():
        print(*k, " ".join(f"{r.key} {r.az}/{r.height}" for r in rs.values()))
