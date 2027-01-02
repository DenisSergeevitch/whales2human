"""Issue forecasts using only the samples available at each decision."""

import hashlib
import io
import math
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings as r
import waveform as w

MS, FS = w.MS, w.FS

LAG = 60
LEFT = 4 * MS
RIGHT = 300
WAIT = 3 * MS
QUIET = 510 * MS
OLD = 1500 * MS
STEP = 250 * MS
EDGE = 230
BOTTOM = 10**1.6
MIN_CONTRAST = 10**0.6


@dataclass(frozen=True)
class Atom:
    t: int
    power: float
    sound: np.ndarray


@njit
def filter_candidates(z, start, stop, minimum):
    kept = []
    for i in range(start, stop):
        if z[i] < minimum or z[i] <= z[i - 1] or z[i] < z[i + 1]:
            continue
        if np.max(z[i - LEFT : i]) >= z[i] or np.max(z[i + 1 : i + RIGHT + 1]) > z[i]:
            continue
        if z[i] < MIN_CONTRAST * np.max(z[i - 10 * MS - RIGHT : i - 10 * MS + RIGHT + 1]):
            continue
        kept.append(i)
    return kept


def packet_at(x, p):
    """Filter the signed-cosine packet using only data before p + WAIT.

    With the full positive lag, the last output sample is at p + 419.
    Its symmetric FIR would read to p + 619. Give the unavailable
    20 input samples zero weight, even in the middle of a batch.
    """
    half = len(w.FIR) // 2
    start = p - w.PRE - LAG - half
    stop = p + WAIT
    padded = np.zeros(w.PACK + 2 * LAG + 2 * half)
    if start < 0 or stop > len(x):
        raise ValueError("truncated packet")
    padded[: stop - start] = x[start:stop]
    return np.convolve(padded, w.FIR, mode="valid")


def pressure(x, *, batch=24):
    """Use only the specified kernel support. Recompute chunk margins, never pad an interior point."""
    if x.ndim != 1 or x.dtype != np.int16 or batch < 1:
        raise ValueError("one pressure channel or bad batch size")
    # We read overlapping segments for efficiency. Each calculation has finite support.
    stop = len(x) - WAIT + 1
    for start in range(OLD, stop, batch * STEP):
        end = min(start + batch * STEP, stop)
        lo = start - 1050 * MS - EDGE
        hi = end - 1 + WAIT
        y = np.convolve(x[lo:hi].astype(float), w.FIR, mode="same")
        z = np.convolve(y * y, w.ENERGY, mode="same")
        for t in range(start, end, STEP):
            idx = t - lo
            baseline = float(np.median(z[idx - 1050 * MS : idx - 50 * MS : MS]))
            if baseline <= 0:
                continue
            accepted = filter_candidates(z, idx, min(t + STEP, end) - lo, BOTTOM * baseline)
            for i in accepted:
                packet = packet_at(x, i + lo)
                assert len(packet) == w.PACK + 2 * LAG
                yield Atom(i + lo, float(z[i]), packet)


def similar(who, candidate):
    x = who.sound[LAG:-LAG]
    y = candidate.sound
    dots = np.correlate(y, x, "valid")
    # All lagged snippet energies with the same window convention.
    e = np.sum(x * x) * np.convolve(y * y, np.ones(w.PACK), mode="valid")
    return float(np.max(np.divide(dots, np.sqrt(e), out=np.zeros_like(e), where=e > 0)))


def win(active, now):
    options = []
    for j, seq in enumerate(active):
        gap = now.t - seq[-1].t
        if not 35 * MS <= gap <= OLD:
            continue
        if abs(10 * math.log10(now.power / seq[-1].power)) > 9:
            continue
        same = similar(seq[-1], now)
        if same >= 0.55 and (len(seq) == 1 or similar(seq[0], now) >= 0.50):
            options.append((-len(seq), -same, seq[0].t, j))
    return min(options)[3] if options else None


def group(items):
    trains = []
    resume = 0
    last = -1
    for q in items:
        if q.t <= last:
            raise ValueError("pressure must be in strict chronological order")
        last = q.t
        if q.t < resume:
            continue
        trains = [z for z in trains if q.t - z[-1].t <= OLD]
        j = win(trains, q)
        if j is None:
            trains.append([q])
            continue
        trains[j].append(q)
        if len(trains[j]) == 4:
            yield tuple(x.t for x in trains[j])
            trains = []
            resume = q.t + QUIET


