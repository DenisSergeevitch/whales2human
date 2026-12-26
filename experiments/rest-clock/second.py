"""Second program, no shared code, standard library only. A table of shares by minute takes the place of the formula: the chance at a minute is the share seen at that minute in the other seas.
second.py clall.txt"""
import collections
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
out = set(open(os.path.join(here, "exposed.txt")).read().split())
DATES = {"Mediterranean": ("sw01_265", "sw03_247", "sw03_249", "sw03_253")}


def place(tag):
    y, day = int(tag[2:4]), int(tag[5:8])
    if tag[:2] == "pm":
        return {13: "Kaikoura", 10: "Azores"}[y]
    if tag[:8] in DATES["Mediterranean"]:
        return "Mediterranean"
    if y < 4:
        return "Delaware" if y == 3 and 195 < day < 210 else "Gulf of Mexico"
    if y in (14, 15, 17) or (y == 16 and tag[:8] not in ("sw16_131",) and tag != "sw16_134a") or (y == 18 and day < 200):
        return "Dominica"
    return "Norway" if y in (5, 9, 10, 16) or tag[:8] in ("sw19_253", "sw19_259") else "Azores"


clicks = collections.defaultdict(set)
with open(sys.argv[1]) as f:
    next(f)
    for row in f:
        _, t, tag, z = row.split()
        if z != "NA" and tag[1:-1] not in out:
            clicks[tag[1:-1]].add(float(t))
cases = []                                                 # sea, date, minute, begins within 5
for tag, c in clicks.items():
    c, runs = sorted(c), []
    for t in c:
        if runs and t - runs[-1][-1] < 480:
            runs[-1].append(t)
        else:
            runs.append([t])
    hunts = [k for k, r in enumerate(runs) if len(r) > 301]
    for a, b in zip(hunts, hunts[1:]):
        t0, t1 = runs[a][-1], runs[b][0]
        minute = 8
        while t0 + 60 * minute < t1:
            now = t0 + 60 * minute
            if all(not (r[0] <= now and now - max(x for x in r if x <= now) < 480) for r in runs[a + 1:b]):
                cases.append((place(tag), place(tag) + tag[:8], minute, t1 - now <= 300))
            minute += 1


def bin_(m):
    for top in (9, 11, 13, 15, 17, 19, 21, 23, 25, 29, 39, 59):
        if m <= top:
            return top
    return 999


for first in (8, 20, 25):
    use = [x for x in cases if x[2] >= first]
    size = collections.Counter(x[1] for x in use)
    for name, w in (("dates alike", lambda x: 1 / size[x[1]]), ("minutes alike", lambda x: 1.)):
        total = collections.defaultdict(lambda: [0., 0.])  # per date: own and reference error
        for s in {x[0] for x in use}:
            t, n = collections.defaultdict(lambda: [0., 0.]), [0., 0.]
            for x in use:
                if x[0] != s:
                    for q in (t[bin_(x[2])], n):
                        q[0] += w(x) * x[3]
                        q[1] += w(x)
            const = n[0] / n[1]
            for x in use:
                if x[0] == s:
                    a, b = t[bin_(x[2])]
                    p = a / b if b else const
                    total[x[1]][0] += w(x) * (p - x[3]) ** 2
                    total[x[1]][1] += w(x) * (const - x[3]) ** 2
        own, ref = (sum(v[k] for v in total.values()) for k in (0, 1))
        print(f"from {first} min, {name}: {len(use)} moments, {len(size)} dates, clock alone takes off {100 * (1 - own / ref):+.1f}% of the error")
