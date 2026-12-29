"""Local waveform gate and prediction of the delay after the fourth primary."""

import math
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from itertools import combinations, product
from statistics import mean

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

FS = 200_000
MS = 200
RADIUS = 4 * MS
PRE = 120
PACK = 480

BEFORE = 1055 * MS
MARGIN = 15 * MS
WIDTH = 300
FIR = signal.firwin(401, [2000, 18000], pass_zero=False, fs=FS, window="hann")
ENERGY = np.full(61, 1 / 61)


@dataclass(frozen=True)
class WavePrefix:
    line: int
    at: int
    marks: tuple
    from_sample: int

    @property
    def end(self):
        return self.at + self.marks[-1] + MARGIN


@dataclass(frozen=True)
class Band:
    sound: np.ndarray
    energy: np.ndarray
    noise: float


@dataclass(frozen=True)
class Reading:
    point: int
    db: float
    contrast: float

    @property
    def ok(self):
        return self.db >= 12 and self.contrast >= 6


@dataclass(frozen=True)
class First:
    line: int
    heard: tuple
    rails: int
    noise: float

    @property
    def good(self):
        return all(v.ok for v in self.heard)

    @property
    def ticks(self):
        return tuple(v.point for v in self.heard)


def frequency(x):
    assert x.ndim == 1 and len(x) > BEFORE
    y = np.convolve(x.astype(float), FIR, mode="same")
    z = np.convolve(y * y, ENERGY, mode="same")
    base = float(np.median(z[BEFORE - 1050 * MS : BEFORE - 50 * MS : MS]))
    if base <= 0:
        raise ValueError("silent background")
    return Band(y, z, base)


def intensity(band, t, w):
    i = BEFORE + t - w
    j = BEFORE + t + w + 1
    if i < 230 or j + 230 > len(band.energy):
        raise ValueError("window extends beyond filter support")
    peak = i + int(np.argmax(band.energy[i:j]))
    db = 10 * math.log10(max(1e-30, float(band.energy[peak]) / band.noise))
    return peak - BEFORE, db


def estimate(band, t, w):
    point, level = intensity(band, t, w)
    controls = [intensity(band, t + offset, w)[1] for offset in (-10 * MS, 10 * MS)]
    return Reading(point, level, level - max(controls))


def compact(y):
    return " ".join(f"{u:.6f}" for u in y)


def best_lag(y, source, at, d):
    # Signed, normalized dot products of 2.4 ms snippets.
    a = y[source - PRE : source - PRE + PACK]
    b = y[at - PRE - d : at - PRE + PACK + d]
    if len(a) != PACK or len(b) != PACK + 2 * d:
        raise ValueError("outside waveform")
    u = np.correlate(b, a, mode="valid")
    v = np.convolve(b * b, np.ones(PACK), mode="valid") * np.sum(a * a)
    r = np.divide(u, np.sqrt(v), out=np.zeros_like(u), where=v > 0)
    j = int(np.argmax(r))
    return float(r[j]), j - d


def centers(power, low, high):
    if low < RADIUS or high + RADIUS >= len(power):
        raise ValueError("outside search support")
    x = power[low - RADIUS : high + RADIUS + 1]
    # Only *centres* suppress one another. At exactly 4 ms both can survive.
    # A plateau has a single centre, its first sample.
    local = np.full(len(x), -np.inf)
    local[1:-1] = np.where((x[1:-1] > x[:-2]) & (x[1:-1] >= x[2:]), x[1:-1], -np.inf)
    near = maximum_filter1d(local, size=2 * RADIUS - 1, mode="constant", cval=-np.inf)
    ids = np.flatnonzero((local[RADIUS:-RADIUS] == near[RADIUS:-RADIUS]) & (local[RADIUS:-RADIUS] > 0)) + RADIUS
    return [low + int(i) - RADIUS for i in ids if not np.any(local[i - RADIUS + 1 : i] == local[i])]


@dataclass(frozen=True)
class Pulse:
    t: int
    db: float


@dataclass(frozen=True)
class Peaks:
    times: tuple
    items: tuple

    def inside(self, lo, hi):
        i = bisect_left(self.times, lo)
        return self.items[i : bisect_right(self.times, hi, lo=i)]


@dataclass(frozen=True)
class Satellite:
    j: int
    t: int
    delay: int
    gain: float


@dataclass(frozen=True)
class Call:
    train: tuple
    minimum: float

    @property
    def delay(self):
        ticks = [q.delay for q in self.train]
        return (min(ticks) + max(ticks)) // 2

    @property
    def template(self):
        return self.train[0].t

    @property
    def gain(self):
        return mean(x.gain for x in self.train)

    def ranking(self):
        delays = [q.delay for q in self.train]
        levels = [q.gain for q in self.train]
        return (
            -len(delays),
            -self.minimum,
            max(delays) - min(delays),
            max(levels) - min(levels),
            sum(delays),
            tuple((x.j, x.t) for x in self.train),
        )


def similarity(band, a, c):
    return best_lag(band.sound, BASE + a, BASE + c, 60)[0]


