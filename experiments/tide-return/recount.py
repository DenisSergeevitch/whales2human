"""The same numbers by a second program that shares no code.  python -I recount.py FOLDER
Written from plan.md. Standard library only, about a minute."""
import bisect
import csv
import datetime as dt
import io
import math
import statistics as st
import sys
import zipfile
from collections import defaultdict

folder = sys.argv[1]
GROUP = ("4400837", "4405841", "4405843", "4405963")
ZERO = dt.datetime(2007, 1, 1)
sec = lambda s: (dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") - ZERO).total_seconds() + float("0" + s[19:] if len(s) > 19 else 0)
START = sec("2007-03-27 21:50:00")
TIDE = 12.4206012 * 3600


def dives():
    """whale -> [(first second at 200 m, last second at 200 m, hunting depth)], reading each record once"""
    out, open_, count, memo = defaultdict(list), {}, defaultdict(int), {}
    with zipfile.ZipFile(folder + "/accessory.csv.zip") as z:
        name = [n for n in z.namelist() if n.endswith("accessory.csv") and not n.startswith("__")][0]
        for row in csv.DictReader(io.TextIOWrapper(z.open(name), "utf8")):
            w = row["individual-local-identifier"]
            if w not in GROUP or not row["bar:barometric-depth"]:
                continue
            s, depth = row["timestamp"], -float(row["bar:barometric-depth"])
            if s[:16] not in memo:
                memo[s[:16]] = sec(s[:16] + ":00")
            t = memo[s[:16]] + float(s[17:])
            if depth >= 10:
                if w not in open_:
                    open_[w] = (count[w], [])
                open_[w][1].append((t, depth))
            elif w in open_:
                first, d = open_.pop(w)
                below = [q for q, v in d if v >= 200]
                if first > 60 and below and below[-1] - below[0] >= 600:
                    top = max(v for _, v in d)
                    out[w].append((below[0], below[-1], st.median(v for _, v in d if v >= .8 * top)))
            count[w] += 1
    return out


gps = defaultdict(list)
with open(folder + "/gps.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["individual-local-identifier"] in GROUP and r["location-lat"] and r["location-long"]:
            gps[r["individual-local-identifier"]].append((sec(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])))
for v in gps.values():
    v.sort()


def where(w, t):
    k = bisect.bisect_left(gps[w], (t,))
    if 0 < k < len(gps[w]):
        (a, la, lo), (b, lb, mo) = gps[w][k - 1:k + 1]
        if b - a <= 4 * 3600:
            f = (t - a) / (b - a) if b > a else 0
            return la + f * (lb - la), lo + f * (mo - lo)


by = defaultdict(list)
for w, v in dives().items():
    for h in v:
        if h[0] >= START:
            by[w, int(((h[0] + h[1]) / 2 - 7 * 3600) // 86400)].append(h)
three = lambda w: min(len({i for i, _ in w}), len({j for _, j in w})) >= 3

# at the same time, under 3 km: the agreement to explain
same = defaultdict(list)
for (a, d), u in by.items():
    for b in GROUP:
        if a < b and (b, d) in by:
            for i, p in enumerate(u):
                for j, q in enumerate(by[b, d]):
                    lo, hi = max(p[0], q[0]), min(p[1], q[1])
                    if hi - lo >= 300 and (x := where(a, (lo + hi) / 2)) and (y := where(b, (lo + hi) / 2)):
                        if 111.2 * math.hypot(x[0] - y[0], (x[1] - y[1]) * math.cos(math.radians(x[0]))) < 3:
                            same[(a, d), (b, d)].append((i, j))
same = {k: w for k, w in same.items() if three(w)}
days = sorted({t for k in same for t in k})
dev = {t: [h[2] - st.fmean(x[2] for x in by[t]) for h in by[t]] for t in days}


def value(use):
    top = sum(dev[a][i] * dev[b][j] for (a, b), w in use.items() for i, j in w)
    return top / sum(math.sqrt(sum(dev[a][i] ** 2 for i, _ in w) * sum(dev[b][j] ** 2 for _, j in w)) for (a, b), w in use.items())


def later(lags, own=False, keep=lambda t: True):
    """matches of a hunt with a hunt of another whale (or with `own` the same whale) that many seconds later"""
    out = {}
    for a in days:
        for b in days:
            if (a[0] == b[0]) == own and keep(a) and keep(b):
                w = [(i, j) for i, p in enumerate(by[a]) for j, q in enumerate(by[b])
                     if any(min(p[1], q[1] - lag) - max(p[0], q[0] - lag) >= 300 for lag in lags)]
                if three(w):
                    out[a, b] = w
    return out


def row(label, use, of=None):
    n = sum(len(w) for w in use.values())
    print("%-46s %2d pairs %4d matches  %s%s" % (label, len(use), n, "%+.4f" % value(use) if use else "none",
                                             "" if of is None or not use else " | at the same time %+.4f, share %+.3f" % (of, value(use) / of)))


whole, halves = [k * TIDE for k in (1, 2, 3, 4)], [(k - .5) * TIDE for k in (1, 2, 3, 4)]
a0 = value(same)
print("%d pairs and dates, %d matches, %d whales and dates, %d hunts" % (len(same), sum(len(w) for w in same.values()), len(days), sum(len(by[t]) for t in days)))
print("agreement at the same time %+.4f" % a0)
row("1 to 4 tides later", later(whole), a0)
row("half a tide off", later(halves))
for k in (1, 2, 3, 4):
    row("%d tide%s later" % (k, "s" * (k > 1)), later([k * TIDE]))
row("odd tides", later([TIDE, 3 * TIDE]))
row("even tides", later([2 * TIDE, 4 * TIDE]))
row("the same clock hour, 24 and 48 h later", later([86400, 172800]))
for d in sorted({t[1] for t in days}):
    row("1 to 4 tides later, without %s" % (ZERO + dt.timedelta(days=d)).date(), later(whole, keep=lambda t: t[1] != d), value({k: w for k, w in same.items() if k[0][1] != d}))
for g in GROUP:
    row("1 to 4 tides later, without whale %s" % g, later(whole, keep=lambda t: t[0] != g), value({k: w for k, w in same.items() if g not in (k[0][0], k[1][0])}))
row("a whale and itself, 1 to 4 tides later", later(whole, own=True))
