"""Second program, no shared code. The four whales of the Gulf of California from the raw table, the Dominica pairs by their clicks and not by depth, standard library only.
Chance by drawing: each whale's dive gets the length of another dive that it began within three hours. second.py clall.txt"""
import collections
import datetime
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
SHIFT = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286, "sw14_119a": 0, "sw14_119b": 1870, "sw15_061b": 0, "sw15_061c": 3834, "sw15_078a": 0, "sw15_078b": 1224,
         "sw15_078c": 2467, "sw15_090a": 0, "sw15_090b": 1450, "sw15_091a": 0, "sw15_091b": 2011, "sw15_100a": 0, "sw15_100b": 2751, "sw18_140a": 0, "sw18_140b": 2093, "sw21_215a": 0, "sw21_215b": 13570,
         "pm10_222a": 0, "pm10_222b": 960, "pm10_228a": 0, "pm10_228b": 6600, "sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}
clicks = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, tag, z = line.split()
        if tag[1:-1] in SHIFT and z != "NA":
            clicks[tag[1:-1]].append((float(t), float(z)))
dives = collections.defaultdict(dict)                                       # group -> whale -> [(start, end)] in minutes
for tag, c in clicks.items():
    c.sort()
    if tag == "sw15_078c":
        c = [x for x in c if x[0] < 16316]
    runs = [[c[0]]]
    for x in c[1:]:
        if x[0] - runs[-1][-1][0] >= 480:
            runs.append([])
        runs[-1].append(x)
    good = []
    for n, r in enumerate(runs):
        deep = sorted(z for _, z in r)[len(r) // 2]
        if 0 < n < len(runs) - 1 or (n == 0 and r[0][0] >= 480 and len(runs) > 1):
            if r[-1][0] - r[0][0] >= 600 and deep >= 200 and (tag[:8] != "sw02_254" or r[0][0] + SHIFT[tag] >= 55200):
                good.append(((r[0][0] + SHIFT[tag]) / 60, (r[-1][0] + SHIFT[tag]) / 60))
    dives[tag[:8]][tag] = good
for line in open(os.path.join(here, "..", "company-below", "dives.csv")).read().split()[1:]:
    w, u, v = line.split(",")
    u, v = (datetime.datetime.strptime(q, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc).timestamp() / 60 for q in (u, v))
    dives["Gulf of California"].setdefault(w, []).append((u, v))
random.seed(8)
total = collections.defaultdict(lambda: [0, 0, 0.])
for group, g in dives.items():
    whales = sorted(g)
    for n, a in enumerate(whales):
        for b in whales[n + 1:]:
            for i, x in enumerate(g[a]):
                if not g[b]:
                    continue
                j = min(range(len(g[b])), key=lambda k: abs(g[b][k][0] - x[0]))
                y = g[b][j]
                if abs(x[0] - y[0]) > 25 or min(range(len(g[a])), key=lambda k: abs(g[a][k][0] - y[0])) != i:
                    continue
                pool = []
                for t, d in ((a, i), (b, j)):
                    s = g[t][d][0]
                    room = g[t][d + 1][0] - s if d + 1 < len(g[t]) else 1e9
                    pool.append([v - u for m, (u, v) in enumerate(g[t]) if m != d and abs(u - s) <= 180 and v - u < room])
                if all(pool):
                    draw = sum(abs(x[0] + random.choice(pool[0]) - y[0] - random.choice(pool[1])) <= 5 for _ in range(2000)) / 2000
                    for name in (group if group[0] == "G" else "clicks, " + ("Dominica 2014-15" if group[:4] in ("sw14", "sw15") else "other seas"), "all"):
                        total[name][0] += 1
                        total[name][1] += abs(x[1] - y[1]) <= 5
                        total[name][2] += draw
for name, (n, k, e) in sorted(total.items()):
    print(f"{name}: {n} pairs, together {100 * k / n:.1f} in 100, expected {100 * e / n:.1f}, left {100 * (k - e) / n:+.1f}")
