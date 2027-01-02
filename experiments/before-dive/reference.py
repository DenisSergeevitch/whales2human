"""Reconstruct the Norwegian comparison from S2648R public tables.

No released event identifiers or source rows are needed for matching.
Only the aggregate score is printed. The R table reader is @codeproger's.
"""
from csv import DictReader
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
import gzip
import hashlib
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RD = ROOT / "experiments" / "tagged-course" / "norway"
FAULTS = ROOT / "tools" / "known-faults.csv"
DATA = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
READER = "1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e"
MAX_AGE_GAP = (0, 1, 5, 10, 10, 10)
MISSING, SURFACE, SHALLOW, RISING, DEEPER, FLAT = range(6)
STEP = 13.5
SOUND_TABLE = 527381899  # Offset supplied by @sergekzhr in #4430.


@dataclass
class Features:
    phase: np.ndarray
    age: np.ndarray
    cycle: np.ndarray
    exposed: np.ndarray
    trend: np.ndarray


@dataclass
class Track:
    day: int
    p: np.ndarray
    minimum: np.ndarray
    maximum: np.ndarray
    ship: np.ndarray
    events: tuple
    feature: Features
    previous: np.ndarray
    complete: np.ndarray

    def net(self, t, i=6, j=18):
        d = np.diff(self.p[t+i:t+j+1])
        assert len(d) == j-i and np.isfinite(d).all()
        return F(int(np.count_nonzero(d >= STEP)-np.count_nonzero(d <= -STEP)), len(d))


def average(values):
    seq = list(values)
    return sum(seq, F(0))/len(seq)


def features(p, minimum, maximum, ship):
    """Use first depth at k and completed summaries strictly before k."""
    n = len(p)
    times = np.arange(n)
    phase, age, cycle = np.zeros((3, n), dtype=int)
    back = np.r_[False, minimum[:n-1] <= 22.5]
    deep = np.r_[False, maximum[:n-1] >= 200]
    motion = np.diff(p, prepend=p[0])
    count = np.r_[0, np.cumsum(ship[:n-1])]
    exposure = count[times] > count[np.maximum(0, times-60)]
    inc = (motion >= STEP).astype(int) - (motion <= -STEP).astype(int)
    cumul = np.cumsum(inc)
    trend = np.sign(cumul - cumul[np.maximum(0, times-3)])
    in_dive = False
    top, since, index = 0, None, 0
    for k, depth in enumerate(p):
        if not np.isfinite(depth):
            in_dive, top, since = False, k, None
            index += 1
        else:
            if deep[k] and depth > 22.5:
                in_dive = True
            if depth <= 22.5 or back[k]:
                if in_dive:
                    index += 1
                    since = k
                in_dive, top = False, k
            elif depth >= 200:
                in_dive = True
            if in_dive:
                phase[k] = (DEEPER if motion[k] >= STEP else
                            RISING if motion[k] <= -STEP else FLAT)
                age[k] = k-top
            elif since is not None:
                phase[k] = SURFACE if depth <= 22.5 else SHALLOW
                age[k] = k-since
        cycle[k] = index
    return Features(phase, age, cycle, exposure, trend)


