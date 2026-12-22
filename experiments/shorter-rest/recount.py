"""A second count from the text of plan.md and T-1326's rules. Shares no code with either scorer. recount.py DIR"""
import calendar
import random
import statistics
import sys
import time
import zipfile
from bisect import bisect_left

IDS = "4400837", "4405841", "4405843", "4405963"
LO, HI = calendar.timegm((2007, 3, 27, 21, 50, 0)), calendar.timegm((2007, 3, 30, 0, 0, 0))
z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip")
track, day = {i: [] for i in IDS}, {}
with z.open(max(z.namelist(), key=lambda n: z.getinfo(n).file_size)) as f:
    head = [c.strip().strip(b'"') for c in next(f).split(b",")]
    a, b, c = (head.index(n) for n in (b"timestamp", b"bar:barometric-depth", b"individual-local-identifier"))
    for row in f:
        if b"2007-03-" not in row:
            continue
        cell = row.split(b",")
        who, when = cell[c].strip().strip(b'"').decode(), cell[a].decode()
        if who in track:
            d = when[:10]
            day.setdefault(d, calendar.timegm(time.strptime(d, "%Y-%m-%d")))
            track[who].append((day[d] + int(when[11:13]) * 3600 + int(when[14:16]) * 60 + float(when[17:]), -float(cell[b])))

rest, hunt = {}, {}
for who, points in track.items():
    points.sort()
    dives, now, dry = [], [], False
    for t, m in points:
        if m >= 10:
            if dry:
                now.append((t, m))
        else:
            if now and max(x for _, x in now) >= 200:
                deep = max(x for _, x in now)
                dives.append((now[0][0], t, next(s for s, x in now if x >= 200), [s for s, x in now if x >= .66 * deep][-1]))
            now, dry = [], True
    rest[who] = [(p[1], q[0]) for p, q in zip(dives, dives[1:]) if q[0] - p[1] < 3600 and p[1] >= LO and q[0] <= HI]
    hunt[who] = [d[2:] for d in dives]


def state(who, t):
    """1 hunting, 0 not, None unclear, over the 120 s before t"""
    spans = hunt[who]
    k = bisect_left(spans, (t - 4000, 0))
    near = [x for x in spans[max(k - 2, 0):k + 6]]
    busy = 0
    for n in range(12):
        lo, hi = t - 120 + 10 * n, t - 110 + 10 * n
        busy += any(x <= hi - 1 and y >= lo for x, y in near)
    if busy >= 9:
        return 1
    before, after = [y for x, y in near if y < t], [x for x, y in near if x >= t]
    return 0 if busy == 0 and before and after and after[0] - before[-1] < 3600 else None


def score(shift=None, add=0.):
    top = n = 0.
    for who in IDS:
        rows = []
        for up, down in rest[who]:
            s = [v for v in (state(k, up + (shift[who] if shift else 0)) for k in IDS if k != who) if v is not None]
            if s:
                rows.append((sum(s) / len(s), (down - up) / 60 - add * sum(s) / len(s)))
        pairs = [(x > y) + .5 * (x == y) for p, x in rows for q, y in rows if p > q]
        top, n = top + sum(pairs) / len(rows), n + len(pairs) / len(rows)
    return top / n, n


real, weight = score()
random.seed(9)
null = [score({k: random.choice((-1, 1)) * random.uniform(600, 7200) for k in IDS})[0] for _ in range(400)]
middle = statistics.median(null)
p = (1 + sum(abs(x - middle) >= abs(real - middle) - 1e-9 for x in null)) / 401
print("rests", {k: len(v) for k, v in rest.items()}, f"weight {weight:.1f}")
print(f"share {real:.3f}, clock moved {middle:.3f}, p {p:.3f}; with 1.2 min taken from rests beside hunters the share would be {score(add=1.2)[0]:.2f}")
