"""Direct propagation witnesses, using rational cubic positions and a Bernstein distance proof."""

import json
import sys
from fractions import Fraction as F
from math import ceil, comb, isqrt
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import itertools

import observations as obs

MICRO = 10**6
C = 1500


def diff(x, y):
    return tuple(a - b for a, b in zip(x, y, strict=True))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def size(x):
    return dot(x, x)


def sqrt_interval(x):
    """Enclose a distance to one picometre. x has units m^2."""
    n = 10**12
    a = isqrt(x * n * n // 1)
    return F(a, n), F(a + 1, n)


def nonnegative(coef, depth=16):
    """Sufficient positivity of a scalar Bernstein polynomial on the whole unit interval."""
    if min(coef) >= 0:
        return True
    if min(coef[0], coef[-1]) < 0 or depth == 0:
        return False
    # de Casteljau at 1/2, using a common power of two within each half
    left, right = [], []
    while coef:
        left.append(coef[0] << (len(coef) - 1))
        right.append(coef[-1] << (len(coef) - 1))
        coef = [a + b for a, b in itertools.pairwise(coef)]
    return nonnegative(left, depth - 1) and nonnegative(right[::-1], depth - 1)


def spacing(rows, unit=MICRO):
    # Bernstein vector coefficients of 6 times the relative cubic in the control unit.
    weights = ((1, 4, 1, 0), (0, 4, 2, 0), (0, 2, 4, 0), (0, 1, 4, 1))
    v = [tuple(dot(w, axis) for axis in zip(*rows, strict=True)) for w in weights]
    coef = []
    for k in range(7):
        total = sum(comb(3, i) * comb(3, k - i) * dot(v[i], v[k - i]) for i in range(4) if 0 <= k - i <= 3)
        # 60 is a multiple of all degree-six binomials.
        coef.append((60 // comb(6, k)) * total - 60 * (6 * 4 * unit) ** 2)
    return nonnegative(coef)


def controls(row):
    assert all(type(u) is int for u in row)
    if len(row) == 4:
        x, y, a, b = row
        return (-x, -y, a), (x, y, b)
    assert len(row) == 6
    return tuple(row[:3]), tuple(row[3:])


class Tracks:
    def __init__(self, source, pressure, shift=F(0)):
        assert type(source["step"]) is int and source["step"] > 0
        self.h = h = F(source["step"], 1000)
        assert type(source["offset_um"]) is int and source["offset_um"] > 0
        self.d = F(source["offset_um"], MICRO)
        self.shift = shift
        self.error = F(source["adjustment_us"]) / MICRO
        assert F(0) < self.error < obs.TOL and source["echo"] is False
        times = [[(t + s * shift, z) for t, z in series] for s, series in enumerate(pressure)]
        self.first = min(part[0][0] // h for part in times)
        self.last = max(part[-1][0] // h for part in times)
        assert ("controls_um" in source) != ("controls_nm" in source)
        key = "controls_nm" if "controls_nm" in source else "controls_um"
        self.unit = 10**9 if key == "controls_nm" else MICRO
        rows = [controls(row) for row in source[key]]
        assert len(rows) == self.last - self.first + 4
        self.rows = rows
        assert all(min(a[2], b[2]) > 0 for a, b in rows), "surface"
        rel = [diff(b, a) for a, b in rows]
        self.max_sep = F(max(map(size, rel)), self.unit**2)
        assert self.max_sep <= 400, "upper spacing"
        assert all(spacing(rel[i : i + 4], self.unit) for i in range(len(rel) - 3)), "lower spacing"
        self.motion = [F(0), F(0)]
        self.depth = F(0)
        for side, vector in enumerate(zip(*rows, strict=True)):
            for j, limit in enumerate((5, 2)):
                vector = [diff(b, a) for a, b in itertools.pairwise(vector)]
                mx = F(max(map(size, vector)), self.unit**2) / h ** (2 * j + 2)
                assert mx <= limit**2, ("motion", side, j, mx)
                self.motion[j] = max(self.motion[j], mx)
            self.depth = max(self.depth, max(abs(self.at(t, side)[2] - z) for t, z in times[side]))
        assert self.depth <= 1, "pressure"

    def at(self, t, side):
        k = t // self.h
        assert self.first <= k <= self.last
        i = k - self.first
        u = t / self.h - k
        r, m = u.numerator, u.denominator
        weights = [
            (m - r) ** 3,
            4 * m**3 - 6 * r * r * m + 3 * r**3,
            m**3 + 3 * r * m * m + 3 * r * r * m - 3 * r**3,
            r**3,
        ]
        xyz = (row[side] for row in self.rows[i : i + 4])
        return tuple(F(dot(weights, v), 6 * self.unit * m**3) for v in zip(*xyz, strict=True))

    def point(self, e):
        x, y, z = self.at(e, 0)
        return x + self.d, y, z

    def endpoint(self, mark, sign):
        t = mark.when(sign * self.error) + mark.side * self.shift
        rx = self.at(t, mark.side)
        trial = t - self.d / C
        for _ in range(7):
            trial = t - sqrt_interval(size(diff(rx, self.point(trial))))[0] / C
        return t, rx, trial

    def attached(self, p):
        win = [[self.endpoint(x, s) for x in (p.a, p.b)] for s in (-1, 1)]
        a = max(x[2] for x in win[0])
        b = min(x[2] for x in win[1])
        e = F(round((a + b) * 10**12 / 2), 10**12)
        src = self.point(e)
        margins = []
        for sign, end in zip((-1, 1), win, strict=True):
            for t, rx, _ in end:
                lo, hi = sqrt_interval(size(diff(rx, src)))
                margins.append(lo - C * (t - e) if sign < 0 else C * (t - e) - hi)
        assert min(margins) > 0, ("arrival bracket", p.a.line, p.a.index, min(margins))
        return (e, e), min(margins)

    def free(self, p):
        a, b = p.a.when(), p.b.when() + self.shift
        adj = max(-self.error, min(self.error, (a - b) / (1 + obs.RATE)))
        a -= adj
        b += obs.RATE * adj
        low, high = sqrt_interval(size(diff(self.at(b, 1), self.at(a, 0))))
        gap = C * (b - a)
        assert low > abs(gap), ("direct range", p.a.line, p.a.index)
        return (a - (high - gap) / (2 * C), a - (low - gap) / (2 * C)), low - abs(gap)


def verify(pairs, pressure, source, shift=F(0), omit139=False, show=False, extra=()):
    if not __debug__:
        raise RuntimeError("Run without -O")
    assert F(source.get("b_shift_us", 0)) / MICRO == shift
    track = Tracks(source, pressure, shift)
    times = []
    checks = [[], []]
    combined = [*pairs, *extra]
    assert len({p.a for p in combined}) == len({p.b for p in combined}) == len(combined)
    for j, p in enumerate(combined):
        if j == 139 and omit139:
            assert not p.credited and p.a.line == 2186 and p.b.line == 2473
            continue
        interval, margin = (track.attached if p.credited else track.free)(p)
        checks[int(p.credited)].append(margin)
        times.append(interval)
    times.sort()
    assert len(times) == 226 - int(omit139) + len(extra)
    assert len(checks[1]) == 70 + sum(x.credited for x in extra)
    assert times[0][0] >= track.first * track.h and times[-1][1] < (track.last + 1) * track.h
    gap = min(b[0] - a[1] for a, b in itertools.pairwise(times))
    assert gap > 0, "distinct"
    if show:
        print("offset um", track.d * MICRO, "B clock shift us", shift * MICRO, "omit139", omit139)
        print("pairs", len(times), "same point", len(checks[1]), "error us", track.error * MICRO)
        print(
            "minimum gap ns",
            gap * 10**9 // 1,
            "min residuals nm free and attached",
            *(min(c) * 10**9 // 1 for c in checks),
        )
        print(
            "maxima speed um/s, acceleration um/s2, spacing um",
            *(ceil(MICRO * sqrt_interval(v)[1]) for v in [*track.motion, track.max_sep]),
        )
        print(
            "spacing >= 4 m, depths", sum(map(len, pressure)), "maximum depth error um", ceil(track.depth * MICRO)
        )
    return track


def run(data, prh):
    pairs = obs.read(data)
    pressure = obs.depths(prh, pairs)
    for name, radius, shift, omit in [
        ("fine", 3215990, 0, False),
        ("independent", 3204591, 0, False),
        ("narrow", 3202075, 0, False),
        ("delete", 3200000, 0, True),
        ("shift", 3200000, 5, False),
    ]:
        print(name)
        source = json.loads((BASE / f"{name}.json").read_text())
        assert source["offset_um"] == radius
        verify(pairs, pressure, source, F(shift, MICRO), omit, True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
