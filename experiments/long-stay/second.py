"""Second program, no shared code, standard library only. Chance by drawing: the end of a stay is put at a random moment of the same stay, 4,000 times. By clicks, and the four near whales from company-below/dives.csv.
second.py clall.txt"""
import collections
import datetime
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
SHIFT = dict(zip("sw14_106a sw14_106b sw14_114a sw14_114b sw14_119a sw14_119b sw15_061b sw15_061c sw15_078a sw15_078b sw15_078c sw15_090a sw15_090b sw15_091a sw15_091b sw15_100a sw15_100b sw18_140a sw18_140b sw21_215a sw21_215b "
                 "pm10_222a pm10_222b pm10_228a pm10_228b sw02_254a sw02_254b sw02_254c".split(),
                 (0, 12898, 0, 4286, 0, 1870, 0, 3834, 0, 1224, 2467, 0, 1450, 0, 2011, 0, 2751, 0, 2093, 0, 13570, 0, 960, 0, 6600, 40164, 37731, 38055)))
clicks = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, tag, z = line.split()
        if tag[1:-1] in SHIFT and z != "NA" and not (tag[1:-1] == "sw15_078c" and float(t) >= 16316):
            clicks[tag[1:-1]].append(float(t))
group = collections.defaultdict(dict)                       # date -> whale -> (hunts, first start is true)
for tag, c in clicks.items():
    c, runs = sorted(set(c)), []
    for t in c:
        if runs and t - runs[-1][-1] < 480:
            runs[-1].append(t)
        else:
            runs.append([t])
    h = [((r[0] + SHIFT[tag]) / 60, (r[-1] + SHIFT[tag]) / 60, r[0]) for r in runs if len(r) > 301 and not (tag[:8] == "sw02_254" and r[0] + SHIFT[tag] < 55200)]
    if h:
        group[tag[:8]][tag] = [x[:2] for x in h], h[0][2] >= 480
for line in open(os.path.join(here, "..", "company-below", "dives.csv")).read().split()[1:]:
    w, u, v = line.split(",")
    u, v = (datetime.datetime.strptime(q, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc).timestamp() / 60 for q in (u, v))
    group["four near whales"].setdefault(w, ([], True))[0].append((u, v))
random.seed(4)
n = collections.Counter()
hit = collections.Counter()
draw = {"by clicks": [0] * 4000, "four near whales": [0] * 4000}
for g, whales in group.items():
    name = "four near whales" if g == "four near whales" else "by clicks"
    for a, (hunts, _) in whales.items():
        for b, (other, sure) in whales.items():
            if a == b:
                continue
            gone = [x[0] for x in other][0 if sure else 1:]
            for (_, e0), (s1, _) in zip(hunts, hunts[1:]):
                if s1 - e0 < 20 or not other[0][0] <= s1 <= other[-1][1]:
                    continue
                n[name] += 1
                hit[name] += any(0 < s1 - x <= 10 for x in gone)
                lo = max(e0 + 20, other[0][0])
                for k in range(4000):
                    t = random.uniform(lo, s1)
                    draw[name][k] += any(0 < t - x <= 10 for x in gone)
for name in draw:
    print(f"{name}: {n[name]} stays beside a companion, companion gone just before the end in {hit[name]}, expected {sum(draw[name]) / 4000:.1f}")
both = [x + y for x, y in zip(*draw.values())]
k = sum(hit.values())
print(f"all: {k} against {sum(both) / 4000:.1f}, {100 * (k - sum(both) / 4000) / sum(n.values()):+.1f} in 100 stays, as many or more in {sum(x >= k for x in both) / 40:.1f}% of draws (stays taken as independent)")
