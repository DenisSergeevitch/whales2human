"""One-minute displacement on the Norwegian trio. CSV header is row one."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

START = dict(a=47147, b=52995, c=61032)
SHA = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S23 version")
    tags = {k: {} for k in START}
    with path.open(newline="") as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            k = r["tagid"][-1]
            if k in tags and r["tagid"] == "sw05_199" + k:
                t = START[k] + round(float(r["sfromtot"]))
                assert t not in tags[k] and r["buzz"] in ("0", "1")
                tags[k][t] = float(r["depth"]), int(r["buzz"]), i
    return tags


class Trial(NamedTuple):
    tag: str
    hour: int
    rows: tuple
    marks: int
    steady_or_faster: bool
    base: float
    actual: float

    @property
    def gain(self):
        return abs(self.actual - self.base) - abs(self.actual - .75*self.base)


def trials(tags, shift):
    counts = Counter()
    for k, b in tags.items():
        for t in sorted(b):
            d, _, row = b[t]
            if d < 50:
                counts["shallow"] += 1
                continue
            if t-120 not in b or t-60 not in b:
                counts["history"] += 1
                continue
            if t+60 not in b:
                counts["future"] += 1
                continue
            donors = []
            for j, a in tags.items():
                if j == k:
                    continue
                limit = t - 120 - shift
                s = limit - (limit - min(a)) % 60
                if s in a and s+60 in a:
                    start, mark, loc = a[s]
                    donors.append((abs(a[s+60][0]-start), mark, loc))
            if len(donors) != 2:
                counts["coverage"] += 1
                continue
            motion, marks, rows = zip(*donors)
            counts[sum(marks)] += 1
            if sum(marks):
                last = abs(d-b[t-60][0])
                older = abs(b[t-60][0]-b[t-120][0])
                yield Trial(k, t//3600, (row, *rows), sum(marks), last >= older,
                            median([last, older, mean(motion)]), abs(b[t+60][0]-d))
    print("shift", shift, "counts", counts)


def score(label, group):
    if group:
        errors = [mean(abs(x.actual-w*x.base) for x in group) for w in (1, .75)]
        print(label, len(group), "wins", sum(x.gain > 0 for x in group),
              "ties", sum(x.gain == 0 for x in group), "MAEs and gain",
              *[round(v, 5) for v in (*errors, mean(x.gain for x in group))])


def report(tags, shift):
    marked = list(trials(tags, shift))
    both = [x for x in marked if x.marks == 2]
    score("both", both)
    score("single placebo", [x for x in marked if x.marks == 1])
    if shift or not both:
        return
    score("no prior slowing", [x for x in both if x.steady_or_faster])
    clock = {r[2]: t for tag in tags.values() for t, r in tag.items()}
    # Post hoc sensitivity to donor reuse and to a single influential minute.
    used = set()
    unique = []
    for x in sorted(both, key=lambda x: clock[x.rows[0]]):
        if used.isdisjoint(x.rows[1:]):
            unique.append(x)
            used.update(x.rows[1:])
    print("distinct donor bins", len({i for x in both for i in x.rows[1:]}))
    score("no donor reuse", unique)
    score("omit largest gain", sorted(both, key=lambda x: x.gain)[:-1])
    rotated = []
    for k in tags:
        group = [x for x in marked if x.tag == k]
        score(k, [x for x in both if x.tag == k])
        # Each double flag visits every other marked opportunity exactly once.
        for i, x in enumerate(group):
            if x.marks == 2:
                rotated.append(mean(y.gain for j, y in enumerate(group) if i != j))
    print("rotation gain", mean(rotated))
    for h in sorted({x.hour for x in both}):
        score("omit " + str(h), [x for x in both if x.hour != h])
    for x in both:
        print(x.tag, x.hour, x.rows, "base reduced actual gain",
              *[round(v, 5) for v in (x.base, .75*x.base, x.actual, x.gain)])


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for offset in (0, -60, 60):
        report(data, offset)
