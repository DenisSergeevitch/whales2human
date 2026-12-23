"""T-360. Compare switching from joint search with continued regular trains."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import mean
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
    s: int
    cue: int
    block: int
    near: bool

    def group(self, depth):
        cuts = (15000, 30000, 60000, 120000)
        return (self.b.tag, bisect_right(cuts, self.s-self.b.start),
                bisect_right(cuts, self.s-self.a.start), math.floor(self.b.depth/200),
                math.floor(self.a.depth/200) if depth else None)

    def lag(self):
        return self.b.end-self.s


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned Supplement_data.csv")
    marks = defaultdict(dict)
    counts = Counter()
    with path.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            tag = r["ind"].removeprefix("sw17_")
            if tag not in ORIGIN:
                continue
            t = 1000*ORIGIN[tag]+round(1000*float(r["sfromtot"]))
            d = round(1000*float(r["duration"]))
            if not d:
                counts["empty"] += 1
                continue
            assert d > 0 and r["label"] in ("BUZZ", "RC")
            buzz = r["label"] == "BUZZ"
            z = float(r["depth_first"]) if r["depth_first"] not in ("NA", "") else math.nan
            m = Mark(int(r[""]), tag, t, t+d, buzz, z, buzz or 5 <= float(r["ClickN"]) <= d/200)
            if (t, d, buzz) in marks[tag]:
                counts["repeat"] += 1
                continue
            marks[tag][t, d, buzz] = m
            counts[r["label"]] += 1
    print("input", dict(counts))
    result = {k: sorted(v.values(), key=lambda r: r.start) for k, v in marks.items()}
    assert all(p.end <= q.start for seq in result.values() for p, q in pairwise(seq))
    return result


def windows(day, data, shift=0, details=False, phase=0):
    lo, hi = (v*1000 for v in SPAN[day])
    left = [m._replace(start=m.start+shift, end=m.end+shift) for m in data[day+"a"]]
    right = data[day+"b"]
    for seq, other in ((left, right), (right, left)):
        starts = [m.start for m in other]
        buzzes = {m.start for m in seq if m.buzz}
        count = Counter()
        for b in seq:
            if b.buzz:
                continue
            near = any(b.end <= t <= b.end+1000 for t in buzzes)
            count["B"] += 1
            for s in range(b.start+5000+phase, b.end, 5000):
                if b.start < lo or s+12000 > hi:
                    count["outside"] += 1
                    continue
                i = bisect_right(starts, s)-1
                if i < 0 or other[i].start < lo or other[i].buzz or other[i].end <= s:
                    count["no A"] += 1
                    continue
                a = other[i]
                if not math.isfinite(b.depth+a.depth):
                    count["missing depth"] += 1
                    continue
                cue = 0
                if a.end <= s+7000:
                    nxt = other[i+1] if i+1 < len(other) else None
                    if not (nxt and nxt.buzz and nxt.start-a.end <= 1000
                            and nxt.start <= s+5000 and nxt.end > s+7000):
                        count["other transition"] += 1
                        continue
                    cue = nxt.key
                count["switch" if cue else "continue"] += 1
                r = Trial(b, a, s, cue, (s+7000-lo)//600000, near)
                if details:
                    print("trial", b.tag, b.key, a.key, s-b.start, s-a.start, cue, r.lag(),
                          r.block, int(near), int(a.quality and b.quality))
                yield r
        if not shift and not phase:
            print("selection", seq[0].tag, dict(count))


def matches(rows, depth=False):
    controls = defaultdict(list)
    for r in rows:
        if not r.cue:
            controls[r.group(depth)].append(r)
    for r in rows:
        if r.cue:
            group = [c for c in controls[r.group(depth)] if c.b != r.b and c.a != r.a]
            if group:
                yield r, group


def score(rows, label=None, horizon=12000, depth=False, mode=None, details=False):
    def hit(r):
        return int(r.lag() <= horizon and (mode is None or r.near == mode))
    pairs = list(matches(rows, depth))
    if not pairs:
        if label:
            print(label, "no matches")
        return None
    yes = sum(hit(r) for r, _ in pairs)
    ref = mean(sum(map(hit, group))/len(group) for _, group in pairs)
    diff = yes/len(pairs)-ref
    if label:
        used = Counter(c for _, group in pairs for c in group)
        both = set(used) | {r for r, _ in pairs}
        print(label, len(rows), sum(bool(r.cue) for r in rows), len(pairs), yes,
              round(yes/len(pairs), 8), round(ref, 8), round(diff, 8),
              len({r.b.key for r in both if hit(r)}), len(used), max(used.values()),
              len({r.b.key for r in both}), len({r.a.key for r in both}))
        if details:
            for r, group in pairs:
                print("match", r.b.key, r.a.key, r.cue, r.lag(), hit(r),
                      sum(map(hit, group)), len(group))
    return diff


def sensitivity(day, data, rows, obs, details):
    pairs = list(matches(rows))
    first = list({r.b.key: (r, group) for r, group in reversed(pairs)}.values())
    for name, sub in (("all", pairs), ("first", first)):
        effects = []
        for r, group in sub:
            by_train = defaultdict(list)
            for c in group:
                by_train[c.b.key].append(c.lag() <= 12000)
            y = r.lag() <= 12000
            effects.append((y-mean(c.lag() <= 12000 for c in group),
                            y-mean(mean(v) for v in by_train.values())))
        print(day, name, len(sub), *(round(mean(col), 8) for col in zip(*effects)))
    lattice = all(m.start % 100 == m.end % 100 == 0 for k in "ab" for m in data[day+k])
    phases, interior = [], []
    assert lattice
    for phase in range(0, 5000, 100):
        cases = rows if not phase else [r for r in windows(day, data, phase=phase)
                                        if r.lag() > 7000]
        phases.append(score(cases))
        # All tests are right-continuous in phase except coverage at the upper edge.
        interior.append(score([r for r in cases if r.s+12000 < SPAN[day][1]*1000]))
    assert phases[0] == obs
    if details:
        for i, v in enumerate(phases):
            print("phase", day, i*100, v, interior[i])
    print(day, "phases", lattice, sum(v > 0 for v in phases), min(phases), max(phases), mean(phases))
    print(day, "interior", sum(v > 0 for v in interior), min(interior), max(interior),
          mean(interior), "changed", sum(v != w for v, w in zip(phases, interior)))
    return phases, interior


def run(day, data, details):
    all_rows = list(windows(day, data, details=details))
    for cue in (True, False):
        sub = [r for r in all_rows if bool(r.cue) == cue]
        print(day, "times", cue, len(sub), len({r.b.key for r in sub}),
              len({r.a.key for r in sub}), *(sum(lo < r.lag() <= hi for r in sub)
              for lo, hi in [(0, 5000), (5000, 7000), (7000, 12000), (12000, math.inf)]))
    score(all_rows, day+" early", horizon=5000)
    score(all_rows, day+" guard", horizon=7000)
    rows = [r for r in all_rows if r.lag() > 7000]
    obs = score(rows, day+" primary", details=details)
    for k in "ab":
        score([r for r in rows if r.b.tag.endswith(k)], day+k)
    score(rows, day+" depth", depth=True)
    score([r for r in rows if abs(r.b.depth-r.a.depth) <= 100], day+" close")
    score([r for r in rows if r.b.quality and r.a.quality], day+" quality")
    score(rows, day+" near", mode=True)
    score(rows, day+" other", mode=False)
    drops = [score([r for r in rows if r.block != k]) for k in {r.block for r in rows}]
    valid = [v for v in drops if v is not None]
    print(day, "drops", len(valid), len(drops), min(valid, default=None), max(valid, default=None))
    shifted = []
    for d in range(-120, 121):
        if abs(d) in (1, 2) or abs(d) >= 10:
            moved = [r for r in windows(day, data, d*1000) if r.lag() > 7000]
            v = score(moved, day+" shift "+str(d) if abs(d) <= 2 else None)
            if abs(d) >= 10 and v is not None:
                shifted.append(v)
                if details:
                    print("decoy", day, d, v)
    print(day, "shifts", len(shifted), sum(v >= obs-1e-12 for v in shifted))
    return obs, shifted, sensitivity(day, data, rows, obs, details)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    (a, x, p), (b, y, q) = [run(day, data, "--rows" in sys.argv) for day in SPAN]
    print("joint", (a+b)/2, sum(i+j >= a+b-1e-12 for i in x for j in y), len(x)*len(y))
    for a1, b1 in zip(p, q):
        print("both positive", sum(i > 0 and j > 0 for i, j in zip(a1, b1)))
