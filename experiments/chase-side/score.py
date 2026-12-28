"""T-3748. Run with the pinned S299R CSV outside the repository."""

import csv
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime
from itertools import pairwise
from math import atan2, cos, degrees, dist, isfinite, pi, radians, sin
from pathlib import Path
from statistics import mean

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
WINDOW = {"182": (62236, 108052, 80280), "186": (83333, 128792, 101520)}


@dataclass(frozen=True)
class Mark:
    key: int
    start: int  # ms
    end: int
    buzz: bool
    n: float
    h: float
    pitch: float
    depth: float
    lat: float
    lon: float


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S299R at e454459")
    tracks = {k: {} for k in ORIGIN}
    counts = Counter()
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tag = r["ind"].removeprefix("sw17_")
            if tag not in tracks:
                continue
            counts["input"] += 1
            start = 1000 * ORIGIN[tag] + round(1000 * float(r["sfromtot"]))
            day = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            printed = datetime.fromisoformat(r["GMTtime"]) - day
            assert 0 <= start - 1000 * printed.total_seconds() < 1000
            width = round(1000 * float(r["duration"]))
            if width == 0:
                counts["empty"] += 1
                continue
            assert width > 0 and r["label"] in ("BUZZ", "RC")
            if start in tracks[tag]:
                assert tracks[tag][start].end == start + width
                counts["duplicates"] += 1
                continue
            fields = ("ClickN", "heading_whale", "pitch_first", "depth_first", "Lat_whale", "Lon_whale")
            values = [float(r[k] if r[k] not in ("NA", "") else "nan") for k in fields]
            tracks[tag][start] = Mark(int(r[""]), start, start + width, r["label"] == "BUZZ", *values)
            counts[r["label"]] += 1
    print("trains", dict(counts))
    out = {k: sorted(rows.values(), key=lambda x: x.start) for k, rows in tracks.items()}
    for rows in out.values():
        assert all(m.end <= n.start for m, n in pairwise(rows))
    return out


def wrap(x):
    return (x + 180) % 360 - 180


def vector(b, a):
    north = radians(a.lat - b.lat) * 6371000
    east = radians(a.lon - b.lon) * cos(radians((a.lat + b.lat) / 2)) * 6371000
    return north, east


def side(b, a):
    north, east = vector(b, a)
    lateral = east * cos(radians(b.h)) - north * sin(radians(b.h))
    return (lateral > 2000) - (lateral < -2000)


def compass(rows):
    checks = []
    for m, n in pairwise(rows):
        x, y = vector(m, n)
        if 15000 <= n.start - m.start <= 120000 and x * x + y * y >= 100 and isfinite(m.h):
            angle = degrees(atan2(y, x))
            checks.append([cos(radians(h - angle)) for h in (m.h, -m.h, m.h + 180)])
    return len(checks), [round(mean(v), 4) for v in zip(*checks)]


def valid(m):
    return isfinite(m.h) and abs(m.pitch) < pi / 3


@dataclass(frozen=True)
class Call:
    tag: str
    key: int
    time: int
    phase: bool
    depth: float
    duration: int
    source: int
    buzz: bool
    age: int
    turn: float
    older: float
    prior: float | None
    relative: float
    site: int
    previous: int
    regular: int
    busy: bool

    def predictions(self):
        own = max(-15, min(15, self.turn / 2))
        context = own + 5 * sin(radians(self.relative))
        return (
            context,
            context + 10 * self.site,
            own,
            0,
            context + 10,
            context - 10,
            context - 10 * self.site,
        )