def load(path):
    if hashlib.sha256((RD/"table.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest() != READER:
        raise ValueError("Check the pinned table reader version")
    sys.path.insert(0, str(RD))
    import table
    with FAULTS.open(encoding="utf-8-sig", newline="") as src:
        excluded = {r["recordings"] for r in DictReader(src) if r["field"] == "depth"}
    with open(path, "rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != DATA:
            raise ValueError("Need S2648R version 1")
    with gzip.open(path, "rb") as src:
        data = src.read()
    rows = table.frame(data, table.AT, ("Deploy", "sfromtot", "depth_first",
                                       "depth_min", "depth_max", "Session", "UPAS", "SON"))
    marks = table.frame(data, SOUND_TABLE, ("ind", "sfromtot", "duration", "label", "label_orig"))
    del data
    valid = (marks["label"] == "CODA") & ~np.isin(marks["label_orig"], ("clang", "trumpet"))
    durations = np.nan_to_num(marks["duration"])
    recordings = sorted(set(rows["Deploy"]) - excluded)
    dates = sorted({key[:8] for key in recordings})
    for key in recordings:
        sel = np.flatnonzero(rows["Deploy"] == key)
        origin = rows["sfromtot"][sel[0]]
        minute = np.rint((rows["sfromtot"][sel]-origin)/60).astype(int)
        assert np.all(np.diff(minute) > 0)
        n = minute[-1]+1

        def grid(name):
            out = np.full(n, np.nan)
            out[minute] = rows[name][sel]
            return out

        p, low, high = map(grid, ("depth_first", "depth_min", "depth_max"))
        ship = np.zeros(n, bool)
        ship[minute] = [
            (rows["Session"][k] != "Baseline" and not rows["Session"][k].startswith("Post"))
            or rows["UPAS"][k] not in ("", "None") or rows["SON"][k] > 0 for k in sel
        ]
        starts = marks["sfromtot"]
        events = tuple(sorted(((starts[k]-origin)/60, (starts[k]+durations[k]-origin)/60)
                              for k in np.flatnonzero(valid & (marks["ind"] == key))))
        previous = np.where(np.isfinite(p), 0., np.arange(n)+1.)
        for _, end in events:
            if 0 <= end < n-1:
                k = ceil(end)
                previous[k] = max(previous[k], end)
        previous = np.maximum.accumulate(previous)
        complete = np.zeros(n, bool)
        if n >= 19:
            complete[:n-18] = np.convolve(~np.isfinite(p), np.ones(19), mode="valid") == 0
        yield Track(dates.index(key[:8]), p, low, high, ship, events,
                    features(p, low, high, ship), previous, complete)


@dataclass(frozen=True)
class Case:
    tag: int
    start: float
    t: int
    event: int
    available: tuple


def match(source, a, other, b, trend=False):
    """Return a mask over candidate indices b and whether to average within cycles."""
    x, y = source.feature, other.feature
    k, age = x.phase[a], x.age[a]
    assert k != MISSING
    ok = (y.phase[b] == k) & (y.exposed[b] == x.exposed[a])
    if trend:
        ok &= y.trend[b] == x.trend[a]
    if k != SURFACE:
        ok &= np.abs(other.p[b] - source.p[a]) <= max(25., .15*source.p[a])
    rest = k in (SURFACE, SHALLOW)
    old = rest and age >= 20
    if old:
        ok &= y.age[b] >= 20
    else:
        ok &= np.abs(y.age[b]-age) <= MAX_AGE_GAP[k]
        if rest:
            ok &= y.age[b] < 20
    return ok, old


def choose(track, candidates, age, old, early_shift=0):
    """Candidates index the match time. Cycles on the early clock in paired tests."""
    group = track.feature.cycle[candidates-early_shift]
    for cycle in np.unique(group):
        idx = candidates[group == cycle]
        if not old:
            first = np.argmin(np.abs(track.feature.age[idx]-age))
            idx = idx[first:first+1]
        yield tuple(map(int, idx))


def original(tracks):
    """Original support and cycle-weighted predictions in #4430."""
    for ident, src in enumerate(tracks):
        last = 0.
        for k, (start, end) in enumerate(src.events):
            if end >= len(src.p)-1:
                continue
            t = ceil(end)
            tprev = np.flatnonzero(~np.isfinite(src.p[:max(0, t)]))
            if len(tprev):
                last = max(last, tprev[-1]+1)
            quiet = start-last >= 30
            last = max(last, end)
            if not (quiet and src.complete[t] and src.feature.phase[t]):
                continue
            cycles, days = [], Counter()
            for j, ref in enumerate(tracks):
                if j != ident and ref.day == src.day:
                    continue
                b = np.arange(len(ref.p))
                ok, old = match(src, t, ref, b)
                ok &= ref.complete & (b-ref.previous >= 30)
                if j == ident:
                    ok &= (np.abs(t-b) >= 54) & (ref.feature.cycle != src.feature.cycle[t])
                for positions in choose(ref, b[ok], src.feature.age[t], old):
                    cycles.append(average(ref.net(q) for q in positions))
                    days[ref.day] += 1
            if len(cycles) >= 10:
                case = Case(ident, start, t, k, tuple(days.items()))
                yield case, src.net(t), average(cycles), len(cycles)


def reproduce(tracks):
    raw = list(original(tracks))
    cases = [v[0] for v in raw]
    days = sorted({tracks[c.tag].day for c in cases})
    score = [average(average(r[i] for r in raw if tracks[r[0].tag].day == day)
                     for day in days) for i in [1, 2]]
    result = tuple(f"{float(x):.3f}" for x in (*score, score[0]-score[1]))
    counts = len(cases), len({c.tag for c in cases}), len(days)
    print("original codas tags days", *counts)
    print("original observed forecast gap", *result)
    print("original cycle range", min(r[3] for r in raw), max(r[3] for r in raw))
    assert counts == (29, 16, 15) and result == ("0.375", "0.294", "0.081")
    return cases


if __name__ == "__main__":
    reproduce(list(load(sys.argv[1])))
