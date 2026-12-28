"""The same question by another program: python recount.py DIR
Own reading of dives and places. Correlation of residual depth (less the whale's mean over the 6 dives around) at one place on different days;
chance: the places of a whale move along its dives. Then the same residuals for whales diving at the same time within 3 km."""
import csv
import io
import math
import random
import sys
import zipfile
from bisect import bisect_left
from datetime import datetime, timezone
from statistics import mean, median

folder = sys.argv[1]
fix = {}
for r in csv.DictReader(open(folder + "/gps.csv")):
    if r["location-lat"] and r["location-long"]:
        t = datetime.fromisoformat(r["timestamp"][:19]).replace(tzinfo=timezone.utc).timestamp()
        fix.setdefault(r["individual-local-identifier"], []).append((t, float(r["location-lat"]), float(r["location-long"])))
for v in fix.values():
    v.sort()
z = zipfile.ZipFile(folder + "/accessory.csv.zip")
name = [n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n][0]
rd = csv.reader(io.TextIOWrapper(z.open(name)))
h = next(rd)
iw, it, iz = (h.index(k) for k in ("individual-local-identifier", "timestamp", "bar:barometric-depth"))
dive, now, last = {}, {}, {}
cache = {}
for r in rd:
    w, s = r[iw], r[it]
    m = s[:16]
    if m not in cache:
        cache = {m: datetime.strptime(m, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()}
    t, d = cache[m] + float(s[17:]), abs(float(r[iz]))
    if d >= 10:
        now.setdefault(w, []).append((t, d))
    elif now.get(w):
        q = now.pop(w)
        top = max(x for _, x in q)
        if top >= 200:
            dive.setdefault(w, []).append(((q[0][0] + q[-1][0]) / 2, math.log(median(x for _, x in q if x >= .8 * top)), q[0][0], q[-1][0]))
rows = []
for w, v in dive.items():
    if len(v) < 20:
        continue
    for i, (t, x, a, b) in enumerate(v):
        near = [v[j][1] for j in range(max(0, i - 3), min(len(v), i + 4)) if j != i]
        f, spot = fix.get(w, []), None
        j = bisect_left(f, (t,))
        if 0 < j < len(f) and f[j][0] - f[j - 1][0] <= 7200:
            u = (t - f[j - 1][0]) / (f[j][0] - f[j - 1][0])
            la, lo = (f[j - 1][k] + u * (f[j][k] - f[j - 1][k]) for k in (1, 2))
            spot = lo * 111.2 * math.cos(math.radians(27)), la * 111.2
        rows.append((w, t, x - mean(near), spot, a, b))
own = {}
for r in rows:
    own.setdefault(r[0], []).append(r)
print({w: len(v) for w, v in own.items()})


def link(pairs):
    s = sum(a * b for a, b in pairs)
    return s / math.sqrt(sum(a * a for a, _ in pairs) * sum(b * b for _, b in pairs))


def visits(km, kind, slide):
    cell, new = {}, []
    for w, v in own.items():
        k = slide.get(w, 0)
        for i, r in enumerate(v):
            if r[3]:
                new.append((w, r[1], v[(i + k) % len(v)][2], r[3]))
    for r in new:
        cell.setdefault((int(r[3][0] // km), int(r[3][1] // km)), []).append(r)
    out = []
    for (cx, cy), v in cell.items():
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (1, -1)):
            for i, a in enumerate(v):
                for b in (v[i + 1:] if (dx, dy) == (0, 0) else cell.get((cx + dx, cy + dy), [])):
                    if abs(a[1] - b[1]) >= 86400 and math.dist(a[3], b[3]) <= km and (kind == "all" or (a[0] == b[0]) == (kind == "one")):
                        out.append((a[2], b[2]))
    return out


random.seed(2)
for km in (1, 2):
    for kind in ("all", "one", "two"):
        p = visits(km, kind, {})
        c = link(p)
        null = sorted(link(visits(km, kind, {w: random.randrange(len(v)) for w, v in own.items()})) for _ in range(199))
        print(f"another day, within {km} km, {kind + ' whale' + 's' * (kind == 'two') if kind != 'all' else 'all'}: {c:+.3f}, chance {null[4]:+.3f} to {null[194]:+.3f}, p {(1 + sum(x >= c for x in null)) / 200:.3f}, {len(p)} pairs")
same = [(a[2], b[2]) for a in rows for b in rows if a[0] < b[0] and a[3] and b[3] and math.dist(a[3], b[3]) <= 3 and min(a[5], b[5]) - max(a[4], b[4]) >= .5 * min(a[5] - a[4], b[5] - b[4])]
print(f"same time, within 3 km, two whales: {link(same):+.3f}, {len(same)} pairs")