def catalog(band, lo, hi, exclude=(), *, min_db=12):
    if lo > hi:
        return Peaks((), ())
    if lo + BASE < RADIUS + 230 or hi + BASE + RADIUS + 230 >= len(band.energy):
        raise ValueError("unobserved flank")
    found = []
    for i in centers(band.energy, BASE + lo, BASE + hi):
        if any(abs(i - BASE - t) < RADIUS for t in exclude):
            continue
        db = 10 * math.log10(float(band.energy[i]) / band.noise)
        if db >= min_db:
            found.append(Pulse(i - BASE, db))
    return Peaks(tuple(p.t for p in found), tuple(found))


def options(pool, *, max_span=2 * MS, max_gain=3):
    # Enumerate every 2- and 3-way choice with distinct bases and distinct peaks.
    for i, x in enumerate(pool):
        near = {k: [] for k in range(1, 4) if k != x.j}
        for z in pool[i + 1 :]:
            if z.delay - x.delay > max_span:
                break
            if z.j != x.j and x.t != z.t and abs(x.gain - z.gain) <= max_gain:
                near[z.j].append(z)
                yield tuple(sorted([x, z], key=lambda item: item.j))
        for y, z in product(*near.values()):
            if y.t != z.t and abs(y.gain - z.gain) <= max_gain:
                yield tuple(sorted([x, y, z], key=lambda item: item.j))


def tag_line(i, first, issued):
    parts = [str(i), str(first.ticks[-1])]
    if issued is None:
        return " ".join([*parts, "-"])
    spec = [str(issued.delay), str(issued.template), f"{issued.gain:.7f}", f"{issued.minimum:.7f}"]
    train = [f"{x.j}/{x.t}/{x.delay}/{x.gain:.7f}" for x in issued.train]
    return " ".join([*parts, *spec, *train])


BASE = BEFORE
BANDS = {"short": (6 * MS, 30 * MS - 1), "long": (30 * MS, 200 * MS)}
TOL = 80


def drift(x, y, t):
    # Least squares with integer time products and ties-to-even rounding.
    n = len(x)
    xx = sum(int(u) ** 2 for u in x)
    xy = sum(int(u) * int(v) for u, v in zip(x, y, strict=True))
    sx, sy = sum(map(int, x)), sum(map(int, y))
    den = n * xx - sx * sx
    if den <= 0:
        raise ValueError("unidentifiable delay line")
    return round(((xx * sy - sx * xy) + (n * xy - sx * sy) * t) / den)


def extended(call, first):
    if call is None or len(call.train) < 3:
        return None
    return drift([first.ticks[q.j - 1] for q in call.train], [q.delay for q in call.train], first.ticks[-1])


def choose(points, first, band, limits):
    low, high = limits
    pool = []
    for j, item in enumerate(first.heard[:3], 1):
        for p in points.inside(item.point + low, item.point + high):
            if -20 <= p.db - item.db <= 9:
                pool.append(Satellite(j, p.t, p.t - item.point, p.db - item.db))
    pool.sort(key=lambda q: (q.delay, q.j, q.t))
    valid = []
    for train in options(pool, max_span=2 * TOL, max_gain=6):
        sim = min(similarity(band, x.t, y.t) for x, y in combinations(train, 2))
        if sim >= 0.55:
            valid.append(Call(train, sim))
    return min(valid, key=Call.ranking, default=None)


def fourth(band, t):
    p, db = intensity(band, t, WIDTH)
    earlier = intensity(band, t - 10 * MS, WIDTH)[1]
    return Reading(p, db, db - earlier)


def gate(raw, marks, number, early):
    cut = BASE + marks[-1] + (3 * MS if early else MARGIN)
    if cut > len(raw):
        raise ValueError("truncated")
    clipped = raw[:cut]
    band = frequency(clipped)
    before = tuple(estimate(band, t, WIDTH) for t in marks[:3])
    last = fourth(band, marks[-1]) if early else estimate(band, marks[-1], WIDTH)
    rails = int(np.sum((clipped == 32767) | (clipped == -32768)))
    origin = First(number, (*before, last), rails, band.noise)
    if not origin.good:
        return origin, {}
    points = catalog(band, origin.ticks[0] + 6 * MS, origin.ticks[-1] - 6 * MS, origin.ticks, min_db=6)
    return origin, {name: choose(points, origin, band, bounds) for name, bounds in BANDS.items()}


def sealed(raw, tag, early, replace):
    cut = tag.at + tag.marks[-1] + (3 * MS if early else MARGIN)
    signal = raw[tag.from_sample : cut]
    result = gate(signal, tag.marks, tag.line, early)
    if replace:
        suffix = np.empty(510 * MS, signal.dtype)
        suffix[::2], suffix[1::2] = 32767, -32768
        assert gate(np.concatenate((signal, suffix)), tag.marks, tag.line, early) == result
    return result


def line(origin, calls):
    out = [str(origin.line), str(int(origin.good)), *map(str, origin.ticks)]
    for name, q in calls.items():
        drift_guess = extended(q, origin)
        out += [
            name,
            tag_line(origin.line, origin, q).split(" ", 2)[2],
            "linear",
            str(drift_guess) if drift_guess is not None else "-",
        ]
    return " ".join(out)
