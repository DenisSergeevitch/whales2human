"""T-350. Is an ongoing regular train more likely to end after another tag starts buzzing?"""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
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


class Trial(NamedTuple):
    b: Mark
    a: Mark
    block: int
    near_buzz: bool

    def lag(self):
        return self.b.end-self.a.start

    def group(self):
        age = self.a.start+2000-self.b.start
        return (self.b.tag, bisect_right([15000, 30000, 60000, 120000], age),
                math.floor(self.b.depth/200))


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


def select(day, tags, shift, details):
    lo, hi = (t*1000 for t in SPAN[day])
    streams = [tags[day+"a"], tags[day+"b"]]
    streams[0] = [m._replace(start=m.start+shift, end=m.end+shift) for m in streams[0]]
    for seq, other in (streams, streams[::-1]):
        times = [a.start for a in other]
        starts = {m.start for m in seq if m.buzz}
        counts = Counter()
        for b in seq:
            if b.buzz:
                continue
            if not lo <= b.start < hi:
                counts["outside"] += 1
                continue
            i = bisect_left(times, b.start+5000)
            if i == len(times) or times[i]+7000 > hi:
                counts["coverage"] += 1
                continue
            a = other[i]
            if b.end <= a.start-5000:
                counts["ended"] += 1
                continue
            if not math.isfinite(a.depth+b.depth):
                counts["depth"] += 1
                continue
            if a.end <= a.start+2000:
                counts["short A"] += 1
                continue
            near = any(b.end <= u <= b.end+1000 for u in starts)
            row = Trial(b, a, (a.start+2000-lo)//600000, near)
            counts["eligible"] += 1
            if details:
                print("trial", b.tag, b.key, a.key, int(a.buzz), row.lag(),
                      *row.group()[1:], row.block, int(near), int(b.quality and a.quality))
            yield row
        if shift == 0:
            print("selection", seq[0].tag, dict(counts))


def mixed(rows, fine=False, strata=None):
    cells = defaultdict(list)
    for r in rows:
        tag, age, depth = r.group()
        if fine:
            age = (r.a.start+2000-r.b.start)//5000
        key = (tag, age, depth)
        if strata is not None:
            key += (strata[r.a.key],)
        cells[key].append(r)
    for key, cell in cells.items():
        groups = [[r for r in cell if r.a.buzz == cue] for cue in (True, False)]
        if all(groups):
            yield key, groups


def score(rows, outcome, name=None, details=False, fine=False, strata=None):
    weight = 0
    sums = [0., 0.]
    counts = [0, 0, 0, 0]
    for key, groups in mixed(rows, fine, strata):
        n, m = map(len, groups)
        w = n*m/(n+m)
        weight += w
        for i, group in enumerate(groups):
            hits = sum(map(outcome, group))
            counts[2*i] += hits
            counts[2*i+1] += len(group)
            sums[i] += w*hits/len(group)
            if details:
                print("cell", *key, i, *(f"{r.b.key}/{r.a.key}/{int(outcome(r))}" for r in group))
    rates = [v/weight for v in sums] if weight else [None, None]
    diff = rates[0]-rates[1] if weight else None
    if name:
        print(name, len(rows), *counts, *(round(v, 8) if v is not None else "-"
                                         for v in (*rates, diff)))
    return diff


def label_tail(day, rows, cut):
    # Fixed cell counts make the contrast numerator H_buzz - n_buzz*H_total/n.
    dist, observed = {0: 1}, 0
    for _, (buzz, regular) in mixed(rows):
        a = sum(map(cut, buzz))
        hits = a+sum(map(cut, regular))
        observed += a
        nxt = Counter()
        for k in range(hits+1):
            ways = math.comb(len(buzz), k)*math.comb(len(regular), hits-k)
            for old, count in dist.items():
                nxt[old+k] += count*ways
        dist = nxt
    tail = sum(v for k, v in dist.items() if k >= observed)
    print(day, "labels", observed, tail, sum(dist.values()), tail/sum(dist.values()))


def check_other_tags(path):
    marks = defaultdict(dict)
    counts = Counter()
    with path.open(encoding="utf8") as src:
        for r in csv.DictReader(src):
            k = r["ind"]
            if k.removeprefix("sw17_") in ORIGIN:
                continue
            s = round(1000*float(r["sfromtot"]))
            width = round(1000*float(r["duration"]))
            assert width >= 0 and r["label"] in ("RC", "BUZZ", "BUZZ?")
            if not width:
                counts["empty"] += 1
                continue
            key = (s, s+width, r["label"])
            if key in marks[k]:
                counts["repeat"] += 1
            marks[k][key] = r[""]
    for k in sorted(marks):
        seq = sorted(marks[k])
        ambiguous = {m for i, a in enumerate(seq) for b in seq[i+1:]
                     if a[1] > b[0] for m in (a, b)}
        counts["first"] += 1
        tested = []
        for p, m in pairwise(seq):
            if "BUZZ?" in (p[2], m[2]):
                counts["uncertain"] += 1
            elif p in ambiguous or m in ambiguous:
                counts["overlap"] += 1
            elif m[1]-m[0] <= 2000:
                counts["short"] += 1
            else:
                x = m[0]-1000
                guess = any(lo <= x < hi and label == "RC" for lo, hi, label in seq)
                if guess and m[2] == "RC":
                    print("false alert", k, marks[k][p], marks[k][m])
                tested.append((m[2] == "BUZZ", guess))
        confusion(k, tested)
    print("other exclusions", dict(counts))


def confusion(label, tested):
    print("earlier", label, len(tested),
          *(tested.count((y, p)) for y in (True, False) for p in (True, False)))


def predecessor(day, tags, rows, cut):
    prior = {}
    for k in "ab":
        for p, a in pairwise(tags[day+k]):
            if p.start >= SPAN[day][0]*1000:
                prior[a.key] = (p.buzz, a.start-p.end <= 1000)
    known = [r for r in rows if r.a.key in prior]
    print(day, "history", Counter((*prior[r.a.key], r.a.buzz) for r in known))
    score(known, cut, day+" predecessor", strata=prior)
    recent = {k: v == (False, True) for k, v in prior.items()}
    score(known, cut, day+" recent RC", strata=recent)
    early = {r.a.key: any(not p.buzz and p.start <= r.a.start-1000 < p.end
                          for p in tags[r.a.tag]) for r in known}
    confusion(day, [(r.a.buzz, early[r.a.key]) for r in known])
    for r in known:
        if r.a.buzz != early[r.a.key]:
            print("exception", day, r.b.key, r.a.key, r.lag())
    score(known, cut, day+" earlier", strata=early)


def challenge(day, tags, rows, cut, details):
    predecessor(day, tags, rows, cut)
    label_tail(day, rows, cut)
    score(rows, cut, day+" fine", fine=True)
    def moved(d):
        return [r for r in select(day, tags, d, False) if r.lag() > 2000]

    def endings(seq):
        return {(r.b.key, r.a.key, int(r.a.buzz)) for _, groups in mixed(seq)
                for group in groups for r in group if cut(r)}

    if day == "186":
        base, late = endings(rows), endings(moved(2000))
        print(day, "lost", sorted(base-late), "added", sorted(late-base))
    observed = score(rows, cut)
    grid = [(d, score(moved(d), cut)) for d in range(-2000, 2001, 100)]
    print(day, "grid", len(grid), sum(v > 0 for d, v in grid),
          [(d, round(v, 7)) for d, v in grid if v <= 0])
    shifts = []
    for d in range(-120, 121):
        if abs(d) >= 10:
            value = score(moved(d*1000), cut)
            assert value is not None
            shifts.append(value)
            if details:
                print("shifted", day, d, value)
    print(day, "decoys", sum(v >= observed-1e-12 for v in shifts), len(shifts),
          min(shifts), max(shifts))
    return observed, shifts


def run(day, tags, details):
    def cut(r):
        return r.lag() <= 7000

    all_rows = list(select(day, tags, 0, details))
    rows = [r for r in all_rows if r.lag() > 2000]
    for flag in (True, False):
        same = [r for r in all_rows if r.a.buzz == flag]
        print(day, "timing", flag, len(same), len({r.a.key for r in same}),
              *(sum(l < r.lag() <= h for r in same) for l, h in
                [(-5000, 0), (0, 2000), (2000, 7000), (7000, math.inf)]))
    score(all_rows, lambda r: r.lag() <= 0, day+" before")
    score(all_rows, lambda r: 0 < r.lag() <= 2000, day+" guard")
    score(rows, cut, day+" primary", details)
    for tag in "ab":
        score([r for r in rows if r.b.tag.endswith(tag)], cut, day+tag)
    score([r for r in rows if abs(r.b.depth-r.a.depth) <= 100], cut, day+" close")
    score([r for r in rows if r.b.quality and r.a.quality], cut, day+" quality")
    score(rows, lambda r: cut(r) and r.near_buzz, day+" near")
    score(rows, lambda r: cut(r) and not r.near_buzz, day+" other")
    for shift in (-2000, -1000, 1000, 2000):
        moved = [r for r in select(day, tags, shift, False) if r.lag() > 2000]
        score(moved, cut, day+" shift "+str(shift))
    drops = [score([r for r in rows if r.block != k], cut) for k in {r.block for r in rows}]
    valid = [d for d in drops if d is not None]
    print(day, "drops", len(valid), len(drops), min(valid, default=None), max(valid, default=None))
    return challenge(day, tags, rows, cut, details)


if __name__ == "__main__":
    tags = read(Path(sys.argv[1]))
    check_other_tags(Path(sys.argv[1]))
    (a, x), (b, y) = [run(day, tags, "--rows" in sys.argv) for day in SPAN]
    print("joint", (a+b)/2, sum(i+j >= a+b-1e-12 for i in x for j in y), len(x)*len(y))
