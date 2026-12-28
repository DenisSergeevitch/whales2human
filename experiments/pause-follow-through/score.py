"""Reconstruct #1635 and test the three-minute pressure endpoint. Python 3.11+."""

import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import floor, inf
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1] / "behaviour-labels"
PAIRS = {
    "119": ("sw14_119a", "sw14_119b", 1870.17, (310, 3, 39, 1)),
    "061": ("sw15_061b", "sw15_061c", 3833.84, (384, 1, 57, 0)),
    "078": ("sw15_078a", "sw15_078b", 1224.22, (149, 4, 23, 1)),
    "090": ("sw15_090a", "sw15_090b", 1449.72, (444, 2, 80, 0)),
}
FLAGS = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
BURSTS = {
    "119b": [(1021.2, 1021.3), (2819.8, 2819.8)],
    "078a": [(3999.1, 3999.1)],
    "078b": [(3524, 3527.6)],
}


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Check release of {path.name}")


@dataclass
class Tag:
    name: str
    marks: list
    p: np.ndarray
    on: int
    off: int

    @property
    def limit(self):
        return min((len(self.p) - 1) / 10, FLAGS.get(self.name, inf)) - 30

    def covered(self, start, end, buffered=True):
        i, j = floor(10 * start) - 9, floor(10 * end)
        if i < 0 or end > self.limit:
            return False
        if buffered:
            if i < 10 * (self.on + 30) or end > self.off - 30:
                return False
            for x, y in BURSTS.get(self.name, []):
                if i / 10 <= y + 1 and j / 10 >= x - 1:
                    return False
        samples = self.p[i : j + 1]
        return np.isfinite(samples).all() and (np.abs(np.diff(samples)) <= 5).all()

    def depth(self, s):
        j = floor(10 * s)
        return float(self.p[j - 9 : j + 1].mean())


