"""Audit the recorded T-385 decisions. No geometry enters model fitting."""

import hashlib
import importlib.util
import math
import sys
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np


def parent_scorer():
    path = Path(__file__).resolve().parents[1] / "buzz-arrival/test_arrival.py"
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "b29c29bd8416d7a369f1b8ef4acdefa6908f5aa679c3d3f6724ed47955b9127a":
        raise ValueError("Restore the T-385 scorer from 57b819cb2a")
    spec = importlib.util.spec_from_file_location("arrival", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def chord(a, b):
    def position(mark):
        return [v * (1 - mark.depth / 6371000) for v in mark.xyz]

    return math.dist(position(a), position(b))


class Warning(NamedTuple):
    cue: int
    train: int
    tag: str
    same: bool
    hit: bool
    lead: float
    age: float
    remaining: float
    distance: float
    losses: tuple

    @property
    def gain(self):
        return self.losses[1] - self.losses[2]

    @property
    def sign(self):
        return 1 if self.tag.endswith("a") else -1

    def needed(self, q, speed=1500, end=False):
        """Extra seconds required on the recipient clock."""
        return self.distance / speed - (self.lead - q + (self.remaining if end else 0))

    def status(self, q, error=1000, end=False):
        extra = self.remaining if end else 0
        radius = 2 * error + 10 * (q + self.age + extra + 2)
        lag = self.lead - q + extra
        if not math.isfinite(self.distance):
            return "?"
        if 1600 * (lag + 2) < max(0, self.distance - radius):
            return "late"
        if 1400 * (lag - 2) >= self.distance + radius:
            return "fits"
        return "?"


def describe(label, rows):
    if not rows:
        print(label, "empty")
        return
    trains = {w.train for w in rows}
    print(
        label,
        "ends/N/trains",
        sum(w.hit for w in rows),
        len(rows),
        len(trains),
        "B/context/raised/gain",
        *(f"{mean(xs):.7f}" for xs in zip(*(w.losses for w in rows))),
        f"{mean(w.gain for w in rows):+.7f}",
    )


def sweep(rows, q, speed, end=False):
    edges = {w.sign * w.needed(q, speed, end) for w in rows}
    cuts = sorted({-2.0, 0.0, 2.0} | {x for x in edges if -2 < x < 2})
    scores = []
    counts = []
    for offset in cuts + [(a + b) / 2 for a, b in pairwise(cuts)]:
        subset = [w for w in rows if w.sign * offset >= w.needed(q, speed, end)]
        counts.append(len(subset))
        if subset and not end:
            scores.append(
                (mean(w.gain for w in subset), offset, sum(w.hit for w in subset), len(subset))
            )
    if end:
        print("clock", q, speed, "end, same-train hits in time", min(counts), max(counts))
        return
    print(
        "clock",
        q,
        speed,
        "decision",
        "N range",
        min(counts),
        max(counts),
        "empty",
        counts.count(0),
        "gain/offset/hits/N",
        *[
            f"{g:+.7f}/{x:+.7f}/{h}/{n}"
            for g, x, h, n in ([min(scores), max(scores)] if scores else [])
        ],
    )


def bounds(label, rows, q, error, end=False):
    groups = {k: [w for w in rows if w.status(q, error, end) == k] for k in ("fits", "?", "late")}
    lo = hi = sum(w.gain for w in groups["fits"])
    lo += sum(min(w.gain, 0) for w in groups["?"])
    hi += sum(max(w.gain, 0) for w in groups["?"])
    print(
        "bounds",
        label,
        q,
        error,
        "end" if end else "decision",
        "hits/N",
        *(f"{k}={sum(w.hit for w in group)}/{len(group)}" for k, group in groups.items()),
        "" if end else f"gain sum [{lo:+.7f},{hi:+.7f}]",
    )


def report(rows):
    same = [w for w in rows if w.same]
    parent = [w for w in same if w.needed(0) <= 0]
    hits = [w for w in rows if w.hit]
    describe("all", rows)
    describe("same", same)
    for q in (0, 2):
        kept = [w for w in same if w.needed(q) <= 0]
        describe(f"nominal q={q}", kept)
        for tag in "ab":
            describe(tag, [w for w in kept if w.tag.endswith(tag)])
        if len({w.train for w in kept}) > 1:
            leave = [mean(w.gain for w in kept if w.train != k) for k in {w.train for w in kept}]
            print(f"omit train {min(leave):+.7f} to {max(leave):+.7f}")
        for speed in (1400, 1500, 1600):
            sweep(same, q, speed)
            sweep([w for w in same if w.hit], q, speed, True)
        for error in (1000, 5000):
            bounds("all", rows, q, error)
            bounds("hits", hits, q, error, True)
            bounds("same", same, q, error)
            bounds("parent", parent, q, error)
    for w in rows:
        if w.status(2) == "late" or (w.same and w.needed(0) <= 0 < w.needed(2)):
            print(
                "audit",
                w.tag,
                w.cue,
                w.train,
                "same" if w.same else "later",
                "hit" if w.hit else "miss",
                w.status(2),
                f"slack={-w.needed(2):+.4f}",
            )
    for w in hits:
        print(
            "hit",
            w.tag,
            w.cue,
            w.train,
            "same" if w.same else "later",
            "nominal slack decision/end (s)",
            *(f"{-w.needed(q, end=e):+.4f}" for q in (0, 2) for e in (False, True)),
            w.status(2),
            w.status(2, end=True),
        )


def check_prefix(base, seq, tick, time, caller):
    # Clip any continuing interval at the first unobserved millisecond.
    cutoff = time + (7000 if caller else 0)
    prefix = [m for m in seq if m.start <= cutoff]
    if prefix[-1].end > cutoff:
        prefix[-1] = prefix[-1]._replace(end=cutoff + 1)
    i = next(i for i, m in enumerate(prefix) if m.key == tick.mark.key)
    assert base.history(prefix, i, time) == tick.past
    if caller:
        m = prefix[i]
        after = prefix[i + 1] if i + 1 < len(prefix) else None
        if tick.cue:
            assert after and after.key == tick.buzz_key and after.buzz
            assert time < after.start <= time + 5000 and after.end > after.start + 2000
        else:
            assert m.end > time + 5000
    else:
        prefix[i] = prefix[i]._replace(end=time)
        assert base.history(prefix, i, time) == tick.past


def audit(path):
    base = parent_scorer()
    tags = base.read(path)
    events = {m.key: m for seq in tags.values() for m in seq}
    ticks = {k: base.timeline(seq, k[:3]) for k, seq in tags.items()}
    folds = {d: base.decisions(ticks, d, lag, report=True) for d, lag in base.DELAY.items()}
    for day, other in (("182", "186"), ("186", "182")):
        print("pair", day)
        own = base.fit(folds[other], "own")
        both = base.fit(folds[other], "both")
        for delay, cases in ((-12, base.decisions(ticks, day, -12)), (base.DELAY[day], folds[day])):
            _, losses, warned = base.errors(cases, both(cases), own(cases))
            if delay < 0:
                print(
                    "pre-switch",
                    sum(d.y and d.a.cue for d in cases),
                    int(warned.sum()),
                    *(f"{v:.7f}" for v in np.mean(losses[warned], axis=0)),
                )
                continue
            rows = []
            for d, loss in zip(cases, losses):
                s = d.t - (7 + delay) * 1000
                b = d.b.mark
                check_prefix(base, tags[d.a.mark.tag], d.a, s, True)
                check_prefix(base, tags[b.tag], d.b, d.t, False)
                if d.a.cue:
                    a = events[d.a.buzz_key]
                    rows.append(
                        Warning(
                            a.key,
                            b.key,
                            b.tag,
                            b.start <= s - 5000,
                            d.y,
                            (d.t - a.start) / 1000,
                            (d.t - b.start) / 1000,
                            (b.end - d.t) / 1000,
                            chord(a, b),
                            tuple(map(float, loss)),
                        )
                    )
            assert len({w.cue for w in rows}) == len(rows)
            print(
                "prefix checks",
                len(cases),
                "missing paths",
                sum(not math.isfinite(w.distance) for w in rows),
            )
            report(rows)
            yield rows


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    list(audit(Path(sys.argv[1])))
