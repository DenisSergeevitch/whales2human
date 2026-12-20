"""Fix a forecast from past marks, then find the first spatially compatible return."""

import itertools
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import dist
from statistics import median
from typing import NamedTuple

from signals import Feature, Mark, Recording


class Gates(NamedTuple):
    inner: float
    span: float
    outer: float
    separation: float
    second: float


ARRAY = Gates(12, 16, 22, 80, 55)  # µs/m
IPI = Gates(0.12, 0.18, 0.20, 0.55, 0.35)  # ms
BUOY = Gates(0.105, 0.14, 0.18, 0.36, 0.28)  # chord length


def distance(x, y):
    return dist(x, y) if isinstance(x, tuple) else abs(x - y)


def coords(x):
    return x if isinstance(x, tuple) else (x,)


class History(NamedTuple):
    index: int
    marks: tuple[Mark, ...]
    gaps: tuple[float, ...]
    period: float
    second: Feature

    @property
    def end(self):
        return self.marks[-1]


@dataclass
class Case:
    rec: Recording
    b: History
    a: History
    offset: float
    density: int
    status: str = "unresolved"
    target: Mark | None = None

    @property
    def phase(self):
        return (self.a.end.time + self.offset - self.b.end.time) / self.b.period

    @property
    def issue(self):
        return self.b.end.time + 0.75 * self.b.period + 0.050

    @property
    def correction(self):
        return 0.10 * (self.phase - 0.5) * self.b.period

    @property
    def projected(self):
        # Predict the time of A from the three A pulses BEFORE the cue.
        prior = self.a.marks[-2].time + sum(self.a.gaps[:2]) / 2
        return 0.10 * (prior + self.offset - self.b.end.time - self.b.period / 2)

    @property
    def outcome(self):
        return self.target.time - self.b.end.time

    def features(self):
        p = self.b.period
        a, b = self.a, self.b
        return [
            p,
            *(gap / p - 1 for gap in b.gaps),
            *(gap / p - 1 for gap in a.gaps[:2]),
            *coords(a.end.feature),
            *coords(b.end.feature),
            self.density,
            self.projected / p,
        ]


def histories(rec, gates, counts, eps):
    """Assign by sound first. Never skip an inconvenient gap to find a regular train."""
    out = []
    times = [m.time for m in rec.marks]
    for i, anchor in enumerate(rec.marks):
        start = bisect_left(times, anchor.time - 4.1 - eps)
        recent = [m for m in rec.marks[start : i + 1] if distance(m.feature, anchor.feature) <= gates.outer]
        four = recent[-4:]
        if len(four) < 4:
            continue
        values = [m.feature for m in four]
        if any(distance(x, anchor.feature) > gates.inner for x in values):
            continue
        if any(distance(x, y) > gates.span for j, x in enumerate(values) for y in values[:j]):
            continue
        counts["cone"] += 1
        other = [m.corroboration for m in four if m.corroboration is not None]
        if len(other) < 2 or all(m.corroboration is None for m in four[-2:]):
            continue
        counts["double"] += 1
        gaps = tuple(b.time - a.time for a, b in itertools.pairwise(four))
        p = median(gaps)
        if 0.35 - eps <= p <= 1.2 + eps and all(abs(gap - p) <= 0.12 * p + eps for gap in gaps):
            mean = tuple(sum(col) / len(other) for col in zip(*map(coords, other)))
            out.append(History(i, tuple(four), gaps, p, mean[0] if len(mean) == 1 else mean))
    counts["stable"] = len(out)
    return out


def repeated(a, b, eps):
    # Range is invariant to shifting a whole stream. Include one-cycle slips.
    for x, y in ((a, b), (a[1:], b), (a, b[1:])):
        lags = [u.time - v.time for u, v in zip(x, y)]
        if max(lags) - min(lags) <= 0.015 + eps:
            return True
    return False


def eligible(rec, tracks, gates, counts, offset, eps):
    """Shift complete A histories before testing phase for the decoy control."""
    times = [h.end.time for h in tracks]
    pulse_times = [m.time for m in rec.marks]
    for b in tracks:
        t, p = b.end.time, b.period
        lo = bisect_left(times, t + 0.25 * p - offset - eps)
        hi = bisect_right(times, t + 0.75 * p - offset + eps)
        cues = []
        for a in tracks[lo:hi]:
            if a.marks[0].time + offset < 0:
                continue
            if (
                distance(a.end.feature, b.end.feature) < gates.separation
                or distance(a.second, b.second) < gates.second
            ):
                continue
            pairs = zip(*map(coords, [a.end.feature, b.end.feature, a.second, b.second]))
            if sum((x - y) * (u - v) for x, y, u, v in pairs) <= 0:
                continue
            if repeated(a.marks, b.marks, eps):
                counts["fixed_lag_pairs"] += 1
                continue
            cues.append(a)
        if len(cues) != 1:
            counts["multiple_A" if cues else "no_A"] += 1
            continue
        density = b.index - bisect_left(pulse_times, t - 4)
        yield Case(rec, b, cues[0], offset, density)


def follow(case, gates, eps):
    """Follow the wider cone once. A weak first mark blocks every later one."""
    b = case.b.end
    limit = b.time + 1.5 * case.b.period
    for j in range(case.b.index + 1, len(case.rec.marks)):
        nxt = case.rec.marks[j]
        if nxt.time > limit + eps:
            break
        dx = distance(nxt.feature, b.feature)
        if dx > gates.outer:
            continue
        case.target = nxt
        if nxt.time <= case.issue - 0.050 + eps:
            return "before_cut"
        if nxt.time <= case.issue + eps:
            return "in_buffer"
        if dx > gates.inner:
            return "rival"
        if nxt.corroboration is None:
            return "local_only"
        return "scored"
    return "edge" if case.rec.end < limit - eps else "missing"


def evaluate(rec, offsets=(0.0,), literal=False):
    eps = 0.0 if literal else 1e-10
    gates = {"array": ARRAY, "buoy": BUOY}.get(rec.source, IPI)
    if not literal and gates == IPI:
        gates = Gates(0.12 + 1e-9, 0.18 + 1e-9, 0.20 + 1e-9, 0.55 - 1e-9, 0.35 - 1e-9)
    counts = Counter(rec.counts)
    tracks = histories(rec, gates, counts, eps)
    for offset in offsets:
        stats = counts.copy()
        cases = list(eligible(rec, tracks, gates, stats, offset, eps))
        targets = defaultdict(list)
        for c in cases:
            c.status = follow(c, gates, eps)
            if c.status in ("scored", "local_only"):
                targets[c.target.locator].append(c)
        for uses in targets.values():
            if len(uses) > 1:
                for c in uses:
                    c.status = "shared"
        stats.update(c.status for c in cases)
        yield offset, cases, stats
