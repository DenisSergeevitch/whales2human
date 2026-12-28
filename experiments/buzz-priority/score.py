"""Forecast the third tag's depth after two rapid trains. Standard library only."""
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from itertools import product
from statistics import mean
from typing import NamedTuple

SEC = 1_000_000
TAGS = "abc"
DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


class Mark(NamedTuple):
    time: int
    tag: str
    number: int
    depth: float
    start: int


class Decision(NamedTuple):
    b: str
    t: int
    a: Mark
    c: Mark
    history: tuple

    @property
    def key(self):
        return f"{self.b}-{self.a.tag}{self.a.number}-{self.c.tag}{self.c.number}"

    @property
    def order(self):
        return "shallower" if self.a.depth < self.c.depth else "deeper"


def read(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST:
            raise ValueError("unexpected S429C version")
    rows = {k: [] for k in TAGS}
    with open(path, "rb") as f:
        for line in f:
            if b'"sw03_253' in line:
                _, s, tag, z = line.split()
                rows[chr(tag[-2])].append((round(Decimal(s.decode()) * SEC), float(z)))
    return {k: sorted(v) for k, v in rows.items()}


class Track:
    def __init__(self, k, rows, offset=0):
        self.times, self.depths, self.marks = [], [], []
        count = 0
        for s, z in rows:
            t = s + offset
            if self.times and self.times[-1] == t:
                continue
            if self.times and t - self.times[-1] < SEC // 10:
                count += 1
            else:
                count = 0
            self.times.append(t)
            self.depths.append(z)
            if count == 10:
                self.marks.append(Mark(t, k, len(self.marks) + 1, z, self.times[-11]))
        self.cues = [m.time for m in self.marks]

    def depth(self, t):
        i = bisect_right(self.times, t) - 1
        if i >= 0 and t - self.times[i] <= 10 * SEC:
            return self.depths[i]
        return None

    def history(self, t):
        depths = tuple(self.depth(t - s * SEC) for s in (0, 60, 120))
        # Three samples within 10 s of those clocks preclude a 480 s gap.
        if any(z is None or z < 200 for z in depths):
            return None
        lo, hi = bisect_left(self.cues, t - 180 * SEC), bisect_right(self.cues, t)
        own = next((m.depth for m in reversed(self.marks[lo:hi]) if m.depth >= 200), None)
        return depths, own

    def nearby(self, t):
        i = bisect_left(self.cues, t - 5 * SEC)
        return i < len(self.cues) and self.cues[i] <= t + 5 * SEC

    def truncate(self, k, t):
        end = bisect_right(self.times, t)
        return Track(k, zip(self.times[:end], self.depths[:end]))


def select(tracks):
    counts, decisions = Counter(), []
    used = {k: set() for k in TAGS}
    last = {k: -10**15 for k in TAGS}
    for c in sorted(m for tr in tracks.values() for m in tr.marks):
        t = c.time + 5 * SEC
        for b in TAGS.replace(c.tag, ""):
            donor = tracks[TAGS.replace(c.tag, "").replace(b, "")]
            i = bisect_left(donor.cues, c.time) - 1
            if i < 0:
                counts["no earlier"] += 1
                continue
            a = donor.marks[i]
            d = Decision(b, t, a, c, tracks[b].history(t))
            if not 5 * SEC < c.time - a.time <= 180 * SEC:
                reason = "time"
            elif any(tr.nearby(m.time) for m in (a, c)
                     for k, tr in tracks.items() if k != m.tag):
                reason = "copy"
            elif min(a.depth, c.depth) < 200 or abs(a.depth - c.depth) < 30:
                reason = "layer"
            elif not d.history or any((tracks[k].depth(t) or 0) < 200 for k in (a.tag, c.tag)):
                reason = "history"
            elif t - last[b] < 60 * SEC or used[b].intersection((a, c)):
                reason = "reused"
            else:
                reason = "issued"
                decisions.append(d)
                last[b] = t
                used[b].update((a, c))
            counts[reason, d.order if a.depth != c.depth else "equal"] += 1
    return decisions, counts


def errors(d, history, target):
    (z, previous, _), own = history

    def step(y, x):
        return max(-10, min(10, x - y))

    motion = z + (z - previous) / 2
    h = motion + (step(motion, own) / 2 if own is not None else 0)
    first, second = (h + step(h, m.depth) for m in (d.a, d.c))
    forecasts = motion, h, (first + second) / 2, first, second, max(first, second)
    return tuple(abs(v - target) for v in forecasts)


class Result(NamedTuple):
    d: Decision
    losses: tuple
    before: tuple | None
    approaching: bool | None
    nearest: str


def evaluate(tracks, decisions):
    results = []
    for d in decisions:
        tr = tracks[d.b]
        y = tr.depth(d.t + 60 * SEC)
        if y is None:
            continue
        pa = d.a.start - 1
        hist, old = tr.history(pa - 60 * SEC), tr.depth(pa)
        before = approaching = None
        if hist and old is not None:
            before = errors(d, hist, old)
            start = hist[0][0]
            approaching = (old - start) * (d.a.depth - start) > 0
        diff = abs(d.a.depth - y) - abs(d.c.depth - y)
        nearest = "A" if diff < 0 else "C" if diff > 0 else "tie"
        results.append(Result(d, errors(d, d.history, y), before, approaching, nearest))
    return results


def report(label, rows, before=False):
    losses = [r.before if before else r.losses for r in rows]
    if not losses:
        print(label, "n=0")
        return
    gains = [p - a for _, _, p, a, c, _ in losses]
    oracle = mean(p - min(a, c) for _, _, p, a, c, _ in losses)
    changed = sum(a != c for _, _, p, a, c, _ in losses)
    print(label, len(losses), *(f"{mean(col):.4f}" for col in zip(*losses)),
          f"{mean(gains):+.4f} {oracle:+.4f}", changed,
          sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains))