def issue(tag, past, i, other, window):
    """past excludes I. Only A marks completed before the chase can qualify."""
    lo, hi, approach = window
    p = past[-1]
    if i.start - p.end > 60000:
        return "late"
    if len(past) < 2 or p.start - past[-2].start > 180000:
        return "history"
    q = past[-2]
    if q.start < lo or i.start >= hi:
        return "coverage"
    if not (all(map(valid, (q, p, i))) and i.depth >= 50 and isfinite(i.lat + i.lon) and p.n >= 3):
        return "B quality"
    candidates = [m for m in other if m.end <= p.start - 60000 and m.start >= lo]
    if not candidates or p.start - candidates[-1].end > 300000:
        return "no A"
    a = candidates[-1]
    if not (isfinite(a.lat + a.lon + a.h) and a.depth >= 50 and a.n >= 3):
        return "A quality"
    age = p.start - a.end
    distance = dist((*vector(i, a), a.depth - i.depth), (0, 0, 0))
    if distance + 2000 + 10 * ((i.start - a.start) / 1000 + 2) >= 1450 * (age / 1000 - 2):
        return "path"
    overlap = [m for m in past if m.start <= a.end + 60000 and m.end >= a.start - 2000]
    if any(m.buzz for m in overlap):
        return "own buzz"
    if not side(i, a):
        return "side"
    before = [m for m in past if lo <= m.start < a.start]
    prior = None
    if len(before) >= 2:
        x, y = before[-2:]
        if a.start - y.start <= 180000 and y.start - x.start <= 180000 and isfinite(x.h + y.h):
            prior = wrap(y.h - x.h)
    rc = next((m for m in reversed(candidates[:-1]) if not m.buzz), None)
    return Call(
        tag,
        i.key,
        i.start,
        i.start >= approach,
        i.depth,
        p.end - p.start,
        a.key,
        a.buzz,
        age,
        wrap(i.h - p.h),
        wrap(p.h - q.h),
        prior,
        wrap(a.h - i.h),
        side(i, a),
        side(i, candidates[-2]) if len(candidates) > 1 else 0,
        side(i, rc) if rc else 0,
        bool(overlap),
    )


@dataclass(frozen=True)
class Grade:
    call: Call
    actual: float
    rc_next: bool

    def errors(self):
        return tuple(abs(wrap(self.actual - x)) for x in self.call.predictions())

    def gain(self):
        base, adjusted, *_ = self.errors()
        return base - adjusted


def run(tracks, day, offset=0, mirror=False, verbose=False):
    a, b = day + "a", day + "b"
    window = tuple(1000 * x for x in WINDOW[day])

    def shifted(tag):
        delta = (
            {"182a": 282, "186b": -5}.get(tag, 0) if offset == "attach" else offset if tag == b else 0
        ) * 1000
        return [
            replace(m, start=m.start + delta, end=m.end + delta, h=-m.h if mirror else m.h)
            for m in tracks[tag]
        ]

    calls, grades = {}, {}
    for tag, sender in [(a, b), (b, a)]:
        rows, other = shifted(tag), shifted(sender)
        counts = Counter()
        for j, p in enumerate(rows):
            if not p.buzz:
                continue
            counts["P"] += 1
            if j + 1 == len(rows):
                counts["no I"] += 1
                continue
            i = rows[j + 1]
            c = issue(tag, rows[: j + 1], i, other, window)
            if verbose:
                stripped = replace(i, end=i.start, buzz=not i.buzz, n=-1)
                assert c == issue(
                    tag, rows[: j + 1], stripped, [m for m in other if m.end < i.start], window
                )
            if isinstance(c, str):
                counts[c] += 1
                continue
            label = "buzz" if c.buzz else "rc"
            counts[label] += 1
            calls[c.key] = c
            n = rows[j + 2] if j + 2 < len(rows) else None
            if n is None or n.start >= window[1] or n.start - i.start > 120000 or not valid(n):
                reason = (
                    "end"
                    if n is None or n.start >= window[1]
                    else "late"
                    if n.start - i.start > 120000
                    else "posture"
                )
                counts[label + " missing " + reason] += 1
                continue
            if verbose and "--rows" in sys.argv and c.buzz:
                print("I, follow-up seconds", c.key, (n.start - i.start) / 1000)
            grades[c.key] = Grade(c, wrap(n.h - i.h), not n.buzz)
        if verbose:
            print(tag, dict(counts))
    return calls, grades


def match(calls):
    pairs = []
    for c in calls.values():
        if not c.buzz:
            continue

        def gap(r, c=c):
            return (
                abs(c.time - r.time) / 1800000
                + abs(c.depth - r.depth) / 100
                + abs(c.duration - r.duration) / 10000
                + abs(wrap(c.turn - r.turn)) / 30
                + abs(wrap(c.relative - r.relative)) / 45
                + abs(c.age - r.age) / 60000,
                r.key,
            )

        controls = [r for r in calls.values() if not r.buzz and (r.tag, r.phase) == (c.tag, c.phase)]
        if controls:
            pairs.append((c.key, min(controls, key=gap).key))
    return pairs


