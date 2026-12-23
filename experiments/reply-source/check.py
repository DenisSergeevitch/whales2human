"""Independent recount in sample units from the original S04 sheets after hash checks."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

import xlrd


class Coda:
    def __init__(self, clip, row, data):
        n, self.role, _, _, *times = data
        self.clip, self.row = clip, row
        assert n >= 3 and n == int(n) and all(t == "" for t in times[int(n):])
        self.t = tuple(round(t * 60000) for t in times[:int(n)])
        self.g = tuple(b-a for a, b in zip(self.t, self.t[1:]))
        self.d = sum(self.g)
        assert min(self.g) > 0 and self.role in (0, 1, "")

    def copy(self, other):
        return len(self.g) == len(other.g) and all(
            abs(a-b) <= 120 for a, b in zip(self.g, other.g))


clips = {}
for path in sorted(Path(sys.argv[1]).glob("sw*_Coda_*.xls")):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    key = path.stem.replace("sw", "").replace("_Coda_", "_")
    clips[key] = sorted((Coda(key, i+1, sheet.row_values(i)) for i in range(1, sheet.nrows)),
                        key=lambda r: (r.t[0], r.row))
assert len(clips) == 30
left = ["140a_" + s for s in ("2", "3", "15", "16")]
right = ["140b_" + s for s in ("19", "21", "26")]
hits = defaultdict(list)
degree = Counter()
for ca, cb in product(left, right):
    for i, a in enumerate(clips[ca]):
        for j, b in enumerate(clips[cb]):
            if len(a.t) >= 4 and a.copy(b):
                hits[ca, cb].append((i, j))
                degree.update([a, b])

links = complementary = triples = alternating = 0
for (ca, cb), candidates in hits.items():
    a, b = clips[ca], clips[cb]
    offsets = {(i, j): b[j].t[0]-a[i].t[0] for i, j in candidates
               if degree[a[i]] == degree[b[j]] == 1}
    if len(offsets) < 4:
        continue
    for p, d in offsets.items():
        err = d-median(v for q, v in offsets.items() if q != p)
        assert abs(err) <= 900 and abs(err+60000) > 900 and abs(err-60000) > 900
    good = {(i, j): a[i].role for i, j in offsets if {a[i].role, b[j].role} == {0, 1}}
    links += len(offsets)
    complementary += len(good)
    for i, j in good:
        if (i+1, j+1) in good and (i+2, j+2) in good:
            roles = [good[i+k, j+k] for k in range(3)]
            triples += 1
            alternating += roles[0] != roles[1] != roles[2]
            print(ca, cb, "three credits", roles)
assert (links, complementary, triples, alternating) == (22, 11, 2, 0)

wearers = [x for rows in clips.values() for x in rows if x.role == 1]
disputed = {x for x in wearers if any(x.clip[:3] == y.clip[:3] and x.clip[3] != y.clip[3]
                                      and x.copy(y) for y in wearers)}
collision = {z for rows in clips.values() for x, y in combinations(rows, 2)
             if any(abs(a-b) <= 120 for a, b in product(x.t, y.t)) for z in (x, y)}
counts = Counter()
cases = []
for k, rows in clips.items():
    if k in right:
        continue
    for a, b, c in zip(rows, rows[1:], rows[2:]):
        counts["windows"] += 1
        if (a.role, b.role, c.role) != (1, 0, 1):
            continue
        counts["roles"] += 1
        if not all(6000 <= y.t[0]-x.t[-1] <= 600000 for x, y in ((a, b), (b, c))):
            continue
        counts["pauses"] += 1
        if (disputed | collision).intersection((a, b, c)) or a.copy(b) or b.copy(c):
            continue
        sign = (len(b.t) > len(a.t)) - (len(b.t) < len(a.t))
        tv = sum(abs(x/a.d-y/c.d) for x, y in zip(a.g, c.g))/2
        repeat = len(a.g) == len(c.g) and tv <= .10
        slow = repeat and 10*c.d >= 11*a.d and min(c.g) >= min(a.g)
        counts[sign] += 1
        cases.append((a, b, c, sign, repeat, slow))
        print(k, a.row, b.row, c.row, sign, int(repeat), int(slow))

assert counts == {"windows": 704, "roles": 102, "pauses": 36, -1: 16, 0: 7, 1: 12}
assert [(a.clip, a.row, b.row, c.row) for a, b, c, _, _, slow in cases if slow] == [
    ("143a_8", 3, 4, 6)]
assert [x.row for x in clips["143a_8"][1:6]] == [3, 4, 6, 7, 5]
assert clips["143a_8"][4].role == 1
# No possible control even before matching durations, time and distinct rows.
def blocks(sign):
    return {(a.clip, len(a.t)) for a, _, _, s, _, _ in cases if s == sign}


assert sum(repeat for a, b, c, s, repeat, slow in cases if s == -1) == 12
assert sum(repeat for a, b, c, s, repeat, slow in cases if s == 0) == 4
assert blocks(-1).isdisjoint(blocks(0))
print("Verified", counts, "no alternating two-tag triple, no matched comparison")