def main(path):
    raw = read(path)
    for db, dc in [(0, 0), *product((-1, 1), repeat=2), (0, -20), (0, 20)]:
        tracks = {k: Track(k, raw[k], off) for k, off in
                  zip(TAGS, (0, 582550000 + db * SEC, 2363910000 + dc * SEC))}
        issues, counts = select(tracks)
        rows = evaluate(tracks, issues)
        scored = {r.d.key for r in rows}
        issued = {d.key for d in issues}
        if db or dc:
            report(f"clock({db},{dc})", rows)
            for name, old, new in (("issued", nominal, issued), ("scored", base, scored)):
                print(name, "lost", sorted(old - new), "added", sorted(new - old))
            continue
        nominal, base = issued, scored
        for k, tr in tracks.items():
            print(k, "raw unique marks", len(raw[k]), len(tr.times), len(tr.marks))
        print("screens", sum(counts.values()), dict(counts))
        print("missing", [(d.key, d.order) for d in issues if d.key not in scored])
        for d in issues:
            prefix = {k: tr.truncate(k, d.t) for k, tr in tracks.items()}
            assert select(prefix)[0] == [x for x in issues if x.t <= d.t]
        print("prefix checks", len(issues))
        print("group n motion own pool first second deeper gain oracle changed W T L")
        report("all", rows)
        for side in ("shallower", "deeper"):
            report(side, [r for r in rows if r.d.order == side])
        # Even a perfect fit on all changed rows cannot save more than this.
        shallow = [r.losses for r in rows if r.d.order == "shallower"]
        print("shallower mixture ceiling", mean(p if a != c else 0
                                               for _, _, p, a, c, _ in shallow))
        for flag in (True, False):
            report(f"own={flag}", [r for r in rows if (r.d.history[1] is not None) == flag])
            report(f"approaching={flag}", [r for r in rows if r.approaching == flag])
        for b in TAGS:
            report(b, [r for r in rows if r.d.b == b])
            report(f"omit-{b}", [r for r in rows if r.d.b != b])
        for h in sorted({r.d.t // (3600 * SEC) for r in rows}):
            report(f"omit-hour-{h}", [r for r in rows if r.d.t // (3600 * SEC) != h])
        matched = [r for r in rows if r.before]
        report("before", matched, True)
        report("after", matched)
        print("unmatched", len(rows) - len(matched), "nearest", dict(Counter(r.nearest for r in rows)))
        print("B-A-C hour order own approaching nearest motion own pool first second deeper pre-gain")
        for r in rows:
            d = r.d
            print(d.key, d.t // (3600 * SEC), d.order, d.history[1] is not None,
                  r.approaching, r.nearest, *(f"{x:.4f}" for x in r.losses),
                  f"{r.before[2]-r.before[3]:+.4f}" if r.before else "NA")


if __name__ == "__main__":
    main(sys.argv[1])
