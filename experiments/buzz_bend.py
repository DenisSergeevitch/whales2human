"""T-379. Changes in vertical speed around a feeding start on another tag."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
ORIGIN = {"199a": 39947, "199b": 45795, "199c": 53832,
          "182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
SPAN = {"199": (53832, 94395), "182": (62236, 108052), "186": (83333, 128792)}
SCALE = 10**14


class Mark(NamedTuple):
    start: int
    end: int
    key: str
    times: list
    depths: list
    rates: list


class Window(NamedTuple):
    key: str
    features: tuple
    before: int
    after: int

    def score(self):
        return .5 if self.before == self.after else float(self.after > self.before)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S101B Data Sheet 1")
    marks = defaultdict(list)
    bins = defaultdict(dict)
    with zipfile.ZipFile(path) as z:
        for name in ("btab", "ltab"):
            with z.open("IsojunnoMiller_2018_"+name+".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, newline="")):
                    tag = r["ind"][5:]
                    if tag not in ORIGIN or not r["ind"].startswith(("sw05_", "sw17_")):
                        continue
                    start = ORIGIN[tag]*1000+round(Decimal(r["sfromtot"])*1000)
                    width = round(Decimal(r["duration"])*1000)
                    if name == "btab":
                        marks[tag].append((start, start+width, r[""]))
                    elif width == 500:
                        depth = Decimal(r["depth"])*SCALE
                        rate = Decimal(r["clickrate"])
                        assert start not in bins[tag] and int(depth) == depth and rate.is_finite()
                        bins[tag][start] = (int(depth), float(rate))
    result = defaultdict(list)
    for tag in ORIGIN:
        times = sorted(bins[tag])
        for s, e, key in sorted(marks[tag]):
            ts = times[bisect_left(times, s):bisect_right(times, e-500)]
            assert all(y-x == 500 for x, y in zip(ts, ts[1:]))
            result[tag].append(Mark(s, e, key, ts, [bins[tag][t][0] for t in ts],
                                    [bins[tag][t][1] for t in ts]))
    return result


def window(mark, n, gap, bounds, delay):
    lo, hi = bounds
    t = mark.times
    if n < 5 or n > len(t) or t[n-5] < lo or t[n-1]-t[n-5] != 2000:
        return "history"
    j = n+int(gap > 0)+delay//500
    if j+5 > len(t) or t[j+4]+500 > hi or t[j+4]-t[n-1] != (j+5-n)*500:
        return "follow"
    z = mark.depths
    v = z[n-3]-z[n-5]
    w = z[n-1]-z[n-3]
    pre = abs(w-v)
    post = abs(z[j+4]-2*z[j+2]+z[j])
    x = (z[n-1]/(200*SCALE), v/SCALE, w/SCALE, sum(mark.rates[n-5:n])/100)
    return Window(mark.key, x, pre, post)


def select(data, day, clock=0, shift=0, delay=0, details=False):
    tags = [k for k in ORIGIN if k.startswith(day)]
    lo, hi = [v*1000 for v in SPAN[day]]
    delta = {k: clock if k.endswith("a") else 0 for k in tags}
    pairs = []
    for b in tags:
        others = sorted((m.start+delta[a]-delta[b]+shift, m.key)
                        for a in tags if a != b for m in data[a])
        starts = [x for x, key in others]
        bounds = lo-delta[b], hi-delta[b]
        counts = Counter()
        cache = {}
        for m in data[b]:
            i = bisect_right(starts, m.start)
            end = bisect_left(starts, m.end)
            if i >= end:
                counts["no onset"] += 1
                continue
            s, a = others[i]
            counts["extra starts"] += end-i-1
            if i+1 < end and starts[i+1] == s:
                counts["tie"] += 1
                continue
            n = bisect_right(m.times, s-500)
            gap = s-m.times[n-1]-500 if n else 0
            if gap >= 500:
                counts["history"] += 1
                continue
            w = window(m, n, gap, bounds, delay)
            if isinstance(w, str):
                counts[w] += 1
                continue
            controls = []
            for c in data[b]:
                if c == m or len(c.times) < n:
                    continue
                sham = c.times[n-1]+500+gap
                if bisect_right(starts, sham+5000) > bisect_left(starts, sham-5000):
                    continue
                key = c.key, n, bool(gap)
                if key not in cache:
                    cache[key] = window(c, n, gap, bounds, delay)
                u = cache[key]
                if isinstance(u, Window):
                    distance = sum(abs(x-y) for x, y in zip(w.features, u.features))
                    controls.append((distance, c.start, u))
            group = [v for d, t, v in sorted(controls)[:5]]
            if not group:
                counts["unmatched"] += 1
                continue
            counts["matched"] += 1
            pairs.append((a, w, group))
            if details:
                print("pair", a, m.key, n, gap, w.before/SCALE, w.after/SCALE,
                      w.score(), fmean(u.score() for u in group), *(u.key for u in group))
        if details:
            print("selection", b, len(data[b]), dict(counts))
    return pairs


def score(pairs):
    return (fmean(w.score() for a, w, g in pairs),
            fmean(fmean(c.score() for c in g) for a, w, g in pairs))


def report(day, name, pairs):
    if not pairs:
        print(day, name, "empty")
        return
    x, y = score(pairs)
    print(day, name, len(pairs), len({a for a, w, g in pairs}), x, y, x-y)


def timing(data, day, details):
    assert all(t % 10 == 0 for tag in data if tag.startswith(day)
               for m in data[tag] for t in (m.start, m.end, *m.times))
    samples = {}
    for k in range(-1000, 1001, 5):
        pairs = select(data, day, shift=k)
        samples[k] = {(a, w.key): (a, w, g) for a, w, g in pairs}
    common = sorted(set.intersection(*(set(s) for s in samples.values())))
    print(day, "fixed", len(common), "rank changes",
          sum(len({s[key][1].score() for s in samples.values()}) > 1 for key in common))
    for label in ("all", "fixed"):
        effects = {}
        for k, s in samples.items():
            selected = list(s.values()) if label == "all" else [s[key] for key in common]
            if selected:
                x, y = score(selected)
                effects[k] = x-y
                if details:
                    print("timing", day, label, k, len(selected), x, y)
        if effects:
            changed = [k for k, v in effects.items() if k and v*effects[0] <= 1e-14]
            first = min(map(abs, changed), default=None)
            print(day, label, "range", min(effects.values()), max(effects.values()),
                  "nominal", effects[0], "first", [k for k in changed if abs(k) == first])


def run(data, day, details):
    pairs = select(data, day, details=details)
    report(day, "primary", pairs)
    by_a = defaultdict(list)
    for p in pairs:
        by_a[p[0]].append(p)
    if pairs:
        controls = Counter(c.key for a, w, g in pairs for c in g)
        print(day, "counts", Counter(w.score() for a, w, g in pairs),
              len(controls), max(controls.values()), sum(controls.values()))
        print(day, "before after", *(fmean(getattr(w, field) for a, w, g in pairs)/SCALE
                                      for field in ("before", "after")))
        print(day, "equal", *map(fmean, zip(*(score(g) for g in by_a.values()))))
        for tag in ORIGIN:
            if tag.startswith(day):
                report(day, tag, [p for p in pairs if p[1].key[5:9] == tag])
    if len(by_a) > 1:
        drops = [score([p for p in pairs if p[0] != key]) for key in by_a]
        print(day, "omit", [(min(v), max(v)) for v in
                            ([x-.5 for x, y in drops], [x-y for x, y in drops])])
    report(day, "delay", select(data, day, delay=2000))
    for k in (-1000, 1000):
        report(day, str(k), select(data, day, clock=k))
    timing(data, day, details)
    if len(pairs) < 5 or len(by_a) < 3:
        return None
    x, y = score(pairs)
    shifts = []
    for k in range(-60, 61):
        if abs(k) >= 10:
            moved = select(data, day, shift=k*1000)
            if moved:
                u, v = score(moved)
                shifts.append(u-v)
                if details:
                    print("shift", day, k, len(moved), u-v)
    print(day, "offsets", sum(v >= x-y-1e-12 for v in shifts), len(shifts))
    return x-y, shifts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.archive)
    results = [r for day in SPAN if (r := run(data, day, args.details))]
    if results:
        effects, nulls = zip(*results)
        hits = sum(sum(combo) >= sum(effects)-1e-12 for combo in product(*nulls))
        print("joint", fmean(effects), hits, math.prod(map(len, nulls)))