def scan(raw, *, batch=24):
    times = []

    def stream():
        for q in pressure(raw, batch=batch):
            times.append(q.t)
            yield q

    groups = tuple(group(stream()))
    return tuple(times), groups


def verify(raw, times, groups):
    if not groups:
        return
    t = groups[0][-1]
    reference = tuple(q for q in times if q <= t)
    clipped = raw[: t + WAIT]
    poison = np.empty(50 * MS, raw.dtype)
    poison[::2], poison[1::2] = 32767, -32768
    for signal in [clipped, np.concatenate([clipped, poison])]:
        visible, openings = scan(signal, batch=11)
        assert reference == tuple(q for q in visible if q <= t)
        assert groups[:1] == tuple(q for q in openings if q[-1] <= t)


def open_prefix(raw, times, *, verify=False):
    """Recreate the learned gate from only local pressure at the decision."""
    if times[0] < OLD or times[-1] + WAIT > len(raw):
        raise ValueError("truncated")
    tag = w.WavePrefix(0, times[0], tuple(t - times[0] for t in times), times[0] - w.BASE)
    result = w.sealed(raw, tag, True, verify)
    assert tag.marks == result[0].ticks
    return result


@dataclass(frozen=True)
class Field:
    name: str
    ocean: str
    station: str
    file: str
    week: str
    section: int
    left: int
    right: int
    masked: tuple

    def touches(self, t):
        lo, hi = t[0] + self.left - OLD, t[-1] + self.left + QUIET
        return any(a < hi and b > lo for a, b in self.masked)

    def label(self):
        return " ".join(
            map(
                str,
                (self.name, self.ocean, self.station, self.file, self.week, self.section, self.left, self.right),
            )
        )


def predicted(raw, times, verify):
    if times[-1] + QUIET > len(raw):
        return "no-future", {}
    origin, calls = open_prefix(raw, times, verify=verify)
    return w.line(origin, calls), calls


def fast(times):
    return int(max(v - u for u, v in pairwise(times)) <= 500 * MS)


def opening(src, raw, times, verify=True):
    description, calls = predicted(raw, times, verify)
    return " ".join(map(str, (src.section, *times, int(src.touches(times)), fast(times), description))), calls


def enroll(src, raw):
    if len(raw) != src.right - src.left:
        raise ValueError("bad span")
    instants, groups = scan(raw)
    verify(raw, instants, groups)
    rows = []
    counts = Counter()
    for t in groups:
        label, calls = opening(src, raw, t)
        rows.append(label)
        part = "near" if src.touches(t) else "outside"
        counts[part, "all"] += 1
        counts[part, "no-future"] += int(t[-1] + QUIET > len(raw))
        counts[part, "good"] += bool(calls)
        counts[part, "fast"] += fast(t)
        for key in w.BANDS:
            counts[part, key] += int(calls.get(key) is not None)
    return rows, len(instants), counts


def manifest(entries):
    scopes = {}
    total = Counter()
    f = io.StringIO()
    print("segment name ocean deployment file week region samples start end, candidates groups", file=f)
    print("series region four ticks relative to region, excluded fast, gate and delay forecasts", file=f)
    for src, raw in entries:
        rows, n, sums = enroll(src, raw)
        scopes.setdefault(src.ocean, Counter()).update(sums)
        total.update(sums)
        print("segment", src.label(), n, len(rows), file=f)
        for row in rows:
            print("series", row, file=f)
    for scope, counts in [*sorted(scopes.items()), ("total", total)]:
        for group in ("near", "outside"):
            print(
                "summary",
                scope,
                group,
                *(f"{key}={counts[group, key]}" for key in ("all", "fast", "no-future", "good", "short", "long")),
                file=f,
            )
    payload = f.getvalue()
    return payload + "sealed " + hashlib.sha256(payload.encode()).hexdigest() + "\n"


def sources(dirs):
    j = 0
    for item, unit, pieces in r.units(*dirs):
        x = r.samples(unit, dirs[1])
        for lo, hi in pieces:
            field = Field("transfer", item.ocean, item.station, item.key.split("/")[-1], item.week, j, lo, hi, ())
            yield field, x[lo - unit.part.start : hi - unit.part.start]
            j += 1
        del x


if __name__ == "__main__":
    print(manifest(sources(r.folders())), end="")