def read(folder):
    pins = {f: h for h, f in map(str.split, (ROOT / "inputs.sha256").read_text().splitlines())}
    wear = ROOT / "deployments.csv"
    verify(wear, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    clocks = {r["tag"]: r for r in csv.DictReader(wear.read_text().splitlines())}
    times = {f'"{tag}"'.encode(): set() for spec in PAIRS.values() for tag in spec[:2]}
    clicks = folder / "clall.txt"
    verify(clicks, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    with clicks.open("rb") as rows:
        next(rows)
        for row in rows:
            _, s, key, _ = row.split()
            if key in times:
                times[key].add(float(s))
    tags = {}
    for key, marks in times.items():
        name = key[1:-1].decode()
        path = folder / "S06" / (name + "prh10.mat")
        verify(path, pins[path.name])
        m = loadmat(path, variable_names=["p", "fs"])
        if m["fs"].item() != 10:
            raise ValueError(name)
        tags[name] = Tag(
            name[-4:],
            sorted(marks),
            m["p"].ravel().astype(float),
            int(clocks[name]["on_whale_s"]),
            int(clocks[name]["off_whale_s"]),
        )
    return tags


def sound(marks, s, isolated):
    """Two half-minute counts and raw marks for the copy screen, through s only."""
    first, middle, end = [bisect_right(marks, s - d) for d in (60, 30, 0)]
    raw = marks[first:end]
    if not isolated:
        return middle - first, end - middle, raw
    keep = [
        i
        for i in range(first, end)
        if (i == 0 or marks[i] - marks[i - 1] > 0.25)
        and (i == end - 1 or marks[i + 1] - marks[i] > 0.25)
    ]
    early = sum(i < middle for i in keep)
    return early, len(keep) - early, raw


def copied(x, y, dx, dy):
    a, b = [np.rint((np.asarray(v) + d) * 1e9).astype(np.int64) for v, d in ((x, dx), (y, dy))]
    lag = a[:, None] - b
    near = np.sort(lag[np.abs(lag) <= 3_000_000_000])
    span = max(4, (min(len(a), len(b)) + 4) // 5) - 1
    return len(near) > span and np.any(near[span:] - near[:-span] <= 4_000_000)


def dives(tag, offset):
    """Only completed earlier cycles enter the history at each tick."""
    history = {}
    completed = {}
    start = prev = None
    deep = False
    for tick in range(0, int(tag.limit + offset) + 1, 30):
        s = tick - offset
        if not tag.covered(s - 30, s):
            start = None
            prev = tag.depth(s) if tag.covered(s, s) else None
            continue
        z = tag.depth(s)
        if prev is not None and prev < 30 <= z:
            start, deep = tick, False
        if start is not None:
            deep |= z >= 150
            if z < 30:
                if deep:
                    completed[start] = tick
                start = None
            elif deep:
                durations = [e - b for b, e in completed.items()]
                history[tick] = start, median(durations) if durations else None
        prev = z
    return history, completed


@dataclass
class Row:
    day: str
    b: str
    tick: int
    gap: bool
    dive: tuple
    end: float
    budget: float | None
    b_features: tuple
    a_features: tuple
    follows: bool | None

    @property
    def climbing(self):
        return self.a_features[1] > 5 / 30


def collect(tags, day, shift, isolated):
    one, two, lag, expected = PAIRS[day]
    offsets = {one: 0, two: lag + shift}
    last = min(tags[k].limit + d for k, d in offsets.items())
    excluded, status = Counter(), Counter()
    seen = set()
    rows, replay, details = [], [], []
    for a, b in ((one, two), (two, one)):
        x, y = tags[a], tags[b]
        da, db = offsets[a], offsets[b]
        history, ends = dives(y, db)
        for tick in range(180, int(last) + 1, 30):
            u, v = tick - da, tick - db
            if not (x.covered(u - 180, u, False) and y.covered(v - 180, v, False)):
                excluded["history"] += 1
                continue
            za, zb = x.depth(u), y.depth(v)

            def rise(seconds, y=y, v=v, zb=zb):
                return y.depth(v - seconds) - zb

            if min(za, zb) < 150 or max(rise(30), rise(60)) > 5:
                excluded["motion"] += 1
                continue
            na, now, mx = sound(x.marks, u, False)
            nb, count, my = sound(y.marks, v, False)
            if min(na, nb) < 10 or count < 5:
                excluded["marks"] += 1
                continue
            gap = now == 0
            if gap:
                for tag, s in ((x, u), (y, v)):
                    prefix = tag.marks[: bisect_right(tag.marks, s)]
                    assert sound(prefix, s, isolated) == sound(tag.marks, s, isolated)
            ra = x.depth(u - 60) - za
            prior = max([rise(120)] + [rise(d + 10) - rise(d) for d in (0, 10, 30, 40)])
            start, duration = history.get(tick, (None, None))
            key = y.name, start
            buffered = x.covered(u - 180, u) and y.covered(v - 180, v)
            reason = "gap" if gap else "control"
            if not buffered:
                reason = "wear/history"
            elif prior > 5:
                reason = "prior"
            elif copied(mx, my, da, db):
                reason = "copy"
            elif isolated and (
                sound(x.marks, u, True)[0] < 10
                or any(n < m for n, m in zip(sound(y.marks, v, True), (10, 5)))
            ):
                reason = "rapid"
            elif start is None:
                reason = "start?"
            elif not gap and now < 5:
                reason = "sparse"
            elif gap:
                if key in seen:
                    reason = "repeat"
                else:
                    seen.add(key)
                    if duration is None:
                        reason = "first cycle"
            status[gap, reason] += 1

            # No outcome or completion requirement in issue selection.
            short = None
            if not y.covered(v, v + 60, False):
                excluded["follow60"] += 1
            else:
                short = zb - y.depth(v + 60) >= 20
                replay.append((gap, short))
            steps = None
            if y.covered(v, v + 180):
                z = [y.depth(v + i * 60) for i in range(4)]
                steps = [p - q for p, q in pairwise(z)]
            hit = min(steps) >= 20 if steps and buffered else None
            details.append((gap, short, hit))
            if gap:
                print(
                    f"  B={y.name} t={tick} A60={ra:.2f} priorMax={prior:.2f}",
                    "steps",
                    " ".join(f"{r:.2f}" for r in steps) if steps else "?",
                    reason,
                    "earlier cycle",
                    duration is not None,
                    "short",
                    int(short) if short is not None else "?",
                    "sustained",
                    hit,
                )
            if reason in ("gap", "control"):
                age = tick - start
                rows.append(
                    Row(
                        day,
                        y.name,
                        tick,
                        gap,
                        key,
                        ends.get(start, inf),
                        None if duration is None else (duration - age) / 300,
                        (age / 300, zb / 150, rise(60) / 30, rise(180) / 90, count / 30),
                        (za / 150, ra / 30),
                        hit,
                    )
                )
    totals = (
        len(replay),
        sum(g for g, _ in replay),
        sum(h for _, h in replay),
        sum(g and h for g, h in replay),
    )
    if shift == 0 and totals != expected:
        raise ValueError((day, totals, expected))
    print(day, "replay", *totals, dict(excluded))
    for flag in (True, False):
        group = [(s, h) for g, s, h in details if g == flag and h is not None]
        print(
            "  gap" if flag else "  other",
            "covered/short/sustained",
            len(group),
            sum(s for s, _ in group),
            sum(h for _, h in group),
            "lost",
            sum(g == flag and h is None for g, _, h in details),
            {r: n for (g, r), n in status.items() if g == flag},
        )
    return rows


def match(target, controls, kind):
    def features(r):
        values = r.b_features
        if kind != "past":
            values += (r.budget,)
        if kind != "B":
            values += r.a_features
        return values

    nearest = {}
    for c in controls:
        if kind == "past":
            if c.b != target.b or c.end > target.tick or c.tick + 180 > target.tick:
                continue
        elif c.day == target.day or c.budget is None:
            continue
        if kind != "B" and c.climbing != target.climbing:
            continue
        sq = sum((a - b) ** 2 for a, b in zip(features(target), features(c)))
        pair = (sq, c.tick, c)
        if c.dive not in nearest or pair[:2] < nearest[c.dive][:2]:
            nearest[c.dive] = pair
    chosen = sorted(nearest.values(), key=lambda p: (p[0], p[2].b, p[1]))[:5]
    print(
        "   ",
        kind,
        " ".join(f"{r.b}@{t}:{d:.2f}/{int(r.follows)}" for d, t, r in chosen) or "unsupported",
    )
    return mean(int(c.follows) for _, _, c in chosen) if chosen else None


def summarize(rows, label):
    dates = defaultdict(list)
    for r, rates in rows:
        dates[r.day].append([int(r.follows), *rates])
    values = {d: np.mean(v, axis=0) for d, v in dates.items()}
    print(label, "N", len(rows), "observed, both, B, prior dives")
    if not values:
        return
    for d, v in values.items():
        print("  ", d, v)
    print("  equal dates", np.mean(list(values.values()), axis=0))
    if len(values) > 1:
        for d in values:
            print("  omit", d, np.mean([v for k, v in values.items() if k != d], axis=0))


def run(tags, shift=0, isolated=False):
    print("Offset change", shift, "isolated", isolated)
    rows = [r for day in PAIRS for r in collect(tags, day, shift, isolated)]
    controls = [r for r in rows if not r.gap and r.follows is not None]
    common = []
    for r in rows:
        if r.gap:
            print(
                r.b,
                r.tick,
                "A rising",
                r.climbing,
                "age/left (s)",
                int(r.b_features[0] * 300),
                round(r.budget * 300),
                "hit",
                r.follows,
            )
            rates = [match(r, controls, k) for k in ("both", "B", "past")]
            if r.follows is not None and None not in rates:
                common.append((r, rates))
    summarize(common, "common")
    summarize([pair for pair in common if not pair[0].climbing], "A not rising")


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for delta in (0, -3, 3):
        run(data, shift=delta)
    run(data, isolated=True)
