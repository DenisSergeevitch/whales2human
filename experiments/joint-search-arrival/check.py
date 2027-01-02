"""Independent nominal reconstruction using tenths, interval intersections and haversines."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

CSV = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


class Mark(NamedTuple):
    key: int
    start: int
    end: int
    regular: bool
    lat: float
    lon: float
    depth: float


class Window(NamedTuple):
    cell: tuple
    cue: int
    hit: bool
    deadline: float
    buzz: float | None
    earlier: float
    earlier_end: float


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != CSV:
        raise ValueError("Wrong S299R release")
    tracks = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as stream:
        for x in csv.DictReader(stream):
            tag = x["ind"]
            if tag not in ("sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"):
                continue
            midnight = datetime(2017, 7, 1 if "182" in tag else 5)
            seconds = (datetime.fromisoformat(x["GMTtime"]) - midnight).total_seconds()
            t = 10*int(seconds) + round(10*(Decimal(x["sfromtot"]) % 1))
            length = round(10*Decimal(x["duration"]))
            if length:
                y, z, depth = (float(x[k]) if x[k] not in ("NA", "") else math.nan
                               for k in ("Lat_whale", "Lon_whale", "depth_first"))
                tracks[tag[-4:]].setdefault(t, Mark(int(x[""]), t, t+length,
                                                     x["label"] == "RC", y, z, depth))
    return {k: sorted(d.values(), key=lambda m: m.start) for k, d in tracks.items()}


def gap(a, b, t, deadline):
    """Each tick allows 160 m for sound, 1 m for swimming."""
    lat1, lat2, dlon = map(math.radians, (a.lat, b.lat, a.lon-b.lon))
    hav = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    chord = math.sqrt((a.depth-b.depth)**2 + 4*(6371000-a.depth)*(6371000-b.depth)*hav)
    allowed = 2040 + (t-a.start) + abs(t-b.start) + 161*(deadline-t+20)
    return chord - allowed


def classify(a, b, following, s):
    if b.end <= s+70:
        return None
    if a.end > s+70:
        return 0
    if (following and not following.regular and following.start <= s+50
            and following.start-a.end <= 10 and following.end > s+70):
        return following.key
    return None


def clip(mark, when):
    if mark and mark.start <= when:
        return mark._replace(end=min(mark.end, when+1))
    return None


def windows(tracks, night):
    lo, hi = {"182": (622360, 1080520), "186": (833330, 1287920)}[night]
    for recipient, other in ("ab", "ba"):
        calls = tracks[night+other]
        for b in tracks[night+recipient]:
            if not b.regular or b.start < lo or not math.isfinite(b.depth):
                continue
            for i, a in enumerate(calls):
                if a.start >= b.end:
                    break
                if a.start < lo or a.end <= b.start or not a.regular or not math.isfinite(a.depth):
                    continue
                nxt = calls[i+1] if i+1 < len(calls) else None
                first = b.start + max(1, (a.start-b.start+49)//50)*50
                for s in range(first, min(b.end, a.end, hi-119), 50):
                    cue = classify(a, b, nxt, s)
                    # Retain only marks visible through decision, clip ongoing intervals.
                    decision = s+70
                    assert classify(clip(a, decision), clip(b, decision),
                                    clip(nxt, decision), s) == cue
                    if cue is None:
                        continue
                    cuts = (150, 300, 600, 1200)
                    cell = (recipient, b.depth//200, sum(s-a.start >= v for v in cuts),
                            sum(s-b.start >= v for v in cuts))
                    margin = gap(nxt, b, nxt.start, b.end) if cue and b.end <= s+120 else None
                    yield (b.key, a.key, s*100), Window(
                        cell, cue, b.end <= s+120, gap(a, b, s, s+120), margin,
                        gap(a, b, a.start, s+120), gap(a, b, a.start, b.end))


def check(path):
    # Import the scorer only for comparison. No shared input or selection code.
    tracks = read(path)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import score
    # Exercise the strict inequality and a missing coordinate at the boundary.
    a, b = (Mark(i, 0, 100, True, 0, 0, 0) for i in (1, 2))
    for d, late in [(24580, False), (24580.01, True), (math.nan, False)]:
        points = {1: (0, 0, 0), 2: (0, 0, d)}
        assert (score.shortfall(points, a, b, 0, 12) > 0) == late
    data = score.grid.read(path)
    xyz = score.positions(path, data)
    marks = {m.key: m for seq in data.values() for m in seq}
    for night in ("182", "186"):
        own = dict(windows(tracks, night))
        rows = [r for r in score.grid.windows(night, data) if r.lag() > 7000]

        def key(r):
            return r.b.key, r.a.key, r.s

        assert len(rows) == len(own) and set(own) == set(map(key, rows))
        for r in rows:
            _, cue, hit, gap12, margin, early, early_end = own[key(r)]
            assert (cue, hit) == (r.cue, score.ending(r))
            assert abs(gap12-score.shortfall(xyz, r.a, r.b, r.s, 12)) < 1e-5
            assert abs(early-score.from_first(r, xyz)) < 1e-5
            if margin is not None:
                assert abs(early_end-score.from_first(r, xyz, at_end=True)) < 1e-5
                m = marks[cue]
                value = score.shortfall(xyz, m, r.b, m.start, (r.b.end-m.start)/1000)
                assert abs(margin-value) < 1e-5 or math.isnan(margin) and math.isnan(value)
        for label, sub in (
            ("original", rows),
            ("deadline", score.screened(rows, xyz)),
            ("earlier", [r for r in rows if score.from_first(r, xyz) > 0]),
        ):
            sample = {k: v for k, v in own.items() if label == "original" or getattr(v, label) > 0}
            assert set(sample) == set(map(key, sub))
            matches = {}
            for k, w in sample.items():
                if w.cue:
                    controls = {j for j, v in sample.items() if v.cell == w.cell and not v.cue
                                and j[0] != k[0] and j[1] != k[1]}
                    if controls:
                        matches[k] = controls
            pairs = list(score.grid.matches(sub))
            assert matches == {key(r): set(map(key, g)) for r, g in pairs}
            rates = [Fraction(sum(own[j].hit for j in g), len(g)) for g in matches.values()]
            diff = 100 * (sum(own[k].hit for k in matches)-sum(rates))/len(rates)
            assert abs(float(diff)-score.summarize(pairs).delta) < 1e-10
            hits = [own[k].buzz for k in matches if own[k].hit]
            print(night, label, len(sample), "windows",
                  len(matches), "matched", len(hits), "hits", sum(v > 0 for v in hits),
                  "buzzes too late", sum(own[k].earlier_end > 0 and own[k].hit for k in matches),
                  "regular starts too late", f"{float(diff):+.6f} pp")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