def saving(rows):
    return round(mean(g.gain() for g in rows), 5) if rows else None


def paired(pairs, grades):
    complete = [(grades[x], grades[y]) for x, y in pairs if x in grades and y in grades]
    return (
        len(pairs),
        len(complete),
        len({r.call.key for _, r in complete}),
        saving([g for g, _ in complete]),
        saving([g for _, g in complete]),
    )


def hit(prediction, actual):
    if any(x in (0, -180) for x in (prediction, actual)):
        return 0.5
    return int(prediction * actual > 0)


def report(tracks, day):
    calls, grades = run(tracks, day, verbose=True)
    pairs = match(calls)
    rows = [g for g in grades.values() if g.call.buzz]
    missing = sum(c.buzz for c in calls.values()) - len(rows)
    print("graded BUZZ MAE: context, site, own, straight, right, left, opposite")
    print("scores", len(rows), [round(mean(v), 5) for v in zip(*(g.errors() for g in rows))])
    print(
        "gain",
        saving(rows),
        "bounds",
        [
            round((sum(g.gain() for g in rows) + s * missing) / (len(rows) + missing), 5)
            for s in (-10, 10)
        ],
    )
    hours = sorted({g.call.time // 3600000 for g in rows})
    print("omit hour", {h: saving([g for g in rows if g.call.time // 3600000 != h]) for h in hours})
    for field in ("site", "turn", "older", "relative", "right", "left"):
        print(
            field, sum(hit(getattr(g.call, field, -1 if field == "left" else 1), g.actual) for g in rows)
        )
    for field in ("turn", "prior"):
        turns = [
            hit(g.call.site, getattr(g.call, field)) for g in rows if getattr(g.call, field) is not None
        ]
        print("earlier", field, sum(turns), len(turns))
    for field in ("previous", "regular"):
        common = [g for g in rows if getattr(g.call, field)]
        alt = [replace(g, call=replace(g.call, site=getattr(g.call, field))) for g in common]
        print(
            field,
            len(common),
            sum(g.call.site != r.call.site for g, r in zip(common, alt)),
            saving(common),
            saving(alt),
        )
    for label, subset in [
        ("before approach", [g for g in rows if not g.call.phase]),
        ("opposed", [g for g in rows if not hit(g.call.site, g.call.turn)]),
        ("no B mark", [g for g in rows if not g.call.busy]),
        ("RC next", [g for g in rows if g.rc_next]),
        ("tag a", [g for g in rows if g.call.tag.endswith("a")]),
        ("tag b", [g for g in rows if g.call.tag.endswith("b")]),
    ]:
        print(label, len(subset), saving(subset))
    print("paired: matched, complete, unique controls, BUZZ gain, RC gain")
    print("matched", paired(pairs, grades))
    for offset in (-2, -1, 1, 2, "attach", "mirror"):
        new, scored = run(tracks, day, 0 if offset == "mirror" else offset, offset == "mirror")
        fixed = [(x, y) for x, y in pairs if x in new and y in new and new[x].buzz and not new[y].buzz]
        change = [k for k in calls.keys() & new.keys() if calls[k].source != new[k].source]
        if "--rows" in sys.argv and offset in (-2, -1, 1, 2):
            for key in sorted(set(change) | (calls.keys() ^ new.keys())):
                print(
                    offset,
                    "I, old A, new A",
                    key,
                    calls[key].source if key in calls else "-",
                    new[key].source if key in new else "-",
                )
        panel = [g for g in scored.values() if g.call.buzz]
        print(
            offset,
            "lost/new/changed",
            len(calls.keys() - new.keys()),
            len(new.keys() - calls.keys()),
            len(change),
            "all",
            len(panel),
            saving(panel),
            "fixed",
            paired(fixed, scored),
            "rematch",
            paired(match(new), scored),
        )
    if "--rows" in sys.argv:
        print("I A control side actual gain (BUZZ only)")
        for key, c in calls.items():
            if c.buzz:
                g = grades.get(key)
                print(
                    key,
                    c.source,
                    dict(pairs).get(key),
                    c.site,
                    round(g.actual, 5) if g else "-",
                    round(g.gain(), 5) if g else "-",
                )


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for tag, track in data.items():
        print("compass", tag, *compass(track))
    for day in WINDOW:
        report(data, day)
