"""T-396. Does sustained buzzing predict a search ending? Reader adapted from T-350."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
SPAN = {"182": (62236, 108052), "186": (83333, 128792)}
SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


class Mark(NamedTuple):
    key: int
    tag: str
    start: int
    end: int
    buzz: bool
    depth: float
    quality: bool


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(path)
    tags, counts = defaultdict(dict), defaultdict(Counter)
    with path.open(encoding="utf8") as src:
        for r in csv.DictReader(src):
            k = r["ind"].removeprefix("sw17_")
            if k not in ORIGIN:
                continue
            c = counts[k]
            c["total"] += 1
            start = ORIGIN[k]*1000+round(1000*float(r["sfromtot"]))
            width = round(1000*float(r["duration"]))
            if not width:
                assert r["ClickN"] == "0"
                c["empty"] += 1
                c["tiny"] += float(r["duration"]) > 0
                continue
            assert width > 0 and r["label"] in ("BUZZ", "RC")
            buzz = r["label"] == "BUZZ"
            quality = buzz or 5 <= float(r["ClickN"]) <= width/200
            z = float(r["depth_first"]) if r["depth_first"] not in ("NA", "") else math.nan
            m = Mark(int(r[""]), k, start, start+width, buzz, z, quality)
            key = (start, width, buzz)
            if key in tags[k]:
                assert tags[k][key][1:] == m[1:]
                c["repeat"] += 1
                continue
            tags[k][key] = m
            c[r["label"]] += 1
    result = {}
    for k in ORIGIN:
        seq = sorted(tags[k].values(), key=lambda r: r.start)
        if any(p.end > q.start for p, q in pairwise(seq)):
            raise ValueError("Ambiguous within-tag intervals")
        print("marks", k, dict(counts[k]))
        result[k] = seq
    return result


class Trial(NamedTuple):
    b: Mark
    a: Mark
    prior: Mark
    block: int
    wait: int

    def lag(self):
        return self.b.end-self.a.start

    def long(self):
        return self.a.end-self.a.start > self.wait

    def group(self):
        age = self.a.start+self.wait-self.b.start
        return self.b.tag, bisect_right([15000, 30000, 60000, 120000], age), self.b.depth//200


def sample(tags, day, shift=0, wait=5000, details=False):
    lo, hi = (v*1000 for v in SPAN[day])
    x, y = (tags[day+c] for c in "ab")
    x = [m._replace(start=m.start+shift, end=m.end+shift) for m in x]
    counts = Counter()
    trials = []
    for seq, other in ((x, y), (y, x)):
        starts = [(other[i-1] if i else None, a) for i, a in enumerate(other) if a.buzz]
        for b in seq:
            if b.buzz:
                continue
            counts["regular"] += 1
            if not lo <= b.start < hi:
                counts["outside"] += 1
                continue
            p, a = next(((p, a) for p, a in starts if a.start >= b.start+5000), (None, None))
            if not a or a.start+wait+10000 > hi:
                counts["coverage"] += 1
            elif b.end <= a.start:
                counts["ended"] += 1
            elif not p or p.buzz or not p.start <= a.start-1000 < p.end <= a.start:
                counts["previous"] += 1
            elif not math.isfinite(a.depth+b.depth):
                counts["depth"] += 1
            else:
                r = Trial(b, a, p, (a.start-lo)//600000, wait)
                trials.append(r)
                counts["early" if r.lag() <= wait else "forecast"] += 1
                if details:
                    print("trial", day, b.key, a.key, p.key, r.lag(), a.end-a.start,
                          p.end-p.start, r.block, *r.group())
    assert len({r.a.key for r in trials}) == len(trials)
    if details:
        print("screen", day, dict(counts))
    return trials


def score(rows, early=False, split=False, support=False):
    cells = defaultdict(lambda: [[], []])
    for r in rows:
        if not early and r.lag() <= r.wait:
            continue
        key = r.group() + ((r.prior.end-r.prior.start >= 30000,) if split else ())
        cells[key][not r.long()].append(r)
    matched = [v for v in cells.values() if all(v)]
    n = [sum(len(g[i]) for g in matched) for i in (0, 1)]
    if support or not matched:
        return n
    hits, totals = [0, 0], [0, 0]
    weight = 0
    for g in matched:
        w = len(g[0])*len(g[1])/(len(g[0])+len(g[1]))
        weight += w
        for i in (0, 1):
            h = sum(r.lag() <= r.wait+(0 if early else 10000) for r in g[i])
            hits[i] += h
            totals[i] += w*h/len(g[i])
    a, b = [100*v/weight for v in totals]
    return [*n, *hits, a, b, a-b]


def sweep(tags, shift):
    # At 2 s the follow-up constraint admits every later candidate.
    # Precompute the wait boundaries so no ending scores enter the scan.
    pool = []
    for day, (_, hi) in SPAN.items():
        for r in sample(tags, day, shift, 2000):
            last = min(r.lag()-1, hi*1000-r.a.start-10000, 12000)
            cuts = [r.b.start+x-r.a.start for x in (15000, 30000, 60000, 120000)]
            pool.append((last, r.a.end-r.a.start, r.b.tag, r.b.depth//200, cuts))
    best = -1
    for wait in range(2000, 12001):
        cells = defaultdict(lambda: [0, 0])
        for last, width, tag, band, cuts in pool:
            if wait <= last:
                cells[tag, band, bisect_right(cuts, wait)][width <= wait] += 1
        counts = [0]*4
        for (tag, _, _), (long, short) in cells.items():
            if long and short:
                i = 0 if tag[:3] == "182" else 2
                counts[i] += long
                counts[i+1] += short
        if min(counts) > best:
            best, first, sizes = min(counts), wait, counts
    print("ceiling", shift, best, first, *sizes)


if __name__ == "__main__":
    tags = read(Path(sys.argv[1]))
    for day in SPAN:
        rows = sample(tags, day, details=True)
        print("primary", day, *score(rows))
        print("early", day, *score(rows, early=True))
        print("prior", day, *score(rows, split=True))
        for shift in (-2000, 2000):
            print("shift", day, shift, *score(sample(tags, day, shift)))
        for block in sorted({r.block for r in rows if r.lag() > r.wait}):
            print("omit", day, block, *score([r for r in rows if r.block != block]))
        for sec in range(2, 13):
            print("support", day, sec, *score(sample(tags, day, wait=sec*1000), support=True))
    for shift in (0, -2000, 2000):
        sweep(tags, shift)
