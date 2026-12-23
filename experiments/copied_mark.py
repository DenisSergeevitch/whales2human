"""T-847: planted shared marks, S01 development only. Python 3.11+."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31"}
MS = 10**6  # nanoseconds


class Row(NamedTuple):
    line: int
    day: str
    rec: str
    role: str
    start: int
    t: tuple

    def usable(self):
        return len(self.t) == 5 and all(b - a > 25*MS for a, b in pairwise(self.t))


def selected(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use the S01 dialogue file in SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    counts = Counter(r["REC"][:6] for r in raw)
    tags = {min((k for k in counts if k[2:5] == day), key=lambda k: (-counts[k], k))
            for day in DATES}
    print(len(raw), "rows, tags", sorted(tags))
    for i, r in enumerate(raw, 2):
        rec = r["REC"]
        if rec[:6] in tags:
            gaps = [int(Fraction(r[f"ICI{j}"])*10**9) for j in range(1, int(r["nClicks"]))]
            yield Row(i, DATES[rec[2:5]], rec, r["Whale"], int(Fraction(r["TsTo"])*10**9),
                      tuple(accumulate(gaps, initial=0)))


def overlaps(rows, lo=10*MS, hi=100*MS):
    segments = defaultdict(list)
    for r in rows:
        segments[r.rec].append(r)
    excluded = Counter()
    used = set()
    for group in segments.values():
        group.sort(key=lambda r: r.start)
        freq = Counter(r.start for r in group)
        for k, (a, b) in enumerate(pairwise(group)):
            if max(freq[a.start], freq[b.start]) > 1:
                excluded["ties"] += 1
            elif a.start + a.t[-1] <= b.start:
                excluded["no overlap"] += 1
            elif any(r.start + r.t[-1] > b.start for r in group[:k]):
                excluded["other active"] += 1
            elif (a.role == "1") == (b.role == "1"):
                excluded["roles"] += 1
            elif not (a.usable() and b.usable()):
                excluded["count/gaps"] += 1
            else:
                d, i, j = min((abs(a.start + a.t[i] - b.start - b.t[j]), i, j)
                              for i in range(1, 4) for j in range(1, 4))
                if not lo < d <= hi:
                    excluded["distance"] += 1
                elif a.line in used or b.line in used:
                    excluded["reuse"] += 1
                else:
                    used.update([a.line, b.line])
                    yield a, i, b, j
    print("segments", len(segments), "exclusions", dict(excluded))


def predict(r, i, donors):
    # Visible indices exclude the target click. Donors are in CSV order.
    def distance(s):
        return sum(abs(r.t[k]-s.t[k]) for k in range(1, 5) if k != i)
    left, right = r.t[i-1], r.t[i+1]
    p = median(Fraction(s.t[i]-s.t[i-1], s.t[i+1]-s.t[i-1])
               for s in sorted(donors, key=distance)[:7])
    return left + p*(right-left), Fraction(left+right, 2)


def hits(x, y, ms):
    # Residuals are observed minus predicted. A rigid translation cancels.
    total = 0
    for moved, intact in ((x, y), (y, x)):
        for delta in (-ms*MS, ms*MS):
            d = abs(moved+delta) - abs(intact)
            total += 2*(d > 0) + (d == 0)
    return Fraction(total, 8)


def run(rows, pairs, fixed=False):
    scores = {}
    all_scores = []
    for day in sorted({r.day for r in rows}):
        donors = [r for r in rows if r.day != day and r.usable()]
        values = []
        for a, i, b, j in pairs:
            if a.day != day or len(donors) < 7:
                continue
            x = [a.t[i]-p for p in predict(a, i, donors)]
            y = [b.t[j]-p for p in predict(b, j, donors)]
            if fixed:
                delta = b.start + b.t[j] - a.start - a.t[i]
                v = []
                for u, w in zip(x, y):
                    z = (abs(u+delta)-abs(w), abs(w-delta)-abs(u))
                    v.append(Fraction(sum(2*(d > 0)+(d == 0) for d in z), 4))
            else:
                v = [hits(u, w, ms) for ms in (0, 5, 10, 20) for u, w in zip(x, y)]
                # Off equality boundaries this balanced test has a closed form.
                for q, (u, w) in enumerate(zip(x, y)):
                    for k, ms in enumerate((5, 10, 20), 1):
                        size = abs(u)+abs(w)
                        if size == ms*MS:
                            raise ValueError("Check the equality boundary")
                        assert v[2*k+q] == Fraction(1+(size < ms*MS), 2)
            values.append(v)
            all_scores.append(v)
            if fixed:
                print("actual", a.line, i+1, b.line, j+1, delta/MS, *v)
            elif "--details" in sys.argv:
                print(a.line, i+1, b.line, j+1, "errors ms", float(x[0]/MS),
                      float(y[0]/MS), "10 ms score", *v[4:6])
        print(day, "donors", len(donors), "pairs", len(values))
        if values:
            scores[day] = [mean(c) for c in zip(*values)]
            print("donor then midpoint" if fixed else "0/5/10/20, donor then midpoint", *[round(float(x), 6) for x in scores[day]])
    n = 2 if fixed else 4
    print("placements", n*len(all_scores), "credited",
          *[sum(c)*n for c in zip(*all_scores)])
    for skip in [None, *scores]:
        kept = [v for k, v in scores.items() if k != skip]
        if kept:
            print("omit score", skip, *[round(float(mean(c)), 6) for c in zip(*kept)])


if __name__ == "__main__":
    rows = list(selected(Path(sys.argv[1])))
    pairs = list(overlaps(rows))
    print(len(rows), "selected", len(pairs), "pairs")
    run(rows, pairs)
    if pairs:
        largest = Counter(a.day for a, _, _, _ in pairs).most_common(1)[0][0]
        print("refit without", largest)
        run([r for r in rows if r.day != largest], pairs)
    for lo, hi in ((MS//10, 10*MS), (10*MS, 20*MS)):
        print("fixed onsets", lo/MS, hi/MS)
        run(rows, list(overlaps(rows, lo, hi)), fixed=True)
